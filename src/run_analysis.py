#!/usr/bin/env python3
"""
Module 5A: Analysis Pipeline Runner & Report/Card Generator

Reads data/raw/snapshot.json, executes:
  - Module 2: Multi-source license extraction & 5-dim structured profiling
  - Module 3: Supply chain graph construction & topological analytics
  - Module 4: 5-level compatibility rule engine & evidence chain export
  - Module 5: Macro statistics, conflicts CSV, provenance cards (MD + JSON),
              and standalone web dataset (web/app_data.js)
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_graph import build_supply_chain_graph
from export_sqlite import export_database
from collect_hf import rebuild_relations, export_tables
from compatibility_analyzer import evaluate_model_compatibility
from license_normalizer import extract_entity_license_record

RAW_SNAPSHOT = ROOT / "data" / "raw" / "snapshot.json"
PROC_DIR = ROOT / "data" / "processed"
ANALYSIS_DIR = ROOT / "data" / "analysis"
CARDS_DIR = ANALYSIS_DIR / "provenance_cards"
WEB_DIR = ROOT / "web"

ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
CARDS_DIR.mkdir(parents=True, exist_ok=True)
WEB_DIR.mkdir(parents=True, exist_ok=True)


def sanitize_filename(entity_id: str) -> str:
    return entity_id.replace("/", "__").replace(":", "_")


def render_provenance_card_md(
    model_obj: dict[str, Any],
    lic_rec: dict[str, Any],
    compat: dict[str, Any],
    upstream: list[dict[str, Any]],
    datasets: list[dict[str, Any]],
    dataset_lic_map: dict[str, dict[str, Any]],
) -> str:
    mid = model_obj["id"]
    prof = lic_rec["profile"]
    lines = [
        f"# 模型—数据集出处卡片：`{mid}`",
        "",
        f"- **Hugging Face 链接**：{lic_rec['evidence_url']}",
        f"- **作者 / 组织**：{model_obj.get('author') or mid.split('/')[0]}",
        f"- **任务类型**：{model_obj.get('pipeline_tag') or '未声明'}",
        f"- **下载量 / 点赞量**：{model_obj.get('downloads', 0):,} / {model_obj.get('likes', 0):,}",
        f"- **规范化许可证**：`{lic_rec['canonical_license']}`（主要来源：`{lic_rec['primary_source']}`）",
        f"- **综合兼容等级**：**`{compat['compatibility_level']}`**",
        "",
        "## 1. 许可证五维结构化画像",
        "| 维度 | 结构化取值 |",
        "|---|---|",
        f"| 使用范围 | {prof.get('commercial_use')} |",
        f"| 署名要求 | {prof.get('attribution')} |",
        f"| 相同方式共享 | {prof.get('share_alike')} |",
        f"| 衍生限制 | {prof.get('derivative_restrictions')} |",
        f"| 领域限制 | {prof.get('field_restrictions')} |",
        "",
        f"许可候选：{', '.join(lic_rec['license_candidates']) or '未识别'}。{lic_rec['discrepancy_detail']}",
        "",
        "## 2. 上游基模型谱系",
    ]
    terms = compat["upstream_terms"]
    if terms["count"]:
        labels = ("商用", "署名", "相同方式共享", "衍生", "用途")
        values = [item["value"] for item in terms["dimensions"].values()]
        lines.append("上游已知条件中各维度最严格的一项为 " + "、".join(f"{k} {v}" for k, v in zip(labels, values))
                     + f"。其中 {len(terms['unresolved'])} 项上游仍需核实。是否适用于当前权重需分别确认。")
        lines.append("")
    if upstream:
        for u in upstream:
            lines.append(f"- {' → '.join(u['path'])} (Hop {u['hop']}) `{u['relation']}` -> `{u['parent_id']}` ({u['evidence_url']})")
    else:
        lines.append("- 未在元数据中声明上游基模型")

    lines.append("")
    lines.append("## 3. 数据集引用和用途")
    if datasets:
        for e in datasets:
            did = e["target"].replace("dataset:", "", 1)
            dlic = dataset_lic_map.get(did, {}).get("canonical_license", "Unspecified")
            role = {"trained_on": "训练", "evaluated_on": "评测", "dataset_reference": "用途待核实"}[e["relation"]]
            lines.append(f"- `{did}` · `{dlic}` [{role}]({e.get('evidence_url', '')})")
    else:
        lines.append("- 当前快照缺少明确的训练用途证据")

    lines.append("")
    lines.append("## 4. 兼容性分析与证据链")
    if compat["findings"]:
        for f in compat["findings"]:
            lines.append(f"- **[{f['level']}] {f['rule_name']}** (`{f['rule_id']}`)")
            lines.append(f"  - 说明：{f['explanation']}")
            lines.append(f"  - 证据：{', '.join(f['evidence_urls'])}")
    else:
        lines.append("- 未检出高风险或待复核冲突项。")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    snap = json.loads(RAW_SNAPSHOT.read_text(encoding="utf-8"))
    rebuild_relations(snap)
    export_tables(snap)
    models = snap["models"]
    datasets = snap["datasets"]
    ds_edges = snap["model_dataset_edges"]
    mm_edges = snap["model_model_edges"]

    # Module 2: Extract & normalize licenses
    model_lic_map = {m["id"]: extract_entity_license_record(m, "model") for m in models}
    dataset_lic_map = {d["id"]: extract_entity_license_record(d, "dataset") for d in datasets}

    # Module 3: Build supply chain graph
    graph = build_supply_chain_graph(models, datasets, ds_edges, mm_edges, model_lic_map, dataset_lic_map)
    graph_stats = graph.compute_stats()

    # Module 4: Evaluate compatibility for every model
    compat_results: list[dict[str, Any]] = []
    compat_map: dict[str, dict[str, Any]] = {}
    for m in models:
        mid = m["id"]
        res = evaluate_model_compatibility(mid, model_lic_map[mid], graph, model_lic_map, dataset_lic_map)
        compat_results.append(res)
        compat_map[mid] = res
        # Attach compatibility level back onto model graph node for colored visualization
        if f"model:{mid}" in graph.nodes:
            graph.nodes[f"model:{mid}"]["compatibility_level"] = res["compatibility_level"]
            graph.nodes[f"model:{mid}"]["findings_count"] = res["findings_count"]

    # Macro statistics
    model_lic_dist = Counter(r["canonical_license"] for r in model_lic_map.values())
    dataset_lic_dist = Counter(r["canonical_license"] for r in dataset_lic_map.values())
    model_comm_dist = Counter(r["profile"]["commercial_use"] for r in model_lic_map.values())
    dataset_comm_dist = Counter(r["profile"]["commercial_use"] for r in dataset_lic_map.values())
    model_disc_dist = Counter(r["discrepancy_type"] for r in model_lic_map.values())
    dataset_disc_dist = Counter(r["discrepancy_type"] for r in dataset_lic_map.values())
    compat_level_dist = Counter(r["compatibility_level"] for r in compat_results)

    rule_dist = Counter()
    all_findings_flat: list[dict[str, Any]] = []
    for r in compat_results:
        for f in r["findings"]:
            rule_dist[f["rule_id"]] += 1
            all_findings_flat.append({
                "model_id": r["model_id"],
                "model_license": r["canonical_license"],
                "overall_level": r["compatibility_level"],
                "finding_level": f["level"],
                "severity": f["severity"],
                "rule_id": f["rule_id"],
                "rule_name": f["rule_name"],
                "upstream_entity": f["upstream_entity"],
                "upstream_type": f["upstream_type"],
                "upstream_license": f["upstream_license"],
                "explanation": f["explanation"],
                "evidence_urls": " | ".join(f["evidence_urls"]),
            })

    # Derived-model license shift statistics (parent -> child)
    shift_stats = Counter()
    shift_examples: list[dict[str, str]] = []
    for e in mm_edges:
        cid = e["child_model_id"]
        pid = e["parent_model_id"]
        if cid in model_lic_map and pid in model_lic_map:
            clic = model_lic_map[cid]["canonical_license"]
            plic = model_lic_map[pid]["canonical_license"]
            if clic == plic == "Unspecified":
                shift_stats["双方均缺失"] += 1
            elif clic == plic:
                shift_stats["保持一致"] += 1
            elif clic == "Unspecified":
                shift_stats["衍生模型缺失声明"] += 1
            elif plic == "Unspecified":
                shift_stats["基模型缺失/衍生补充"] += 1
            else:
                shift_stats["许可发生变化"] += 1
                shift_examples.append({
                    "child": cid,
                    "child_license": clic,
                    "parent": pid,
                    "parent_license": plic,
                    "relation": e["relation_type"],
                })

    model_unspec_rate = round(model_lic_dist["Unspecified"] / len(models) * 100, 1) if models else 0.0
    dataset_unspec_rate = round(dataset_lic_dist["Unspecified"] / len(datasets) * 100, 1) if datasets else 0.0
    models_with_base = sum(1 for r in compat_results if r["upstream_models_count"] > 0)
    models_with_ds = sum(1 for r in compat_results if r["direct_datasets_count"] > 0)

    dataset_roles = Counter(e["relation_type"] for e in ds_edges)
    train_edges = [e for e in ds_edges if e["relation_type"] == "trained_on"]
    covered = [e for e in train_edges if e["dataset_id"] in dataset_lic_map]
    linked = {e["dataset_id"] for e in covered}
    degree = Counter(e["child_model_id"] for e in mm_edges)
    pairs = [e for e in mm_edges if e["parent_model_id"] in model_lic_map]
    non_aggregate = [e for e in pairs if degree[e["child_model_id"]] <= 8]
    def compare_pair(edge):
        return (model_lic_map[edge["child_model_id"]]["canonical_license"],
                model_lic_map[edge["parent_model_id"]]["canonical_license"])

    comparable = [compare_pair(e) for e in non_aggregate
                  if not {"Unspecified", "Custom/Other"}.intersection(compare_pair(e))]
    summary = {
        "base_collected_at": snap.get("base_collected_at", snap["collected_at"]),
        "dataset_roles": dict(dataset_roles),
        "coverage": {
            "training_edges_resolved": len(covered),
            "training_dataset_ids_resolved": len(linked),
            "training_dataset_ids_missing_license": sum(dataset_lic_map[k]["canonical_license"] == "Unspecified" for k in linked),
            "parent_edges_resolved": len(pairs),
            "aggregate_model_count": sum(n > 8 for n in degree.values()),
            "comparable_nonaggregate_pairs": len(comparable),
            "different_nonaggregate_pairs": sum(a != b for a,b in comparable),
            "readme_count": sum(bool(row.get("_readme_text")) for row in models + datasets),
            "license_file_count": sum(bool(row.get("_license_text")) for row in models + datasets),
            "alias_count": sum(len(mapping) for mapping in snap.get("aliases", {}).values()),
            "text_parent_edges": sum(e["source"].startswith("readme") for e in mm_edges),
        },
        "collected_at": snap["collected_at"],
        "overview": {
            "models_count": len(models),
            "datasets_count": len(datasets),
            "model_dataset_edges": len(ds_edges),
            "training_edges": len(train_edges),
            "model_model_edges": len(mm_edges),
            "models_with_base_model": models_with_base,
            "models_with_dataset": models_with_ds,
            "model_unspecified_count": model_lic_dist["Unspecified"],
            "model_unspecified_rate_pct": model_unspec_rate,
            "dataset_unspecified_count": dataset_lic_dist["Unspecified"],
            "dataset_unspecified_rate_pct": dataset_unspec_rate,
            "total_findings": len(all_findings_flat),
            "conflict_models_count": compat_level_dist["Conflict"],
            "needs_review_models_count": compat_level_dist["Needs Legal Review"],
            "insufficient_info_models_count": compat_level_dist["Insufficient Information"],
            "likely_compatible_models_count": compat_level_dist["Likely Compatible"],
            "compatible_models_count": compat_level_dist["Compatible"],
        },
        "graph_stats": graph_stats,
        "model_license_distribution": dict(model_lic_dist.most_common()),
        "dataset_license_distribution": dict(dataset_lic_dist.most_common()),
        "model_commercial_distribution": dict(model_comm_dist.most_common()),
        "dataset_commercial_distribution": dict(dataset_comm_dist.most_common()),
        "model_source_discrepancy": dict(model_disc_dist.most_common()),
        "dataset_source_discrepancy": dict(dataset_disc_dist.most_common()),
        "compatibility_level_distribution": dict(compat_level_dist),
        "finding_rule_distribution": dict(rule_dist.most_common()),
        "derived_license_shift": dict(shift_stats),
        "derived_license_shift_examples": shift_examples[:20],
        "top_conflict_cases": [
            f for f in all_findings_flat if f["finding_level"] == "Conflict"
        ][:15],
        "top_discrepancy_cases": [
            {
                "entity_id": r["entity_id"],
                "entity_type": r["entity_type"],
                "canonical_license": r["canonical_license"],
                "discrepancy_type": r["discrepancy_type"],
                "discrepancy_detail": r["discrepancy_detail"],
            }
            for r in list(model_lic_map.values()) + list(dataset_lic_map.values())
            if r["discrepancy_type"] not in ("consistent", "all_sources_missing")
        ][:20],
    }

    # Save analysis artifacts
    (ANALYSIS_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (ANALYSIS_DIR / "license_profiles.json").write_text(
        json.dumps({"models": model_lic_map, "datasets": dataset_lic_map}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (ANALYSIS_DIR / "compatibility_reports.json").write_text(
        json.dumps(compat_results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (ANALYSIS_DIR / "supply_chain_graph.json").write_text(
        json.dumps({"nodes": list(graph.nodes.values()), "edges": graph.edges, "stats": graph_stats}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with (ANALYSIS_DIR / "conflicts_and_findings.csv").open("w", newline="", encoding="utf-8-sig") as f:
        fieldnames = [
            "model_id", "model_license", "overall_level", "finding_level", "severity",
            "rule_id", "rule_name", "upstream_entity", "upstream_type",
            "upstream_license", "explanation", "evidence_urls"
        ]
        writer = csv.DictWriter(f, lineterminator="\n", fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_findings_flat)

    # Generate representative provenance cards (MD + JSON) for top 15 interesting models (conflicts + multi-hop + flagship)
    ranked_for_cards = sorted(
        models,
        key=lambda m: (
            1 if compat_map[m["id"]]["compatibility_level"] == "Conflict" else 0,
            compat_map[m["id"]]["upstream_models_count"] + compat_map[m["id"]]["direct_datasets_count"],
            m.get("downloads") or 0,
        ),
        reverse=True,
    )[:15]
    # Keep the case studies available even when their risk level changes.
    case_studies = set((ROOT / "docs" / "case_studies.txt").read_text(encoding="utf-8").splitlines())
    ranked_for_cards += [m for m in models if m["id"] in case_studies and m not in ranked_for_cards]
    for m in ranked_for_cards:
        mid = m["id"]
        up = graph.get_upstream_base_models(mid)
        ds = graph.get_direct_datasets(mid)
        refs = [e for e in graph.out_adj[f"model:{mid}"] if e["target"].startswith("dataset:")]
        md = render_provenance_card_md(m, model_lic_map[mid], compat_map[mid], up, refs, dataset_lic_map)
        fname = sanitize_filename(mid)
        (CARDS_DIR / f"{fname}.md").write_text(md, encoding="utf-8")
        card_json = {
            "model_id": mid,
            "license": model_lic_map[mid],
            "compatibility": compat_map[mid],
            "upstream_models": up,
            "dataset_references": refs,
            "direct_datasets": [
                {
                    "dataset_id": e["target"].replace("dataset:", "", 1),
                    "license": dataset_lic_map.get(e["target"].replace("dataset:", "", 1), {}).get("canonical_license", "Unspecified"),
                }
                for e in ds
            ],
        }
        (CARDS_DIR / f"{fname}.json").write_text(json.dumps(card_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # Export compact frontend bundle for standalone interactive web prototype (web/app_data.js)
    model_rows = []
    for m in sorted(models, key=lambda x: -(x.get("downloads") or 0)):
        mid = m["id"]
        lr = model_lic_map[mid]
        cr = compat_map[mid]
        up = graph.get_upstream_base_models(mid)
        ds = graph.get_direct_datasets(mid)
        down = graph.get_downstream_models(mid)
        model_rows.append({
            "id": mid,
            "author": m.get("author") or mid.split("/")[0],
            "task": m.get("pipeline_tag") or "未声明",
            "downloads": m.get("downloads") or 0,
            "likes": m.get("likes") or 0,
            "license": lr["canonical_license"],
            "license_source": lr["primary_source"],
            "evidence": lr,
            "references": [e for e in graph.out_adj[f"model:{mid}"] if e["target"].startswith("dataset:")],
            "raw_tags": lr["raw_tag_licenses"],
            "readme_licenses": lr["readme_detected_licenses"],
            "discrepancy_type": lr["discrepancy_type"],
            "discrepancy_detail": lr["discrepancy_detail"],
            "profile": lr["profile"],
            "compatibility_level": cr["compatibility_level"],
            "findings": cr["findings"],
            "upstream_terms": cr["upstream_terms"],
            "upstream": up,
            "datasets": [
                {
                    "id": e["target"].replace("dataset:", "", 1),
                    "license": dataset_lic_map.get(e["target"].replace("dataset:", "", 1), {}).get("canonical_license", "Unspecified"),
                }
                for e in ds
            ],
            "downstream": down,
            "url": lr["evidence_url"],
        })

    # Core supply chain subgraph (models + datasets connected by model/dataset edges) for visual network view
    connected_nodes: set[str] = set()
    viz_edges = []
    for e in graph.edges:
        if e["relation"] in ("trained_on", "dataset_reference", "evaluated_on", "finetuned_from", "quantized_from", "merged_from", "distilled_from", "converted_from", "derived_from"):
            connected_nodes.add(e["source"])
            connected_nodes.add(e["target"])
            viz_edges.append({
                "source": e["source"],
                "target": e["target"],
                "relation": e["relation"],
                "confidence": e.get("confidence"),
                "evidence_url": e.get("evidence_url"),
                "evidence_text": e.get("evidence_text"),
            })
    viz_nodes = []
    for nid in sorted(connected_nodes):
        nd = graph.nodes[nid]
        viz_nodes.append({
            "id": nid,
            "label": nd.get("label", nid),
            "type": nd["type"],
            "license": nd.get("license", "Unspecified"),
            "commercial_use": nd.get("commercial_use", "未声明"),
            "compatibility_level": nd.get("compatibility_level", "Dataset" if nd["type"] == "dataset" else "Insufficient Information"),
            "downloads": nd.get("downloads", 0),
        })

    app_payload = {
        "summary": summary,
        "models": model_rows,
        "datasets": [
            {
                "id": d["id"],
                "author": d.get("author") or (d["id"].split("/")[0] if "/" in d["id"] else "community"),
                "downloads": d.get("downloads") or 0,
                "likes": d.get("likes") or 0,
                "license": dataset_lic_map[d["id"]]["canonical_license"],
                "evidence": dataset_lic_map[d["id"]],
                "task": ", ".join(t[16:] for t in d.get("tags", []) if t.startswith("task_categories:")),
                "consumers": [e for e in graph.in_adj[f"dataset:{d['id']}"] if e["source"].startswith("model:")],
                "profile": dataset_lic_map[d["id"]]["profile"],
                "discrepancy_type": dataset_lic_map[d["id"]]["discrepancy_type"],
                "url": dataset_lic_map[d["id"]]["evidence_url"],
            }
            for d in sorted(datasets, key=lambda x: -(x.get("downloads") or 0))
        ],
        "network": {
            "nodes": viz_nodes,
            "edges": viz_edges,
        },
    }
    (WEB_DIR / "app_data.js").write_text(
        "window.HF_ANALYSIS_DATA = " + json.dumps(app_payload, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )

    export_database()
    print("=== ANALYSIS SUMMARY ===")
    print(json.dumps(summary["overview"], ensure_ascii=False, indent=2))
    print("\n--- GRAPH STATS ---")
    print(json.dumps(graph_stats, ensure_ascii=False, indent=2))
    print("\n--- MODEL LICENSES (Top 12) ---")
    for k, v in model_lic_dist.most_common(12):
        print(f"  {k:25s}: {v}")
    print("\n--- DATASET LICENSES (Top 10) ---")
    for k, v in dataset_lic_dist.most_common(10):
        print(f"  {k:25s}: {v}")
    print("\n--- COMPATIBILITY LEVELS ---")
    for k, v in compat_level_dist.most_common():
        print(f"  {k:25s}: {v}")
    print("\n--- MODEL SOURCE DISCREPANCY ---")
    for k, v in model_disc_dist.most_common():
        print(f"  {k:35s}: {v}")
    print("\n--- DERIVED LICENSE SHIFT ---")
    for k, v in shift_stats.most_common():
        print(f"  {k:25s}: {v}")
    print(f"\n--- TOP CONFLICT CASES ({len(summary['top_conflict_cases'])}) ---")
    for c in summary["top_conflict_cases"][:8]:
        print(f"  [{c['rule_id']}] {c['model_id']} ({c['model_license']}) <- {c['upstream_entity']} ({c['upstream_license']})")


if __name__ == "__main__":
    main()
