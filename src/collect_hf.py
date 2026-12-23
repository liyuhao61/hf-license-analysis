#!/usr/bin/env python3
"""
Module 1: Hugging Face Stratified Data Collector (采集整合)

Collects real Hugging Face models, upstream base models, linked training datasets,
model/dataset README cards (YAML front matter + body excerpt), and saves:
  - data/raw/snapshot.json         (raw API & card snapshot for reproducibility)
  - data/raw/collect_log.json      (collection metadata, timing, errors)
  - data/processed/models.csv
  - data/processed/datasets.csv
  - data/processed/model_dataset_edges.csv
  - data/processed/model_model_edges.csv
"""

from __future__ import annotations

import concurrent.futures
import csv
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from relations import card_relations

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "hf-license-analysis/1.0 (BUAA-OSS-Course-Group24)"

# Curated representative anchor models across major open-source AI ecosystems
# (ensuring coverage of Apache-2.0, MIT, Llama, Gemma, OpenRAIL, CC-BY-NC, Qwen, DeepSeek,
#  quantized, finetuned, distilled, merged, and multi-dataset chains)
SEED_MODEL_IDS = [
    # Flagship LLMs & Derivatives (multi-hop lineage: base -> distill/finetune -> quantized)
    "Qwen/Qwen2.5-7B-Instruct",
    "Qwen/Qwen2.5-72B-Instruct",
    "Qwen/Qwen2.5-Coder-7B-Instruct",
    "Qwen/Qwen2.5-Math-7B",
    "Qwen/Qwen3-8B",
    "deepseek-ai/DeepSeek-R1",
    "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
    "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B",
    "deepseek-ai/DeepSeek-R1-Distill-Llama-8B",
    "deepseek-ai/DeepSeek-V3",
    "meta-llama/Llama-3.1-8B-Instruct",
    "meta-llama/Llama-3.2-3B-Instruct",
    "meta-llama/Meta-Llama-3-8B-Instruct",
    "unsloth/Llama-3.1-8B-Instruct-bnb-4bit",
    "bartowski/Meta-Llama-3.1-8B-Instruct-GGUF",
    "bartowski/DeepSeek-R1-Distill-Qwen-7B-GGUF",
    "google/gemma-2-9b-it",
    "google/gemma-2-2b-it",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "mistralai/Mixtral-8x7B-Instruct-v0.1",
    "microsoft/Phi-3-mini-4k-instruct",
    "microsoft/phi-4",
    "tiiuae/falcon-7b-instruct",
    "bigscience/bloom-560m",
    "THUDM/glm-4-9b-chat",
    "01-ai/Yi-1.5-9B-Chat",
    "allenai/OLMo-2-1124-7B-Instruct",
    "HuggingFaceH4/zephyr-7b-beta",
    "HuggingFaceTB/SmolLM2-1.7B-Instruct",
    "teknium/OpenHermes-2.5-Mistral-7B",
    "NousResearch/Hermes-3-Llama-3.1-8B",
    "lmsys/vicuna-7b-v1.5",
    # Vision / Multimodal / Diffusion (interesting NC / RAIL / custom licenses)
    "black-forest-labs/FLUX.1-dev",
    "black-forest-labs/FLUX.1-schnell",
    "stabilityai/stable-diffusion-xl-base-1.0",
    "stabilityai/stable-diffusion-3.5-large",
    "runwayml/stable-diffusion-v1-5",
    "openai/clip-vit-base-patch32",
    "openai/whisper-large-v3",
    "Qwen/Qwen2-VL-7B-Instruct",
    "llava-hf/llava-1.5-7b-hf",
    # Embeddings & Classical NLP (heavy dataset linkage)
    "sentence-transformers/all-MiniLM-L6-v2",
    "BAAI/bge-large-en-v1.5",
    "BAAI/bge-m3",
    "google-bert/bert-base-uncased",
    "FacebookAI/roberta-base",
    "FacebookAI/xlm-roberta-base",
    "distilbert/distilbert-base-uncased",
    "google-t5/t5-base",
    "facebook/bart-large-cnn",
]


def http_get_json(url: str, timeout: int = 18, retries: int = 2) -> tuple[Any | None, str | None]:
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace")), None
        except urllib.error.HTTPError as e:
            if e.code in (404, 401, 403):
                return None, f"HTTP {e.code}"
            if attempt == retries:
                return None, f"HTTP {e.code}"
            time.sleep(0.8 * (attempt + 1))
        except Exception as e:
            if attempt == retries:
                return None, str(e)
            time.sleep(0.8 * (attempt + 1))
    return None, "unknown_error"


def http_get_text(url: str, timeout: int = 15, max_chars: int = 25000) -> tuple[str | None, str | None]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(max_chars * 2).decode("utf-8", errors="replace")
            return raw[:max_chars], None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:
        return None, str(e)


def parse_yaml_front_matter(md_text: str | None) -> dict[str, Any]:
    """Lightweight YAML front-matter parser (zero external dependency)."""
    if not md_text:
        return {}
    m = re.match(r"^\ufeff?---\s*\r?\n(.*?)\r?\n---", md_text, re.DOTALL)
    if not m:
        return {}
    block = m.group(1)
    result: dict[str, Any] = {}
    current_key: str | None = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        # List item under current key
        list_m = re.match(r"^\s*-\s+(.*)$", line)
        if list_m and current_key:
            val = list_m.group(1).strip().strip("\"'")
            if not isinstance(result.get(current_key), list):
                result[current_key] = []
            result[current_key].append(val)
            continue
        # Top-level key: value
        kv_m = re.match(r"^([A-Za-z0-9_\-]+)\s*:\s*(.*)$", line)
        if kv_m:
            key = kv_m.group(1).strip()
            val = kv_m.group(2).strip()
            current_key = key
            if val == "":
                result[key] = []
            elif val.startswith("[") and val.endswith("]"):
                items = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
                result[key] = items
            else:
                result[key] = val.strip("\"'")
        else:
            # Nested mapping line — ignore for flat top-level extraction
            if not line.startswith(" "):
                current_key = None
    return result


def valid_identifier(name):
    return (isinstance(name, str) and ".." not in name
            and bool(re.fullmatch(r"[\w.-]+(?:/[\w.-]+)?", name.strip())))


def extract_model_relations(model_obj: dict[str, Any], fm: dict[str, Any]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Extract model->dataset edges and model->model edges with relation types and evidence."""
    mid = model_obj.get("id", "")
    tags = model_obj.get("tags") or []
    card_data = model_obj.get("cardData") or {}

    ds_edges: dict[str, dict[str, str]] = {}
    mm_edges: dict[tuple[str, str], dict[str, str]] = {}

    # 1) Datasets from tags: dataset:<id>
    for t in tags:
        if isinstance(t, str) and t.startswith("dataset:"):
            ds_id = t[len("dataset:"):].strip()
            if valid_identifier(ds_id):
                ds_edges[ds_id] = {
                    "model_id": mid,
                    "dataset_id": ds_id,
                    "relation_type": "trained_on",
                    "source": "hf_tag",
                    "confidence": "high",
                    "evidence_url": f"https://huggingface.co/{mid}",
                }

    # 2) Datasets from cardData / YAML front matter
    for src_name, container in (("cardData", card_data), ("yaml_front_matter", fm)):
        raw_ds = container.get("datasets")
        if isinstance(raw_ds, str):
            raw_ds = [raw_ds]
        if isinstance(raw_ds, list):
            for ds_id in raw_ds:
                if valid_identifier(ds_id):
                    ds_clean = ds_id.strip()
                    if ds_clean not in ds_edges:
                        ds_edges[ds_clean] = {
                            "model_id": mid,
                            "dataset_id": ds_clean,
                            "relation_type": "trained_on",
                            "source": src_name,
                            "confidence": "high",
                            "evidence_url": f"https://huggingface.co/{mid}/blob/main/README.md",
                        }

    # 3) Base models from tags: base_model:<rel>:<id> or base_model:<id>
    rel_map = {
        "finetune": "finetuned_from",
        "quantized": "quantized_from",
        "merge": "merged_from",
        "adapter": "finetuned_from",
        "distill": "distilled_from",
        "converted": "converted_from",
    }
    typed_parents: set[str] = set()
    for t in tags:
        if not isinstance(t, str) or not t.startswith("base_model:"):
            continue
        rest = t[len("base_model:"):]
        parts = rest.split(":", 1)
        if len(parts) == 2 and parts[0] in rel_map:
            rel_type = rel_map[parts[0]]
            parent = parts[1].strip()
            if valid_identifier(parent) and parent != mid:
                typed_parents.add(parent)
                mm_edges[(parent, rel_type)] = {
                    "child_model_id": mid,
                    "parent_model_id": parent,
                    "relation_type": rel_type,
                    "source": "hf_tag",
                    "confidence": "high",
                    "evidence_url": f"https://huggingface.co/{mid}",
                }

    for t in tags:
        if not isinstance(t, str) or not t.startswith("base_model:"):
            continue
        rest = t[len("base_model:"):]
        parts = rest.split(":", 1)
        if not (len(parts) == 2 and parts[0] in rel_map):
            parent = rest.strip()
            if valid_identifier(parent) and parent != mid and parent not in typed_parents:
                rel_type = infer_model_relation_from_name(mid, parent)
                mm_edges[(parent, rel_type)] = {
                    "child_model_id": mid,
                    "parent_model_id": parent,
                    "relation_type": rel_type,
                    "source": "hf_tag",
                    "confidence": "medium" if rel_type != "derived_from" else "high",
                    "evidence_url": f"https://huggingface.co/{mid}",
                }

    # 4) Base model from cardData / YAML front matter
    for src_name, container in (("cardData", card_data), ("yaml_front_matter", fm)):
        raw_bm = container.get("base_model")
        raw_rel = str(container.get("base_model_relation") or "").lower()
        if isinstance(raw_bm, str):
            raw_bm = [raw_bm]
        if isinstance(raw_bm, list):
            for parent in raw_bm:
                if valid_identifier(parent) and parent.strip() != mid:
                    p_clean = parent.strip()
                    if any(k[0] == p_clean for k in mm_edges):
                        continue
                    rel_type = rel_map.get(raw_rel) or infer_model_relation_from_name(mid, p_clean)
                    mm_edges[(p_clean, rel_type)] = {
                        "child_model_id": mid,
                        "parent_model_id": p_clean,
                        "relation_type": rel_type,
                        "source": src_name,
                        "confidence": "high" if raw_rel in rel_map or rel_type == "derived_from" else "medium",
                        "evidence_url": f"https://huggingface.co/{mid}/blob/main/README.md",
                    }

    return card_relations(model_obj, ds_edges, mm_edges)


def infer_model_relation_from_name(child_id: str, parent_id: str) -> str:
    low = child_id.lower()
    if any(k in low for k in ("distill", "distil")):
        return "distilled_from"
    if any(k in low for k in ("gguf", "awq", "gptq", "bnb-4bit", "4bit", "8bit", "fp8", "int4", "int8", "exl2")):
        return "quantized_from"
    if any(k in low for k in ("merge", "franken", "slerp", "ties")):
        return "merged_from"
    if any(k in low for k in ("onnx", "coreml", "mlx", "openvino", "tensorrt")):
        return "converted_from"
    if any(k in low for k in ("instruct", "chat", "sft", "dpo", "rlhf", "lora", "-it", "-ft")):
        return "finetuned_from"
    return "derived_from"


def fetch_model_detail_and_card(model_id: str) -> dict[str, Any]:
    enc = urllib.parse.quote(model_id, safe="/")
    meta, err = http_get_json(f"https://huggingface.co/api/models/{enc}")
    if not meta:
        return {"id": model_id, "_error": err}
    readme, r_err = http_get_text(f"https://huggingface.co/{enc}/raw/main/README.md", max_chars=20000)
    meta["_readme_text"] = readme or ""
    meta["_readme_error"] = r_err
    return meta


def fetch_dataset_detail_and_card(dataset_id: str) -> dict[str, Any]:
    enc = urllib.parse.quote(dataset_id, safe="/")
    meta, err = http_get_json(f"https://huggingface.co/api/datasets/{enc}")
    if not meta:
        return {"id": dataset_id, "_error": err}
    readme, r_err = http_get_text(f"https://huggingface.co/datasets/{enc}/raw/main/README.md", max_chars=16000)
    meta["_readme_text"] = readme or ""
    meta["_readme_error"] = r_err
    return meta


def main() -> None:
    t0 = time.time()
    collected_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log: dict[str, Any] = {
        "collected_at": collected_at,
        "strategy": "stratified_top_downloads_plus_likes_plus_seed_ecosystems_plus_1hop_closure",
        "errors": [],
    }

    print("[1/5] Fetching stratified Hugging Face model candidates...")
    candidate_ids: list[str] = []
    seen: set[str] = set()

    def add_id(mid: str) -> None:
        if mid and mid not in seen:
            seen.add(mid)
            candidate_ids.append(mid)

    # Stratum A: Curated ecosystem anchors (ensures rich derivation chains & license diversity)
    for mid in SEED_MODEL_IDS:
        add_id(mid)

    # Stratum B: Top 45 models by downloads
    top_dl, err = http_get_json("https://huggingface.co/api/models?limit=45&sort=downloads&direction=-1&full=true")
    if top_dl:
        for m in top_dl:
            add_id(m.get("id", ""))
    elif err:
        log["errors"].append(f"top_downloads: {err}")

    # Stratum C: Top 35 models by likes (community hotspots, many LoRA/finetunes/custom licenses)
    top_likes, err = http_get_json("https://huggingface.co/api/models?limit=35&sort=likes&direction=-1&full=true")
    if top_likes:
        for m in top_likes:
            add_id(m.get("id", ""))
    elif err:
        log["errors"].append(f"top_likes: {err}")

    # Stratum D: Popular quantized / finetuned derivatives (GGUF & Instruct/LoRA with base_model tags)
    for q in ("GGUF", "Distill", "LoRA"):
        res, err = http_get_json(
            f"https://huggingface.co/api/models?search={urllib.parse.quote(q)}&limit=10&sort=downloads&direction=-1&full=true"
        )
        if res:
            for m in res:
                add_id(m.get("id", ""))
        elif err:
            log["errors"].append(f"search_{q}: {err}")

    print(f"    Selected {len(candidate_ids)} initial model candidates.")

    print("[2/5] Fetching full model metadata & README model cards (concurrently)...")
    models_map: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_model_detail_and_card, mid): mid for mid in candidate_ids}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            mid = res.get("id", futs[fut])
            if "_error" not in res:
                models_map[mid] = res
            else:
                log["errors"].append(f"model {mid}: {res['_error']}")

    print(f"    Fetched {len(models_map)} primary models.")

    # Upstream closure: find base_models referenced by primary models and fetch missing parents
    missing_parents: set[str] = set()
    referenced_datasets: set[str] = set()

    for mid, mobj in models_map.items():
        fm = parse_yaml_front_matter(mobj.get("_readme_text"))
        mobj["_yaml_front_matter"] = fm
        ds_e, mm_e = extract_model_relations(mobj, fm)
        for e in ds_e:
            referenced_datasets.add(e["dataset_id"])
        for e in mm_e:
            p = e["parent_model_id"]
            if p not in models_map and "/" in p:
                missing_parents.add(p)

    # Cap parent expansion to 40 so runtime stays snappy
    parent_list = sorted(missing_parents)[:40]
    print(f"[3/5] Upstream 1-hop base_model closure: fetching {len(parent_list)} parent models...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_model_detail_and_card, pid): pid for pid in parent_list}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            pid = res.get("id", futs[fut])
            if "_error" not in res:
                fm = parse_yaml_front_matter(res.get("_readme_text"))
                res["_yaml_front_matter"] = fm
                models_map[pid] = res
                ds_e, mm_e = extract_model_relations(res, fm)
                for e in ds_e:
                    referenced_datasets.add(e["dataset_id"])
            else:
                log["errors"].append(f"parent_model {pid}: {res['_error']}")

    # Fetch linked datasets + top 20 popular datasets for macro dataset baseline
    top_ds, err = http_get_json("https://huggingface.co/api/datasets?limit=25&sort=downloads&direction=-1&full=true")
    if top_ds:
        for d in top_ds:
            if d.get("id"):
                referenced_datasets.add(d["id"])
    elif err:
        log["errors"].append(f"top_datasets: {err}")

    ds_list = sorted(referenced_datasets)[:110]
    print(f"[4/5] Fetching {len(ds_list)} linked & popular Hugging Face datasets + dataset cards...")
    datasets_map: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_dataset_detail_and_card, did): did for did in ds_list}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            did = res.get("id", futs[fut])
            if "_error" not in res:
                res["_yaml_front_matter"] = parse_yaml_front_matter(res.get("_readme_text"))
                datasets_map[did] = res
            else:
                log["errors"].append(f"dataset {did}: {res['_error']}")

    print(f"    Fetched {len(datasets_map)} datasets successfully.")

    log["elapsed_seconds"] = round(time.time() - t0, 2)
    save_snapshot({"collected_at": collected_at, "models": list(models_map.values()),
                   "datasets": list(datasets_map.values())}, log)


def rebuild_relations(snapshot):
    ds_edges, mm_edges = [], []
    for model in snapshot["models"]:
        fm = parse_yaml_front_matter(model.get("_readme_text")) or model.get("_yaml_front_matter", {})
        model["_yaml_front_matter"] = fm
        datasets, parents = extract_model_relations(model, fm)
        ds_edges.extend(datasets)
        mm_edges.extend(parents)
    aliases = snapshot.get("aliases", {})
    for kind, edges, key in (("models", mm_edges, "parent_model_id"), ("datasets", ds_edges, "dataset_id")):
        for edge in edges:
            edge[key] = aliases.get(kind, {}).get(edge[key], edge[key])
    # A card can cite both the old and current Hub ID.
    ranking = {"dataset_reference": 0, "evaluated_on": 1, "trained_on": 2}
    ds_edges.sort(key=lambda edge: ranking[edge["relation_type"]])
    ds_edges = list({(e["model_id"], e["dataset_id"]): e for e in ds_edges}.values())
    mm_edges = list({(e["child_model_id"], e["parent_model_id"]): e for e in mm_edges
                     if e["child_model_id"] != e["parent_model_id"]}.values())
    snapshot.update(model_dataset_edges=ds_edges, model_model_edges=mm_edges)
    snapshot["counts"] = {key: len(snapshot[key]) for key in
                          ("models", "datasets", "model_dataset_edges", "model_model_edges")}


def save_snapshot(snapshot, log):
    rebuild_relations(snapshot)
    log.update(counts=snapshot["counts"], error_count=len(log.get("errors", [])))
    for name, obj in (("snapshot", snapshot), ("collect_log", log)):
        target = RAW_DIR / f"{name}.json"
        temp = target.with_suffix(".tmp")
        temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(target)
    export_tables(snapshot)


def export_tables(snapshot):
    models_map = {m["id"]: m for m in snapshot["models"]}
    datasets_map = {d["id"]: d for d in snapshot["datasets"]}
    all_ds_edges = snapshot["model_dataset_edges"]
    all_mm_edges = snapshot["model_model_edges"]
    with (PROC_DIR / "models.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([
            "model_id", "author", "pipeline_tag", "downloads", "likes",
            "last_modified", "gated", "license_tags", "yaml_license",
            "has_readme", "base_models", "datasets_count", "url"
        ])
        for m in sorted(models_map.values(), key=lambda x: -(x.get("downloads") or 0)):
            tags = m.get("tags") or []
            lic_tags = [t[len("license:"):] for t in tags if isinstance(t, str) and t.startswith("license:")]
            fm = m.get("_yaml_front_matter") or {}
            yaml_lic = fm.get("license") or (m.get("cardData") or {}).get("license") or ""
            if isinstance(yaml_lic, list):
                yaml_lic = ";".join(str(x) for x in yaml_lic)
            bms = [e["parent_model_id"] for e in all_mm_edges if e["child_model_id"] == m["id"]]
            dsc = sum(1 for e in all_ds_edges if e["model_id"] == m["id"] and e["relation_type"] == "trained_on")
            writer.writerow([
                m["id"],
                m.get("author") or (m["id"].split("/")[0] if "/" in m["id"] else ""),
                m.get("pipeline_tag") or "",
                m.get("downloads") or 0,
                m.get("likes") or 0,
                m.get("lastModified") or "",
                str(m.get("gated") or False),
                ";".join(lic_tags),
                yaml_lic,
                "true" if m.get("_readme_text") else "false",
                ";".join(bms),
                dsc,
                f"https://huggingface.co/{m['id']}",
            ])

    with (PROC_DIR / "datasets.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([
            "dataset_id", "author", "downloads", "likes", "last_modified",
            "gated", "license_tags", "yaml_license", "languages", "task_categories",
            "has_readme", "url"
        ])
        for d in sorted(datasets_map.values(), key=lambda x: -(x.get("downloads") or 0)):
            tags = d.get("tags") or []
            lic_tags = [t[len("license:"):] for t in tags if isinstance(t, str) and t.startswith("license:")]
            langs = [t[len("language:"):] for t in tags if isinstance(t, str) and t.startswith("language:")]
            tasks = [t[len("task_categories:"):] for t in tags if isinstance(t, str) and t.startswith("task_categories:")]
            fm = d.get("_yaml_front_matter") or {}
            yaml_lic = fm.get("license") or (d.get("cardData") or {}).get("license") or ""
            if isinstance(yaml_lic, list):
                yaml_lic = ";".join(str(x) for x in yaml_lic)
            writer.writerow([
                d["id"],
                d.get("author") or (d["id"].split("/")[0] if "/" in d["id"] else ""),
                d.get("downloads") or 0,
                d.get("likes") or 0,
                d.get("lastModified") or "",
                str(d.get("gated") or False),
                ";".join(lic_tags),
                yaml_lic,
                ";".join(langs[:8]),
                ";".join(tasks[:6]),
                "true" if d.get("_readme_text") else "false",
                f"https://huggingface.co/datasets/{d['id']}",
            ])

    with (PROC_DIR / "model_dataset_edges.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, lineterminator="\n", fieldnames=["model_id", "dataset_id", "relation_type", "source", "confidence", "evidence_url", "evidence_text"])
        writer.writeheader()
        writer.writerows(all_ds_edges)

    with (PROC_DIR / "model_model_edges.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, lineterminator="\n", fieldnames=["child_model_id", "parent_model_id", "relation_type", "source", "confidence", "evidence_url", "evidence_text"])
        writer.writeheader()
        writer.writerows(all_mm_edges)


if __name__ == "__main__":
    main()
