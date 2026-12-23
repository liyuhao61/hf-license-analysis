"""Incrementally extend a Hub snapshot using public metadata and repository cards."""
from __future__ import annotations

import argparse
import concurrent.futures
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from collect_hf import (RAW_DIR, USER_AGENT, extract_model_relations, parse_yaml_front_matter,
                        save_snapshot, valid_identifier)

HUB = "https://huggingface.co"
CACHE = RAW_DIR / ".cache"
PAUSE = threading.Lock()
resume_at = 0.0


def retrieve(url, *, metadata=False):
    global resume_at
    for attempt in range(3):
        with PAUSE:
            delay = resume_at - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=25) as response:
                if metadata:
                    return json.load(response), ""
                return response.read(128000).decode("utf-8", errors="replace")[:48000], ""
        except HTTPError as exc:
            error = f"HTTP {exc.code}"
            if exc.code == 429:
                reset = re.search(r"t=(\d+)", exc.headers.get("RateLimit", ""))
                wait = int(reset[1]) + 1 if reset else 60
                with PAUSE:
                    resume_at = max(resume_at, time.monotonic() + wait)
            elif exc.code < 500:
                break
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            error = type(exc).__name__
        time.sleep(1 + attempt)
    return None, error


def list_entities(kind, limit, **params):
    query = urlencode(dict(limit=limit, full="true", cardData="true", direction=-1, **params))
    records, error = retrieve(f"{HUB}/api/{kind}?{query}", metadata=True)
    if error or not isinstance(records, list):
        raise RuntimeError(f"{kind} {query}: {error or 'invalid list'}")
    return [r for r in records if valid_identifier(r.get("id")) and not r.get("private")]


def save_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def read_entity(kind, item):
    entity_id = item["id"]
    path = CACHE / kind / (quote(entity_id, safe="") + ".json")
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    encoded = quote(entity_id, safe="/")
    if len(item) == 1:
        item, error = retrieve(f"{HUB}/api/{kind}/{encoded}", metadata=True)
        if error or not item or item.get("private"):
            return {"id": entity_id, "_error": error or "unavailable"}
    fields = ("id", "author", "tags", "likes", "downloads", "lastModified", "gated", "sha", "pipeline_tag")
    record = {key: item[key] for key in fields if key in item}
    card = item.get("cardData") or {}
    allowed = ("license", "license_name", "license_link", "datasets", "base_model", "base_model_relation")
    record["cardData"] = {key: card[key] for key in allowed if key in card}
    prefix = "datasets/" if kind == "datasets" else ""
    root = f"{HUB}/{prefix}{encoded}/raw/{record.get('sha') or 'main'}"
    files = [entry.get("rfilename", "") for entry in item.get("siblings", [])]
    if not files or "README.md" in files:
        text, error = retrieve(f"{root}/README.md")
        record["_readme_text"] = text or ""
        if error:
            record["_readme_error"] = error
    record["_yaml_front_matter"] = {key: value for key, value in
        parse_yaml_front_matter(record.get("_readme_text")).items() if key in allowed}
    license_file = next((name for name in files if re.fullmatch(r"licen[sc]e(?:\.(?:txt|md))?", name, re.I)), None)
    if license_file:
        record["_license_file"] = license_file
        text, error = retrieve(f"{root}/{license_file}")
        if error:
            record["_license_error"] = error
        else:
            record["_license_text"] = text[:5000]
    record["_retrieved_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_json(path, record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=int, default=640)
    parser.add_argument("--datasets", type=int, default=240)
    args = parser.parse_args()
    path = RAW_DIR / "snapshot.json"
    snap = json.loads(path.read_text(encoding="utf-8"))
    aliases = snap.setdefault("aliases", {"models": {}, "datasets": {}})
    models = {m["id"]: m for m in snap["models"]}
    datasets = {d["id"]: d for d in snap["datasets"]}
    if len(models) >= args.models and len(datasets) >= args.datasets:
        print("Requested sample already present.")
        return
    log = {"base_collected_at": snap["collected_at"], "base_counts": snap["counts"],
           "strategy": "incremental: downloads, likes, task strata, linked parents and datasets, dataset baseline",
           "errors": [], "batches": {}}

    def fetch(kind, candidates, batch, count):
        table = models if kind == "models" else datasets
        pending = {item["id"]: item for item in candidates if item["id"] not in table and item["id"] not in aliases[kind]}
        items = list(pending.values())[:max(0, count)]
        (CACHE / kind).mkdir(exist_ok=True, parents=True)
        before = len(table)
        print(f"{batch}: {len(items)} candidates", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            for i, row in enumerate(pool.map(lambda item: read_entity(kind, item), items), 1):
                if "_error" in row:
                    log["errors"].append(f"{kind} {row['id']}: {row['_error']}")
                else:
                    table.setdefault(row["id"], row)
                    original = items[i - 1]["id"]
                    if row["id"] != original:
                        aliases[kind][original] = row["id"]
                if i % 50 == 0:
                    print(f"  {i}/{len(items)}", flush=True)
        log["batches"][batch] = len(table) - before

    # Prioritize models with data references within each task, retaining both
    # high-download and community samples independent of metadata completeness.
    capacity = args.models - len(models)
    if capacity > 0:
        for task in ("text-classification", "automatic-speech-recognition", "feature-extraction",
                     "image-classification", "translation"):
            rows = list_entities("models", 100, filter=task, sort="downloads")
            rows.sort(key=lambda r: not any(t.startswith("dataset:") for t in r.get("tags", [])))
            fetch("models", rows, task, capacity // 10)
        fetch("models", list_entities("models", 250, sort="likes"), "likes", capacity // 6)
        fetch("models", list_entities("models", 500, sort="downloads"), "downloads",
              args.models - len(models) - capacity // 8)
        parents = Counter()
        for m in models.values():
            _, edges = extract_model_relations(m, m.get("_yaml_front_matter", {}))
            if len(edges) <= 8:
                parents.update(e["parent_model_id"] for e in edges if valid_identifier(e["parent_model_id"]))
        fetch("models", [{"id": k} for k, _ in parents.most_common()], "parents", args.models - len(models))
        if len(models) < args.models:
            fetch("models", list_entities("models", 500, sort="downloads"), "extra_models", args.models - len(models))

    linked = Counter()
    for m in models.values():
        edges, _ = extract_model_relations(m, m.get("_yaml_front_matter", {}))
        linked.update(e["dataset_id"] for e in edges if valid_identifier(e["dataset_id"]))
    popular = list_entities("datasets", 350, sort="downloads")
    index = {r["id"]: r for r in popular}
    fetch("datasets", [index.get(k, {"id": k}) for k, _ in linked.most_common()],
          "linked", args.datasets - len(datasets))
    fetch("datasets", popular, "popular", args.datasets - len(datasets))
    snap.update(models=list(models.values()), datasets=list(datasets.values()))
    snap.setdefault("base_collected_at", log["base_collected_at"])
    snap["collected_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for kind in ("models", "datasets"):
        for row in snap[kind]:
            for key in ("_readme_error", "_license_error"):
                if row.get(key):
                    log["errors"].append(f"{kind} {row['id']} {key}: {row[key]}")
    previous = RAW_DIR / "collect_log.json"
    if previous.exists():
        log["previous"] = json.loads(previous.read_text(encoding="utf-8"))
    log["collected_at"] = snap["collected_at"]
    log["error_count"] = len(log["errors"])
    save_snapshot(snap, log)
    print(snap["counts"])


if __name__ == "__main__":
    main()
