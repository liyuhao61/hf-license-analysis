"""Score curated regressions and a separate, frozen two-reviewer sample."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

from license_normalizer import LICENSE_KB, normalize_single_license

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "data/analysis"
REVIEW = ROOT / "data/review"
LEVELS = ["Conflict", "Needs Legal Review", "Insufficient Information", "Likely Compatible", "Compatible"]
LABELS = {"model_license": set(LICENSE_KB), "dataset_license": set(LICENSE_KB),
          "role": {"trained_on", "evaluated_on", "dataset_reference", "none"},
          "parent": {"yes", "no"}, "risk": set(LEVELS)}
FIELDS = ["id", "task", "subject", "target", "source", "target_url", "label", "notes"]


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_rows(path, rows, fields=FIELDS):
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        out = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def key(row):
    return row["task"], row["subject"], row["target"]


def predictions():
    data = (ROOT / "web/app_data.js").read_text(encoding="utf8")
    catalog = json.loads(data.split(" = ", 1)[1].strip().removesuffix(";"))
    pred, urls = {}, {}
    for kind in ("model", "dataset"):
        for item in catalog[kind + "s"]:
            mid = item["id"]
            urls[kind, mid] = item["evidence"]["card_url"]
            pred[kind + "_license", mid, ""] = item["license"]
            if kind == "model":
                pred["risk", mid, ""] = item["compatibility_level"]
    for edge in catalog["network"]["edges"]:
        source = edge["source"].split(":", 1)[1]
        kind, target = edge["target"].split(":", 1)
        if kind == "model":
            pred["parent", source, target] = "yes"
        else:
            pred["role", source, target] = edge["relation"]
    return pred, urls


def predict(pred, k):
    return pred.get(k, {"role": "none", "parent": "no"}.get(k[0], "missing"))


def agreement(left, right):
    if not left or len(left) != len(right):
        raise ValueError("Both label lists must be complete and equally sized")
    n = len(left)
    ca, cb = Counter(left), Counter(right)
    observed = sum(a == b for a, b in zip(left, right)) / n
    expected = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return {"n": n, "agreement": round(observed, 4),
            "cohen_kappa": round((observed - expected) / (1 - expected), 4) if expected < 1 else None}


def metrics(truth, guesses, positive=None):
    n = len(truth)
    if not n or n != len(guesses):
        raise ValueError("Incomplete labels")
    hits = sum(a == b for a, b in zip(truth, guesses))
    out = {"n": n, "correct": hits, "accuracy": round(hits / n, 4)}
    if positive:
        tp = sum(a == b == positive for a, b in zip(truth, guesses))
        fp, fn = guesses.count(positive) - tp, truth.count(positive) - tp
        def divide(x, y):
            return round(x / y, 4) if y else None
        out.update(positive=positive, tp=tp, fp=fp, fn=fn, precision=divide(tp, tp+fp),
                   recall=divide(tp, tp+fn), f1=divide(2*tp, 2*tp+fp+fn))
    return out


def score(rows, pred):
    result = {}
    for task in LABELS:
        subset = [row for row in rows if row["task"] == task]
        if not subset:
            continue
        truth = [row["label"] for row in subset]
        guesses = [predict(pred, key(row)) for row in subset]
        result[task] = metrics(truth, guesses, {"role": "trained_on", "parent": "yes"}.get(task))
        result[task]["errors"] = [
            dict(subject=r["subject"], target=r["target"], expected=y, predicted=yhat)
            for r, y, yhat in zip(subset, truth, guesses) if y != yhat
        ]
    return result


def sample(pred, urls, exclude):
    rng = random.Random(24042)
    selected = []
    def pick(pool, count):
        pool = sorted(set(pool) - exclude - set(selected))
        selected.extend(rng.sample(pool, min(count, len(pool))))
    for task in ("model_license", "dataset_license"):
        for special, size in [(True, 5), (False, 9)]:
            pick([k for k, v in pred.items() if k[0] == task and
                  (v in {"Unspecified", "Custom/Other"}) == special], size)
    for value in sorted(LABELS["role"] - {"none"}):
        pick([k for k, v in pred.items() if k[0] == "role" and v == value], 5)
    pick([k for k in pred if k[0] == "parent"], 10)
    # Include candidate pairs that were not extracted, without revealing the stratum.
    for task, count in [("role", 3), ("parent", 4)]:
        pairs = sorted(k for k in pred if k[0] == task)
        if not pairs:
            continue
        candidates = set()
        for _ in range(100):
            subj, obj = rng.choice(pairs)[1], rng.choice(pairs)[2]
            if subj != obj and (task, subj, obj) not in pred:
                candidates.add((task, subj, obj))
        pick(candidates, count)
    for level in LEVELS:
        pick([k for k, v in pred.items() if k[0] == "risk" and v == level], 5)
    rng.shuffle(selected)
    rows = []
    for i, (task, subj, obj) in enumerate(selected, 1):
        kind = "dataset" if task == "dataset_license" else "model"
        prefix = "datasets/" if task == "role" else ""
        url = urls.get(("dataset" if prefix else "model", obj), f"https://huggingface.co/{prefix}{obj}")
        rows.append(dict(id=f"G24-{i:03}", task=task, subject=subj, target=obj,
                         source=urls[kind, subj], target_url=url if obj else "", label="", notes=""))
    return rows


def labels(path, manifest):
    rows = read_rows(path)
    by_id = {r["id"]: r for r in rows}
    if len(rows) != len(manifest) or set(by_id) != {r["id"] for r in manifest}:
        raise ValueError(f"{path}: 样本编号有缺失、重复或新增")
    result = {}
    for item in manifest:
        row = by_id[item["id"]]
        value = (row["label"] or "").strip()
        if key(row) != key(item) or (value and value not in LABELS[item["task"]]):
            raise ValueError(f"{path}: 请检查 {item['id']} 的对象及类别")
        if value:
            result[item["id"]] = value
    return result


def review(folder, pred, urls, reference):
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "sample.csv"
    if not manifest.exists():
        write_rows(manifest, sample(pred, urls, {key(r) for r in reference}))
    rows = read_rows(manifest)
    if not rows or len({key(r) for r in rows}) != len(rows):
        raise ValueError("复核样本为空或重复")
    for r in rows:
        if (("dataset" if r["task"] == "dataset_license" else "model"), r["subject"]) not in urls:
            raise ValueError("样本已变更，请用 --review-dir 为新批次另建复核目录")
    answers = []
    for name in ("reviewer_A.csv", "reviewer_B.csv"):
        path = folder / name
        if not path.exists():
            write_rows(path, rows)
        answers.append(labels(path, rows))
    a, b = answers
    out = {"n": len(rows), "tasks": dict(Counter(r["task"] for r in rows)),
           "completed_a": len(a), "completed_b": len(b), "status": "pending"}
    if min(len(a), len(b)) < len(rows):
        return out
    out["agreement"] = {}
    for task in LABELS:
        ids = [r["id"] for r in rows if r["task"] == task]
        if ids:
            out["agreement"][task] = agreement([a[i] for i in ids], [b[i] for i in ids])
    conflicts = [r for r in rows if a[r["id"]] != b[r["id"]]]
    out["disagreements"] = len(conflicts)
    gold = a.copy()
    if conflicts:
        path = folder / "adjudication.csv"
        if not path.exists():
            write_rows(path, [dict(r, notes=f"A={a[r['id']]} / B={b[r['id']]}") for r in conflicts])
        resolved = labels(path, conflicts)
        if len(resolved) < len(conflicts):
            out["status"] = "adjudication_required"
            return out
        gold.update(resolved)
    final_rows = [dict(r, label=gold[r["id"]]) for r in rows]
    out.update(status="complete", metrics=score(final_rows, pred))
    licenses = [r for r in final_rows if r["task"].endswith("_license")]
    if licenses:
        records = json.loads((ANALYSIS / "license_profiles.json").read_text(encoding="utf8"))
        result = {}
        for kind in ("model", "dataset"):
            comparable, differences, total = 0, 0, 0
            for row in licenses:
                if row["task"] != kind+"_license":
                    continue
                total += 1
                raw = records[kind+"s"][row["subject"]]["raw_tag_licenses"]
                tags = {normalize_single_license(t) for t in raw} - {"Custom/Other", "Unspecified"}
                if not tags or row["label"] in {"Custom/Other", "Unspecified"}:
                    continue
                comparable += 1
                differences += int(row["label"] not in tags)
            result[kind] = {"n": total, "comparable": comparable, "disagreements": differences,
                            "rate": round(differences/comparable, 4) if comparable else None}
        out["tag_vs_review"] = result
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-dir", type=Path, default=REVIEW)
    args = parser.parse_args()
    pred, urls = predictions()
    refs = read_rows(REVIEW / "reference.csv")
    if len({key(r) for r in refs}) != len(refs) or any(r["label"] not in LABELS[r["task"]] for r in refs):
        raise ValueError("固定案例重复或标签不在词表中")
    report = {"scope": "开发期定向回归案例，仅检查给定对象和候选对，不能估算全平台效果。",
              "regression": score(refs, pred),
              "independent_review": review(args.review_dir, pred, urls, refs)}
    output = json.dumps(report, ensure_ascii=False, indent=2)
    target = ANALYSIS if args.review_dir == REVIEW else args.review_dir
    (target / "evaluation.json").write_text(output + "\n", encoding="utf8")
    print(output)


if __name__ == "__main__":
    main()
