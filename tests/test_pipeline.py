#!/usr/bin/env python3
"""
Unit tests for HF License Analysis MVP (Modules 1-4)
Run with: python tests/test_pipeline.py
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from build_graph import SupplyChainGraph, build_supply_chain_graph
from collect_hf import extract_model_relations, parse_yaml_front_matter
from compatibility_analyzer import evaluate_model_compatibility
from license_normalizer import (
    LICENSE_KB,
    extract_entity_license_record,
    normalize_single_license,
)


class TestLicenseNormalizer(unittest.TestCase):
    def test_alias_normalization(self) -> None:
        self.assertEqual(normalize_single_license("apache-2.0"), "Apache-2.0")
        self.assertEqual(normalize_single_license("Apache 2.0"), "Apache-2.0")
        self.assertEqual(normalize_single_license("llama3.1"), "Llama-Community")
        self.assertEqual(normalize_single_license("creativeml-openrail-m"), "OpenRAIL")
        self.assertEqual(normalize_single_license("cc-by-nc-sa-4.0"), "CC-BY-NC-SA-4.0")
        self.assertEqual(normalize_single_license("other"), "Custom/Other")
        self.assertEqual(normalize_single_license(""), "Unspecified")

    def test_five_dimension_profile_completeness(self) -> None:
        required_keys = {
            "commercial_use", "attribution", "share_alike",
            "derivative_restrictions", "field_restrictions",
        }
        for lic, prof in LICENSE_KB.items():
            self.assertTrue(required_keys.issubset(prof.keys()), f"Missing keys in {lic}")

    def test_multisource_other_refinement_and_discrepancy(self) -> None:
        entity = {
            "id": "demo/flux-dev",
            "tags": ["license:other"],
            "_yaml_front_matter": {"license": "other", "license_name": "flux-1-dev-non-commercial-license"},
            "_readme_text": "---\nlicense: other\n---\nNon-commercial model.",
        }
        rec = extract_entity_license_record(entity, "model")
        self.assertEqual(rec["canonical_license"], "FLUX-1-Dev-NC")
        self.assertEqual(rec["discrepancy_type"], "tag_other_refined_by_card")
        self.assertEqual(rec["profile"]["commercial_use"], "非商用")

        ds_conflict = {
            "id": "demo/ds-conflict",
            "tags": ["license:apache-2.0"],
            "_yaml_front_matter": {"license": "apache-2.0"},
            "_readme_text": "---\nlicense: apache-2.0\n---\nThis dataset is for academic purposes only.",
        }
        rec2 = extract_entity_license_record(ds_conflict, "dataset")
        self.assertEqual(rec2["discrepancy_type"], "tag_permissive_readme_restrictive")


class TestParserAndGraph(unittest.TestCase):
    def test_yaml_and_relation_extraction(self) -> None:
        md = "---\nlicense: mit\nbase_model: meta-llama/Llama-3.1-8B\ndatasets:\n  - demo/nc-data\n---\nHello"
        fm = parse_yaml_front_matter(md)
        self.assertEqual(fm["license"], "mit")
        self.assertEqual(fm["datasets"], ["demo/nc-data"])
        model = {
            "id": "demo/child-model",
            "tags": ["base_model:quantized:meta-llama/Llama-3.1-8B", "dataset:demo/nc-data"],
            "cardData": {},
        }
        ds_e, mm_e = extract_model_relations(model, fm)
        self.assertEqual(len(ds_e), 1)
        self.assertEqual(ds_e[0]["relation_type"], "dataset_reference")
        self.assertEqual(len(mm_e), 1)
        self.assertEqual(mm_e[0]["relation_type"], "quantized_from")

    def test_graph_traversal_and_ego_subgraph(self) -> None:
        g = SupplyChainGraph()
        g.add_node("model:A", "model", label="A")
        g.add_node("model:B", "model", label="B")
        g.add_node("dataset:D", "dataset", label="D")
        g.add_edge("model:A", "model:B", "finetuned_from")
        g.add_edge("model:A", "dataset:D", "trained_on")
        up = g.get_upstream_base_models("A")
        self.assertEqual(len(up), 1)
        self.assertEqual(up[0]["parent_id"], "B")
        ego = g.get_ego_subgraph("model:A", hops=1)
        self.assertEqual(len(ego["nodes"]), 3)


class TestCompatibilityEngine(unittest.TestCase):
    def test_commercial_model_nc_dataset_conflict(self) -> None:
        models = [{"id": "org/comm-model", "tags": ["license:apache-2.0"], "_yaml_front_matter": {}, "_readme_text": ""}]
        datasets = [{"id": "org/nc-ds", "tags": ["license:cc-by-nc-4.0"], "_yaml_front_matter": {}, "_readme_text": ""}]
        m_lic = {m["id"]: extract_entity_license_record(m, "model") for m in models}
        d_lic = {d["id"]: extract_entity_license_record(d, "dataset") for d in datasets}
        g = build_supply_chain_graph(
            models, datasets,
            [{"model_id": "org/comm-model", "dataset_id": "org/nc-ds", "relation_type": "trained_on"}],
            [], m_lic, d_lic,
        )
        res = evaluate_model_compatibility("org/comm-model", m_lic["org/comm-model"], g, m_lic, d_lic)
        self.assertEqual(res["compatibility_level"], "Conflict")
        self.assertTrue(any(f["rule_id"] == "R09_COMMERCIAL_MODEL_NC_DATASET" for f in res["findings"]))

    def test_base_restricted_to_permissive_conflict(self) -> None:
        models = [
            {"id": "meta-llama/base", "tags": ["license:llama3.1"], "_yaml_front_matter": {}, "_readme_text": ""},
            {"id": "user/child", "tags": ["license:mit"], "_yaml_front_matter": {}, "_readme_text": ""},
        ]
        m_lic = {m["id"]: extract_entity_license_record(m, "model") for m in models}
        g = build_supply_chain_graph(
            models, [], [],
            [{"child_model_id": "user/child", "parent_model_id": "meta-llama/base", "relation_type": "finetuned_from"}],
            m_lic, {},
        )
        res = evaluate_model_compatibility("user/child", m_lic["user/child"], g, m_lic, {})
        self.assertEqual(res["compatibility_level"], "Conflict")
        self.assertTrue(any(f["rule_id"] == "R05_BASE_RESTRICTED_TO_PERMISSIVE" for f in res["findings"]))

    def test_real_snapshot_outputs_exist_and_valid(self) -> None:
        summary_path = ROOT / "data" / "analysis" / "summary.json"
        if summary_path.exists():
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self.assertGreaterEqual(summary["overview"]["models_count"], 100)
            self.assertGreaterEqual(summary["overview"]["datasets_count"], 30)
            self.assertGreater(summary["graph_stats"]["total_nodes"], 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
