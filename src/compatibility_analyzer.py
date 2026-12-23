#!/usr/bin/env python3
"""
Module 4: License Compatibility Rule Engine (兼容分析)

Evaluates each model against:
  1) Its own license completeness & multi-source consistency
  2) Its upstream base models (multi-hop lineage)
  3) Its direct training datasets

Outputs one of the 5 compatibility levels defined in the project design:
  - Compatible
  - Likely Compatible
  - Conflict
  - Insufficient Information
  - Needs Legal Review

Every finding includes:
  - rule_id, rule_name, severity, level, explanation, evidence_urls, upstream_entity
"""

from __future__ import annotations

from typing import Any

from build_graph import SupplyChainGraph
from license_normalizer import get_license_profile

# Level priority for model-level aggregation (highest risk wins)
LEVEL_PRIORITY = {
    "Conflict": 5,
    "Needs Legal Review": 4,
    "Insufficient Information": 3,
    "Likely Compatible": 2,
    "Compatible": 1,
}


def _is_commercial_open(profile: dict[str, Any]) -> bool:
    return profile.get("commercial_use") == "商用"


def _is_non_commercial(profile: dict[str, Any]) -> bool:
    return profile.get("commercial_use") in ("非商用", "仅限学术")


def _is_restricted_commercial(profile: dict[str, Any]) -> bool:
    return profile.get("commercial_use") == "受限商用"


def _is_share_alike(profile: dict[str, Any]) -> bool:
    return profile.get("share_alike") == "Share-Alike"


# Screening order for known terms only. Unknown or ambiguous items stay visible.
TERM_ORDER = {
    "commercial_use": ["商用", "受限商用", "非商用", "仅限学术"],
    "attribution": ["无需署名", "需署名"],
    "share_alike": ["无", "Share-Alike"],
    "derivative_restrictions": ["无限制", "条件限制", "严格限制"],
    "field_restrictions": ["无", "有领域/用途限制"],
}


def summarize_upstream(parents, training, models, datasets):
    """Report terms on upstream items without assuming they bind the child."""
    records = [(f"model:{key}", models.get(key)) for key in parents]
    records += [(f"dataset:{key}", datasets.get(key)) for key in training]
    missing = [key for key, rec in records if not rec or rec.get("needs_review")
               or rec["canonical_license"] in {"Unspecified", "Custom/Other"}]
    result = {}
    for axis, order in TERM_ORDER.items():
        values = {key: rec["profile"][axis] for key, rec in records if rec}
        value = next((v for v in reversed(order) if v in values.values()), "未声明")
        result[axis] = {"value": value, "sources": [k for k, v in values.items() if v == value]}
    return {"count": len(records), "unresolved": missing, "dimensions": result}


def evaluate_model_compatibility(
    model_id: str,
    model_lic_rec: dict[str, Any],
    graph: SupplyChainGraph,
    model_lic_map: dict[str, dict[str, Any]],
    dataset_lic_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    m_lic = model_lic_rec["canonical_license"]
    m_prof = model_lic_rec["profile"]
    m_url = model_lic_rec["evidence_url"]

    # Rule R01: Model license itself is Unspecified
    if m_lic == "Unspecified":
        findings.append({
            "rule_id": "R01_MODEL_UNSPECIFIED",
            "rule_name": "模型未声明许可证",
            "level": "Insufficient Information",
            "severity": "medium",
            "upstream_entity": model_id,
            "upstream_type": "self",
            "upstream_license": "Unspecified",
            "explanation": f"模型 {model_id} 在平台标签、YAML 元数据与 README 中均未识别到明确许可证，无法确认商用或衍生授权边界。",
            "evidence_urls": [m_url],
        })

    # Rule R02: Model uses Custom/Other license
    elif m_lic == "Custom/Other":
        findings.append({
            "rule_id": "R02_MODEL_CUSTOM_OTHER",
            "rule_name": "模型使用自定义或 other 许可",
            "level": "Needs Legal Review",
            "severity": "medium",
            "upstream_entity": model_id,
            "upstream_type": "self",
            "upstream_license": m_lic,
            "explanation": f"模型 {model_id} 标注为 other/自定义协议，超出标准 SPDX 规则边界，需人工审阅原始许可全文。",
            "evidence_urls": [m_url],
        })

    # Rule R03: Platform tag vs README discrepancy (permissive tag vs restrictive README text)
    if model_lic_rec.get("needs_review"):
        findings.append({
            "rule_id": "R03_TAG_README_CONFLICT",
            "rule_name": "模型许可的来源或适用范围待复核",
            "level": "Needs Legal Review",
            "severity": "high",
            "upstream_entity": model_id,
            "upstream_type": "self",
            "upstream_license": m_lic,
            "explanation": model_lic_rec["discrepancy_detail"],
            "evidence_urls": [m_url, f"{m_url}/blob/main/README.md"],
        })

    # Check upstream base models
    upstream_models = graph.get_upstream_base_models(model_id)
    parent_count = sum(u["hop"] == 1 for u in upstream_models)
    aggregate = parent_count > 8
    if aggregate:
        findings.append({
            "rule_id": "R15_AGGREGATE", "rule_name": "多基模型仓库需按文件复核",
            "level": "Needs Legal Review", "severity": "medium", "upstream_entity": model_id,
            "upstream_type": "self", "upstream_license": m_lic,
            "explanation": f"该仓库有 {parent_count} 个直接基模型，需核对具体权重文件对应的许可。",
            "evidence_urls": [m_url],
        })
    for up in upstream_models:
        pid = up["parent_id"]
        rel = up["relation"]
        hop = up["hop"]
        p_rec = model_lic_map.get(pid)
        p_lic = p_rec["canonical_license"] if p_rec else "Unspecified"
        p_prof = p_rec["profile"] if p_rec else get_license_profile("Unspecified")
        p_url = f"https://huggingface.co/{pid}"

        if p_rec and p_rec.get("needs_review"):
            findings.append({
                "rule_id": "R16_BASE_DECLARATIONS", "rule_name": "上游许可的来源或适用范围待复核",
                "level": "Needs Legal Review", "severity": "medium", "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})", "upstream_license": p_lic,
                "explanation": p_rec["discrepancy_detail"], "evidence_urls": [m_url, p_url],
            })

        # Rule R04: Base model Non-Commercial -> Derived model Commercial / Restricted Commercial (Over-permissive!)
        if _is_non_commercial(p_prof) and (_is_commercial_open(m_prof) or _is_restricted_commercial(m_prof)):
            findings.append({
                "rule_id": "R04_BASE_NC_TO_COMMERCIAL",
                "rule_name": "基模型非商用但衍生模型标为可商用/受限商用",
                "level": "Conflict",
                "severity": "high",
                "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})",
                "upstream_license": p_lic,
                "explanation": f"上游基模型 {pid} ({p_lic}) 禁止商用，但衍生模型 {model_id} 标注为 {m_lic}（{m_prof['commercial_use']}），存在过度宽松风险。",
                "evidence_urls": [m_url, p_url],
            })
        # Rule R05: Base model Restricted Commercial (Llama/Gemma/OpenRAIL/Stability/DeepSeek) -> Derived model Permissive (MIT/Apache)
        elif _is_restricted_commercial(p_prof) and _is_commercial_open(m_prof) and m_prof.get("field_restrictions") == "无":
            findings.append({
                "rule_id": "R05_BASE_RESTRICTED_TO_PERMISSIVE",
                "rule_name": "基模型含领域/商业限制但衍生模型标为无限制宽松许可",
                "level": "Conflict",
                "severity": "high",
                "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})",
                "upstream_license": p_lic,
                "explanation": f"上游基模型 {pid} ({p_lic}) 附带用途/商业限制条款，衍生模型 {model_id} 标为宽松许可 {m_lic}，可能遗漏下游条款传递义务。",
                "evidence_urls": [m_url, p_url],
            })
        # Rule R06: Base model Share-Alike -> Derived model non-SA
        elif _is_share_alike(p_prof) and not _is_share_alike(m_prof) and m_lic != "Unspecified":
            findings.append({
                "rule_id": "R06_BASE_SA_VIOLATION",
                "rule_name": "基模型要求相同方式共享但衍生模型未沿用",
                "level": "Conflict",
                "severity": "high",
                "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})",
                "upstream_license": p_lic,
                "explanation": f"上游基模型 {pid} ({p_lic}) 要求 Share-Alike，但衍生模型 {model_id} ({m_lic}) 未采用兼容的相同方式共享许可。",
                "evidence_urls": [m_url, p_url],
            })
        # Rule R07: Base model Custom/Other or Restricted Commercial (even if child matches or is restricted)
        elif p_lic == "Custom/Other" or _is_restricted_commercial(p_prof):
            findings.append({
                "rule_id": "R07_BASE_CUSTOM_POLICY_PASS",
                "rule_name": "基模型含自定义/领域用途政策需核验条款传递",
                "level": "Needs Legal Review",
                "severity": "medium",
                "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})",
                "upstream_license": p_lic,
                "explanation": f"上游基模型 {pid} 采用 {p_lic}，须人工确认衍生模型 {model_id} 是否完整传递了 Acceptable Use / 命名与再分发条款。",
                "evidence_urls": [m_url, p_url],
            })
        # Rule R08: Base model license Unspecified
        elif p_lic == "Unspecified":
            findings.append({
                "rule_id": "R08_BASE_UNSPECIFIED",
                "rule_name": "上游基模型许可信息缺失",
                "level": "Insufficient Information",
                "severity": "low",
                "upstream_entity": pid,
                "upstream_type": f"base_model({rel},hop={hop})",
                "upstream_license": "Unspecified",
                "explanation": f"上游基模型 {pid} 许可未声明或未收录，无法完整验证 {model_id} 的继承兼容性。",
                "evidence_urls": [m_url, p_url],
            })

    # Unconfirmed references stay visible without triggering training-only rules.
    references = [e for e in graph.out_adj.get(f"model:{model_id}", []) if e["relation"] == "dataset_reference"]
    if references:
        findings.append({
            "rule_id": "R17_DATASET_ROLE", "rule_name": "数据集用途待核实",
            "level": "Insufficient Information", "severity": "low", "upstream_entity": model_id,
            "upstream_type": "reference", "upstream_license": m_lic,
            "explanation": f"发现 {len(references)} 项数据集引用，缺少明确训练或评测证据。详见关联列表。",
            "evidence_urls": [m_url, model_lic_rec.get("card_url", m_url)],
        })

    # Check direct training datasets
    ds_edges = graph.get_direct_datasets(model_id)
    for e in ds_edges:
        did = e["target"].replace("dataset:", "", 1)
        d_rec = dataset_lic_map.get(did)
        d_lic = d_rec["canonical_license"] if d_rec else "Unspecified"
        d_prof = d_rec["profile"] if d_rec else get_license_profile("Unspecified")
        d_url = f"https://huggingface.co/datasets/{did}"

        # Rule R09: Commercial model trained on Non-Commercial / Academic-only dataset
        if (_is_commercial_open(m_prof) or _is_restricted_commercial(m_prof)) and _is_non_commercial(d_prof):
            findings.append({
                "rule_id": "R09_COMMERCIAL_MODEL_NC_DATASET",
                "rule_name": "商用模型使用非商用/学术限用训练数据集",
                "level": "Conflict",
                "severity": "high",
                "upstream_entity": did,
                "upstream_type": "training_dataset",
                "upstream_license": d_lic,
                "explanation": f"模型 {model_id} ({m_lic}) 支持商用，但其训练数据集 {did} 采用 {d_lic}（{d_prof['commercial_use']}），存在高风险许可冲突。",
                "evidence_urls": [m_url, d_url],
            })
        # Rule R10: Dataset requires Share-Alike but model is non-SA
        elif _is_share_alike(d_prof) and not _is_share_alike(m_prof) and m_lic != "Unspecified":
            findings.append({
                "rule_id": "R10_SA_DATASET_NON_SA_MODEL",
                "rule_name": "训练数据集含 Share-Alike 条款但模型未沿用",
                "level": "Needs Legal Review",
                "severity": "medium",
                "upstream_entity": did,
                "upstream_type": "training_dataset",
                "upstream_license": d_lic,
                "explanation": f"训练数据集 {did} 采用 {d_lic}（Share-Alike），模型 {model_id} 采用 {m_lic}；模型权重是否构成数据衍生品存在法律边界争议，需人工复核。",
                "evidence_urls": [m_url, d_url],
            })
        # Rule R11: Dataset uses Custom/Other
        elif d_lic == "Custom/Other":
            findings.append({
                "rule_id": "R11_DATASET_CUSTOM_OTHER",
                "rule_name": "训练数据集采用自定义/other 许可",
                "level": "Needs Legal Review",
                "severity": "low",
                "upstream_entity": did,
                "upstream_type": "training_dataset",
                "upstream_license": d_lic,
                "explanation": f"训练数据集 {did} 标注为 Custom/Other，需查阅数据集卡原条款确认是否允许模型训练及商业分发。",
                "evidence_urls": [m_url, d_url],
            })
        # Rule R12: Dataset license Unspecified
        elif d_lic == "Unspecified":
            findings.append({
                "rule_id": "R12_DATASET_UNSPECIFIED",
                "rule_name": "训练数据集许可缺失或外部未收录",
                "level": "Insufficient Information",
                "severity": "low",
                "upstream_entity": did,
                "upstream_type": "training_dataset",
                "upstream_license": "Unspecified",
                "explanation": f"模型 {model_id} 引用的训练数据集 {did} 缺少明确许可信息，无法完成完整合规核验。",
                "evidence_urls": [m_url, d_url],
            })

        # Rule R14: Dataset itself has permissive tag vs restrictive README discrepancy
        if d_rec and d_rec.get("needs_review"):
            findings.append({
                "rule_id": "R14_DATASET_TAG_README_CONFLICT",
                "rule_name": "训练数据集许可的来源或适用范围待复核",
                "level": "Needs Legal Review",
                "severity": "high",
                "upstream_entity": did,
                "upstream_type": "training_dataset",
                "upstream_license": d_lic,
                "explanation": f"训练数据集 {did} 需核对许可来源。{d_rec.get('discrepancy_detail', '')}，需人工复核是否允许商用训练。",
                "evidence_urls": [m_url, d_url, f"{d_url}/blob/main/README.md"],
            })

    # If model itself has restricted commercial/field clauses (Llama/Gemma/OpenRAIL/Stability/DeepSeek) and no Conflict yet
    if _is_restricted_commercial(m_prof) and not any(f["level"] == "Conflict" for f in findings):
        findings.append({
            "rule_id": "R13_MODEL_FIELD_POLICY_REVIEW",
            "rule_name": "模型含领域/商业门槛条款需合规审查",
            "level": "Needs Legal Review",
            "severity": "low",
            "upstream_entity": model_id,
            "upstream_type": "self",
            "upstream_license": m_lic,
            "explanation": f"模型 {model_id} 采用 {m_lic}（{m_prof['notes']}），商业落地前须核对月活/营收门槛与禁止用途清单。",
            "evidence_urls": [m_url],
        })

    if not upstream_models and not ds_edges and not references:
        findings.append({
            "rule_id": "R18_NO_LINEAGE", "rule_name": "缺少可核验的上游信息",
            "level": "Insufficient Information", "severity": "low", "upstream_entity": model_id,
            "upstream_type": "self", "upstream_license": m_lic,
            "explanation": "缺少可核验的训练数据或上游模型记录，当前只能说明自身许可。",
            "evidence_urls": [m_url],
        })

    # Each signal carries its dependency evidence. For ambiguous scopes and
    # multi-parent bundles, keep the reason but defer the result to review.
    parents = {u["parent_id"]: u for u in upstream_models}
    training = {e["target"].removeprefix("dataset:"): e for e in ds_edges}
    for finding in findings:
        key = finding["upstream_entity"]
        is_dataset = finding["upstream_type"] == "training_dataset"
        edge = (training if is_dataset else parents).get(key, {})
        rec = (dataset_lic_map if is_dataset else model_lic_map).get(key, {})
        finding["evidence_text"] = edge.get("evidence_text", "")
        finding["path"] = edge.get("path", [model_id, key] if edge else [model_id])
        urls = [*finding["evidence_urls"], edge.get("evidence_url"), rec.get("card_url"),
                rec.get("license_file_url"), model_lic_rec.get("license_file_url")]
        if finding["upstream_type"] == "reference":
            finding["evidence_text"] = "、".join(e["target"].removeprefix("dataset:") for e in references)
            urls.extend(e.get("evidence_url") for e in references)
        finding["evidence_urls"] = list(dict.fromkeys(url for url in urls if url))
        if finding["level"] == "Conflict" and (
            aggregate or model_lic_rec.get("needs_review") or rec.get("needs_review")
            or edge.get("confidence") in {"medium", "low"} or edge.get("hop", 1) > 1
        ):
            finding.update(level="Needs Legal Review", severity="medium")
            finding["explanation"] += " 依赖关系或许可范围需核实，降级为复核项。"

    if findings:
        overall = max(findings, key=lambda f: LEVEL_PRIORITY[f["level"]])["level"]
    else:
        licenses = [model_lic_map[k] for k in parents] + [dataset_lic_map[k] for k in training]
        clear = all(r["profile"]["family"] in ("Permissive", "Permissive-Data", "Public Domain")
                    for r in [model_lic_rec, *licenses])
        overall = "Compatible" if clear and ds_edges else "Likely Compatible"

    return {
        "model_id": model_id,
        "canonical_license": m_lic,
        "commercial_use": m_prof.get("commercial_use", "未声明"),
        "compatibility_level": overall,
        "upstream_models_count": len(upstream_models),
        "direct_datasets_count": len(ds_edges),
        "pending_datasets_count": len(references),
        "aggregate_repository": aggregate,
        "upstream_terms": summarize_upstream(parents, training, model_lic_map, dataset_lic_map),
        "findings_count": len(findings),
        "findings": findings,
    }
