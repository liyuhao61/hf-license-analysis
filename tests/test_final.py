"""Offline evidence, inference, artifact integrity, scoring and HTTP tests."""
import csv
import json
import sys
import sqlite3
from contextlib import closing
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from build_graph import SupplyChainGraph
from collect_hf import extract_model_relations, parse_yaml_front_matter, rebuild_relations
from compatibility_analyzer import evaluate_model_compatibility
from export_sqlite import export_database
from evaluate import REVIEW, agreement, metrics, predictions, read_rows, review, score
from license_normalizer import extract_entity_license_record, normalize_single_license
from serve_api import APIHandler, ThreadingHTTPServer, load_state


def extract(text, tags=None):
    return extract_model_relations({"id": "org/child", "tags": tags or [], "_readme_text": text},
                                   parse_yaml_front_matter(text))


def record(name, tag, kind="model"):
    return extract_entity_license_record({"id": name, "tags": ["license:"+tag]}, kind)


class TestEvidence(unittest.TestCase):
    def test_roles_and_order(self):
        edges, _ = extract("Trained on org/corpus, evaluated on org/bench.",
                           ["dataset:org/corpus", "dataset:org/bench", "dataset:org/extra"])
        self.assertEqual({e["dataset_id"]: e["relation_type"] for e in edges},
                         {"org/corpus":"trained_on", "org/bench":"evaluated_on", "org/extra":"dataset_reference"})

    def test_negation_and_code(self):
        for text in ["Never trained on org/data.", "We recommend evaluation on org/data.",
                     "~~~\nTrained on org/data.\n~~~", "org/data 未用于训练"]:
            self.assertEqual(extract(text, ["dataset:org/data"])[0][0]["relation_type"], "dataset_reference")
        self.assertFalse(extract("It was not based on https://huggingface.co/org/wrong.")[1])

    def test_distinct_dataset_versions(self):
        rows, _ = extract("Trained on ImageNet-21k.", ["dataset:imagenet", "dataset:imagenet-21k"])
        self.assertEqual([e["dataset_id"] for e in rows if e["relation_type"]=="trained_on"], ["imagenet-21k"])

    def test_short_form_and_negative_example(self):
        edges, _ = extract("Evaluation on https://huggingface.co/datasets/team/corpus\n"
                           "We used the training set from Corpus.")
        self.assertEqual(len(edges), 1)
        self.assertEqual(edges[0]["relation_type"], "trained_on")
        self.assertTrue(edges[0]["evidence_url"].endswith("#L2"))

    def test_table_limits_parent_to_current_row(self):
        _, edges = extract("| Version | Base Model |\n|---|---|\n"
                           "| child | [X](https://huggingface.co/org/base) |\n"
                           "| other | [Y](https://huggingface.co/org/wrong) |")
        self.assertEqual([e["parent_model_id"] for e in edges], ["org/base"])

    def test_redirects_collapse(self):
        snap = {"models":[{"id":"org/child", "tags":["dataset:books","dataset:org/books"],
                           "_readme_text":"Trained on https://huggingface.co/datasets/org/books"}],
                "datasets":[], "aliases":{"datasets":{"books":"org/books"}}}
        rebuild_relations(snap)
        self.assertEqual(len(snap["model_dataset_edges"]), 1)
        self.assertEqual(snap["model_dataset_edges"][0]["relation_type"], "trained_on")

    def test_versions_and_unrecognized(self):
        self.assertEqual(normalize_single_license("cc-by-sa-3.0"), "CC-BY-SA-3.0")
        self.assertEqual(normalize_single_license("gpl-2.0"), "GPL-2.0")
        self.assertEqual(normalize_single_license("cc-by-sa-9.9"), "Custom/Other")
        self.assertEqual(normalize_single_license("apache-2.1"), "Custom/Other")

    def test_separate_code_and_weights(self):
        rec = extract_entity_license_record({"id":"org/demo","_readme_text":"Code is licensed under MIT License."})
        self.assertEqual(rec["canonical_license"], "Unspecified")
        rec = extract_entity_license_record({"id":"org/demo","_license_text":"Apache License\nVersion 2.0"})
        self.assertEqual(rec["primary_source"], "license_file")
        self.assertTrue(rec["needs_review"])

    def test_multi_declaration(self):
        rec = extract_entity_license_record({"id":"org/demo","tags":["license:mit"], "cardData":{"license":"cc-by-nc-4.0"}})
        self.assertEqual(set(rec["declared_licenses"]), {"MIT", "CC-BY-NC-4.0"})
        self.assertEqual(rec["discrepancy_type"], "multiple_declarations")


class TestInference(unittest.TestCase):
    def test_diamond_and_cycle(self):
        g = SupplyChainGraph()
        for a,b in ["AB", "AC", "BD", "CD", "DA"]:
            g.add_edge("model:"+a,"model:"+b,"derived_from")
        parents = g.get_upstream_base_models("A")
        self.assertEqual([r["parent_id"] for r in parents], ["B","C","D"])
        self.assertEqual(parents[-1]["path"], ["A","B","D"])
        self.assertEqual(len(g.get_upstream_base_models("A",1)), 2)

    def test_no_lineage_and_pending(self):
        models = {"child":record("child","mit")}
        datasets = {"test":record("test","cc-by-nc-4.0","dataset")}
        for rel in [None,"dataset_reference","evaluated_on","trained_on"]:
            g = SupplyChainGraph()
            if rel:
                g.add_edge("model:child", "dataset:test", rel, confidence="medium")
            report = evaluate_model_compatibility("child", models["child"], g, models, datasets)
            self.assertEqual(report["compatibility_level"], "Needs Legal Review" if rel=="trained_on" else "Insufficient Information")
            self.assertEqual(any(f["rule_id"].startswith("R09") for f in report["findings"]), rel=="trained_on")

    def test_upstream_limits_do_not_mix_in_evaluation_data(self):
        g = SupplyChainGraph()
        models = {"child":record("child","mit")}
        datasets = {"a":record("a","cc-by-sa-4.0","dataset"), "b":record("b","cc-by-nc-4.0","dataset")}
        g.add_edge("model:child","dataset:a","trained_on")
        g.add_edge("model:child","dataset:b","evaluated_on")
        g.add_edge("model:child","model:missing","derived_from")
        terms = evaluate_model_compatibility("child",models["child"],g,models,datasets)["upstream_terms"]
        self.assertEqual(terms["unresolved"], ["model:missing"])
        self.assertEqual(terms["dimensions"]["share_alike"]["sources"], ["dataset:a"])
        self.assertEqual(terms["dimensions"]["commercial_use"]["value"], "商用")

    def test_aggregate_and_indirect(self):
        g = SupplyChainGraph()
        models = {"child":record("child","mit"),"base":record("base","cc-by-nc-4.0")}
        g.add_edge("model:child","model:base","quantized_from")
        for i in range(8):
            models[str(i)] = record(str(i),"mit")
            g.add_edge("model:child","model:"+str(i),"derived_from")
        report = evaluate_model_compatibility("child",models["child"],g,models,{})
        self.assertTrue(report["aggregate_repository"])
        self.assertEqual(report["compatibility_level"],"Needs Legal Review")
        g = SupplyChainGraph()
        g.add_edge("model:child","model:0","derived_from")
        g.add_edge("model:0","model:base","derived_from")
        report = evaluate_model_compatibility("child",models["child"],g,models,{})
        self.assertEqual(report["compatibility_level"],"Needs Legal Review")
        self.assertEqual(report["findings"][0]["path"], ["child","0","base"])


class TestValidation(unittest.TestCase):
    def test_sqlite_index(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"test.sqlite3"
            export_database(path)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                summary = json.loads(db.execute("SELECT summary FROM snapshot").fetchone()[0])
                self.assertEqual(db.execute("SELECT count(*) FROM training").fetchone()[0],
                                 summary["overview"]["training_edges"])
                self.assertEqual(db.execute("SELECT count(*) FROM findings").fetchone()[0],
                                 summary["overview"]["total_findings"])

    def test_fixed_regression(self):
        pred, _ = predictions()
        cases = read_rows(REVIEW / "reference.csv")
        for task, result in score(cases, pred).items():
            self.assertEqual(result["errors"], [], task)

    def test_scores(self):
        self.assertEqual(agreement(["a","a","b","b"],["a","b","b","a"])["cohen_kappa"], 0)
        self.assertIsNone(agreement(["a"],["a"])["cohen_kappa"])
        m = metrics(["a","b","a"],["a","a","b"], "a")
        self.assertEqual((m["precision"], m["recall"], m["f1"]), (.5,.5,.5))

    def test_independent_reviews_require_resolution(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            pred, urls = {("risk","one",""):"Compatible"}, {("model","one"):"url"}
            self.assertEqual(review(folder,pred,urls,[])["status"], "pending")
            def fill(name,label):
                file = folder / (name + ".csv")
                rows = read_rows(file)
                rows[0]["label"] = label
                with file.open("w",newline="",encoding="utf8") as f:
                    w = csv.DictWriter(f,fieldnames=rows[0].keys())
                    w.writeheader()
                    w.writerows(rows)
            fill("reviewer_A", "Compatible")
            fill("reviewer_B", "Conflict")
            self.assertEqual(review(folder,pred,urls,[])["status"], "adjudication_required")
            fill("adjudication","Compatible")
            self.assertEqual(review(folder,pred,urls,[])["metrics"]["risk"]["accuracy"],1)
            fill("reviewer_A", "invalid")
            with self.assertRaises(ValueError):
                review(folder,pred,urls,[])

    def test_snapshot_csv_and_bundle_match(self):
        snap = json.loads((ROOT/"data/raw/snapshot.json").read_text(encoding="utf8"))
        state = load_state()
        for name in ("models","datasets"):
            rows = read_rows(ROOT/f"data/processed/{name}.csv")
            ids = {item["id"] for item in snap[name]}
            self.assertEqual(len(rows),len(ids))
            self.assertEqual({r[name[:-1]+"_id"] for r in rows},ids)
            self.assertEqual({r["id"] for r in state["catalog"][name]}, ids)
        self.assertEqual(len(state["reports"]),len(snap["models"]))
        for name in ("model_dataset_edges","model_model_edges"):
            self.assertEqual(read_rows(ROOT/f"data/processed/{name}.csv"), snap[name])
        self.assertEqual(sum(len(r["findings"]) for r in state["reports"]),
                         state["summary"]["overview"]["total_findings"])
        self.assertTrue(all(e["source"] in state["graph"].nodes and e["target"] in state["graph"].nodes
                            for e in state["graph"].edges))


class TestLocalHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        APIHandler.state = load_state()
        cls.server = ThreadingHTTPServer(("127.0.0.1",0),APIHandler)
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join(timeout=3)

    def get(self, endpoint, status=200, **params):
        conn = HTTPConnection(*self.server.server_address, timeout=6)
        try:
            conn.request("GET", "/api/" + endpoint + "?" + urlencode(params))
            response = conn.getresponse()
            self.assertEqual(response.status, status)
            return json.loads(response.read())
        finally:
            conn.close()

    def test_search_filter_and_pagination(self):
        data = self.get("search", license="MIT", limit=1)
        self.assertGreater(data["count"],1)
        self.assertEqual(len(data["results"]),1)
        self.assertEqual(data["results"][0]["canonical_license"],"MIT")
        self.assertNotEqual(self.get("search",license="MIT",limit=1,offset=1)["results"],data["results"])
        self.assertEqual(self.get("summary"), APIHandler.state["summary"])
        self.assertEqual(self.get("license-conflicts")["count"],APIHandler.state["summary"]["overview"]["conflict_models_count"])

    def test_provenance_and_reverse_lookup(self):
        mid = "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B"
        r = self.get("provenance",model_id=mid)
        self.assertIn("Qwen/Qwen2.5-Math-7B",[u["parent_id"] for u in r["upstream_models"]])
        self.assertTrue(self.get("datasets",dataset_id="bookcorpus/bookcorpus")["consumers"])
        for depth in [1,2]:
            nodes = self.get("network",node_id="model:"+mid,hops=depth)["nodes"]
            self.assertEqual("model:Qwen/Qwen2.5-7B" in {n["id"] for n in nodes}, depth==2)

    def test_invalid_parameters(self):
        for endpoint, params in [("search",{"offset":-1}),("datasets",{"limit":"bad"}),("network",{"hops":3})]:
            self.assertIn("error",self.get(endpoint,400,**params))
        self.get("provenance",404,model_id="unknown")
        self.get("network",404,node_id="model:unknown")
        self.get("missing",404)


if __name__ == "__main__":
    unittest.main()
