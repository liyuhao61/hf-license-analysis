"""Fetch missing upstream nodes, preferring frequently cited, non-aggregate sources."""
from collections import Counter
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import json

from collect_hf import RAW_DIR, rebuild_relations, save_snapshot, valid_identifier
from expand_sample import CACHE, read_entity


def main():
    snap = json.loads((RAW_DIR / "snapshot.json").read_text(encoding="utf-8"))
    rebuild_relations(snap)
    log = json.loads((RAW_DIR / "collect_log.json").read_text(encoding="utf-8"))
    aliases = snap.setdefault("aliases", {"models": {}, "datasets": {}})
    edges = snap["model_model_edges"]
    degree = Counter(e["child_model_id"] for e in edges)
    parents = Counter(e["parent_model_id"] for e in edges if degree[e["child_model_id"]] <= 8)
    datasets = Counter(e["dataset_id"] for e in snap["model_dataset_edges"] if e["relation_type"] == "trained_on")
    datasets.update(e["dataset_id"] for e in snap["model_dataset_edges"])
    batch = {"added": {}, "errors": []}
    for kind, refs, limit in (("models", parents, 90), ("datasets", datasets, 90)):
        current = {r["id"]: r for r in snap[kind]}
        pending = [key for key, _ in refs.most_common() if key not in current and valid_identifier(key)][:limit]
        (CACHE / kind).mkdir(exist_ok=True, parents=True)
        with ThreadPoolExecutor(max_workers=5) as pool:
            records = pool.map(lambda key: read_entity(kind, {"id": key}), pending)
            for key, row in zip(pending, records):
                if "_error" in row:
                    batch["errors"].append(f"{kind} {key}: {row['_error']}")
                    continue
                if row["id"] != key:
                    aliases[kind][key] = row["id"]
                current.setdefault(row["id"], row)
        batch["added"][kind] = len(current) - len(snap[kind])
        snap[kind] = list(current.values())
    snap.setdefault("base_collected_at", snap["collected_at"])
    snap["collected_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    batch["collected_at"] = snap["collected_at"]
    log.setdefault("enrichment", []).append(batch)
    log["collected_at"] = snap["collected_at"]
    save_snapshot(snap, log)
    print(snap["counts"], "Missing:", len(batch["errors"]))


if __name__ == "__main__":
    main()
