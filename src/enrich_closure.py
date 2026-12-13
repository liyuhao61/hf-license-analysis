#!/usr/bin/env python3
"""
Targeted 1-hop closure enrichment: fetches missing non-aggregator parent base models
and missing linked datasets so key lineage chains (Llama, Mistral, Qwen, MiniLM, etc.)
have full upstream license coverage.
"""

from __future__ import annotations

import concurrent.futures
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from collect_hf import (
    extract_model_relations,
    fetch_dataset_detail_and_card,
    fetch_model_detail_and_card,
    parse_yaml_front_matter,
)

SNAP_PATH = ROOT / "data" / "raw" / "snapshot.json"


def main() -> None:
    snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
    models_map = {m["id"]: m for m in snap["models"]}
    datasets_map = {d["id"]: d for d in snap["datasets"]}
    mm_edges = snap["model_model_edges"]
    ds_edges = snap["model_dataset_edges"]

    # Find missing parent models referenced by non-aggregator models (<= 8 parents)
    child_deg = Counter(e["child_model_id"] for e in mm_edges)
    missing_parents: set[str] = set()
    for e in mm_edges:
        if child_deg[e["child_model_id"]] <= 8:
            pid = e["parent_model_id"]
            if pid not in models_map and "/" in pid:
                missing_parents.add(pid)

    missing_ds = {e["dataset_id"] for e in ds_edges if e["dataset_id"] not in datasets_map}

    parent_list = sorted(missing_parents)[:30]
    ds_list = sorted(missing_ds)[:25]
    print(f"Enriching {len(parent_list)} key parent models & {len(ds_list)} linked datasets...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_model_detail_and_card, pid): pid for pid in parent_list}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            pid = res.get("id", futs[fut])
            if "_error" not in res:
                fm = parse_yaml_front_matter(res.get("_readme_text"))
                res["_yaml_front_matter"] = fm
                models_map[pid] = res
                new_ds, new_mm = extract_model_relations(res, fm)
                ds_edges.extend(new_ds)
                mm_edges.extend(new_mm)

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_dataset_detail_and_card, did): did for did in ds_list}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            did = res.get("id", futs[fut])
            if "_error" not in res:
                res["_yaml_front_matter"] = parse_yaml_front_matter(res.get("_readme_text"))
                datasets_map[did] = res

    ds_edges = list({(e["model_id"], e["dataset_id"]): e for e in ds_edges}.values())
    mm_edges = list({(e["child_model_id"], e["parent_model_id"], e["relation_type"]): e for e in mm_edges}.values())

    snap["models"] = list(models_map.values())
    snap["datasets"] = list(datasets_map.values())
    snap["model_dataset_edges"] = ds_edges
    snap["model_model_edges"] = mm_edges
    snap["counts"] = {
        "models": len(models_map),
        "datasets": len(datasets_map),
        "model_dataset_edges": len(ds_edges),
        "model_model_edges": len(mm_edges),
    }
    SNAP_PATH.write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Enriched snapshot: {snap['counts']}")


if __name__ == "__main__":
    main()
