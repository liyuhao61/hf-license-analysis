#!/usr/bin/env python3
"""
Module 2: Multi-source License Extraction & 5-Dimension Structured Profiler (许可规范)

Extracts license declarations from:
  1) Hugging Face platform `license:` tags
  2) Model/Dataset Card YAML front matter (`license`, `license_name`, `license_link`)
  3) README body text (regex cues for SPDX / community / non-commercial licenses)

Normalizes aliases into canonical IDs and maps each to the 5-dimension profile:
  - commercial_use:          商用 / 受限商用 / 非商用 / 仅限学术 / 未声明
  - attribution:             需署名 / 无需署名 / 未声明
  - share_alike:             Share-Alike / 无 / 未声明
  - derivative_restrictions: 无限制 / 条件限制 / 严格限制 / 未声明
  - field_restrictions:      无 / 有领域/用途限制 / 未声明
"""

from __future__ import annotations

import re
from typing import Any

# Canonical license knowledge base (5-dimension structured profiles)
LICENSE_KB: dict[str, dict[str, Any]] = {
    "Apache-2.0": {
        "family": "Permissive",
        "spdx": "Apache-2.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "宽松开源许可，允许商用与衍生，需保留版权与变更声明。",
    },
    "MIT": {
        "family": "Permissive",
        "spdx": "MIT",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "极宽松开源许可，允许商用、微调与闭源再分发，需保留版权声明。",
    },
    "BSD-3-Clause": {
        "family": "Permissive",
        "spdx": "BSD-3-Clause",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "宽松许可，允许商用与修改，禁止未经授权使用原作者背书。",
    },
    "BSD-2-Clause": {
        "family": "Permissive",
        "spdx": "BSD-2-Clause",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "宽松许可，需保留版权与免责声明。",
    },
    "Unlicense": {
        "family": "Public Domain",
        "spdx": "Unlicense",
        "commercial_use": "商用",
        "attribution": "无需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "公有领域献出，无署名及衍生限制。",
    },
    "CC0-1.0": {
        "family": "Public Domain",
        "spdx": "CC0-1.0",
        "commercial_use": "商用",
        "attribution": "无需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "放弃版权至公有领域，允许无限制商用与衍生。",
    },
    "CC-BY-4.0": {
        "family": "Permissive-Data",
        "spdx": "CC-BY-4.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "知识共享署名 4.0，允许商用与改编，必须给出适当署名。",
    },
    "CC-BY-3.0": {
        "family": "Permissive-Data",
        "spdx": "CC-BY-3.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "知识共享署名 3.0，允许商用与改编，需署名。",
    },
    "ODC-BY-1.0": {
        "family": "Permissive-Data",
        "spdx": "ODC-By-1.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "开放数据署名许可，允许商用与派生数据库，需署名。",
    },
    "CDLA-Permissive-2.0": {
        "family": "Permissive-Data",
        "spdx": "CDLA-Permissive-2.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "无限制",
        "field_restrictions": "无",
        "notes": "社区数据许可协议（宽松版），支持模型训练与商用。",
    },
    "CC-BY-SA-4.0": {
        "family": "Copyleft-Data",
        "spdx": "CC-BY-SA-4.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "知识共享署名-相同方式共享 4.0，衍生作品须以兼容的 SA 许可发布。",
    },
    "CC-BY-SA-3.0": {
        "family": "Copyleft-Data",
        "spdx": "CC-BY-SA-3.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "知识共享署名-相同方式共享 3.0，衍生作品须采用相同方式共享。",
    },
    "ODbL-1.0": {
        "family": "Copyleft-Data",
        "spdx": "ODbL-1.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "开放数据库许可，派生数据库须采用相同方式共享。",
    },
    "MPL-2.0": {
        "family": "Weak-Copyleft",
        "spdx": "MPL-2.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "文件级弱著佐权许可，修改的文件须以 MPL-2.0 开源。",
    },
    "LGPL-3.0": {
        "family": "Weak-Copyleft",
        "spdx": "LGPL-3.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "库级弱著佐权许可，修改库本身须以 LGPL 开源。",
    },
    "GPL-3.0": {
        "family": "Strong-Copyleft",
        "spdx": "GPL-3.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "强著佐权许可，衍生作品分发须整体以 GPL-3.0 开源。",
    },
    "AGPL-3.0": {
        "family": "Strong-Copyleft",
        "spdx": "AGPL-3.0",
        "commercial_use": "商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "无",
        "notes": "网络强著佐权许可，网络服务部署亦触发源码公开义务。",
    },
    "CC-BY-NC-4.0": {
        "family": "Non-Commercial",
        "spdx": "CC-BY-NC-4.0",
        "commercial_use": "非商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "禁止商业用途，若用于训练商用模型存在高兼容风险。",
    },
    "CC-BY-NC-SA-4.0": {
        "family": "Non-Commercial",
        "spdx": "CC-BY-NC-SA-4.0",
        "commercial_use": "非商用",
        "attribution": "需署名",
        "share_alike": "Share-Alike",
        "derivative_restrictions": "严格限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "同时限制非商用与相同方式共享，商用模型直接冲突。",
    },
    "CC-BY-NC-ND-4.0": {
        "family": "Non-Commercial",
        "spdx": "CC-BY-NC-ND-4.0",
        "commercial_use": "非商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "严格限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "禁止商用且禁止分发衍生作品，微调/蒸馏风险极高。",
    },
    "Academic-Research-Only": {
        "family": "Non-Commercial",
        "spdx": "NONE",
        "commercial_use": "仅限学术",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "严格限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "仅限学术研究或非商业评估，禁止商用部署。",
    },
    "Llama-Community": {
        "family": "Custom-AI-Model",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "Meta Llama 社区许可：MAU>7亿需额外授权，衍生模型名须含 Llama，且须附带 Acceptable Use Policy。",
    },
    "Gemma-Terms-of-Use": {
        "family": "Custom-AI-Model",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "Google Gemma 使用条款：允许商用但须传递禁止用途政策（Prohibited Use Policy）与再分发声明。",
    },
    "OpenRAIL": {
        "family": "RAIL",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "负责任 AI 许可（CreativeML OpenRAIL / BigScience RAIL），允许商用但强制向下游传递用途限制条款。",
    },
    "FLUX-1-Dev-NC": {
        "family": "Non-Commercial",
        "spdx": "NONE",
        "commercial_use": "非商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "Black Forest Labs FLUX.1-dev 非商业许可，商用需另购商业授权。",
    },
    "Stability-Community": {
        "family": "Custom-AI-Model",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "Stability AI 社区许可：年收入超 100 万美元组织须申请企业授权。",
    },
    "Qwen-Research": {
        "family": "Custom-AI-Model",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "Qwen 定制研究/社区许可，部分大参数版本含月活或研究用途限制。",
    },
    "DeepSeek-License": {
        "family": "Custom-AI-Model",
        "spdx": "NONE",
        "commercial_use": "受限商用",
        "attribution": "需署名",
        "share_alike": "无",
        "derivative_restrictions": "条件限制",
        "field_restrictions": "有领域/用途限制",
        "notes": "DeepSeek 模型许可：支持商用但附带下游用途限制与声明传递义务。",
    },
    "Custom/Other": {
        "family": "Custom-Other",
        "spdx": "NONE",
        "commercial_use": "未声明",
        "attribution": "未声明",
        "share_alike": "未声明",
        "derivative_restrictions": "未声明",
        "field_restrictions": "未声明",
        "notes": "标注为 other 或自定义协议，未匹配到标准条款模板，需人工查阅原文复核。",
    },
    "Unspecified": {
        "family": "Unspecified",
        "spdx": "NONE",
        "commercial_use": "未声明",
        "attribution": "未声明",
        "share_alike": "未声明",
        "derivative_restrictions": "未声明",
        "field_restrictions": "未声明",
        "notes": "平台标签与模型/数据集卡中均未声明明确许可证，存在合规盲区。",
    },
}

# Alias normalization table (case-insensitive substring / exact rules)
EXACT_ALIAS_MAP: dict[str, str] = {
    "apache-2.0": "Apache-2.0",
    "apache 2.0": "Apache-2.0",
    "apache2": "Apache-2.0",
    "apache-2": "Apache-2.0",
    "mit": "MIT",
    "bsd-3-clause": "BSD-3-Clause",
    "bsd-2-clause": "BSD-2-Clause",
    "bsd": "BSD-3-Clause",
    "unlicense": "Unlicense",
    "cc0-1.0": "CC0-1.0",
    "cc0": "CC0-1.0",
    "cc-by-4.0": "CC-BY-4.0",
    "cc-by-3.0": "CC-BY-3.0",
    "cc-by-2.0": "CC-BY-3.0",
    "cc-by-sa-4.0": "CC-BY-SA-4.0",
    "cc-by-sa-3.0": "CC-BY-SA-3.0",
    "cc-by-nc-4.0": "CC-BY-NC-4.0",
    "cc-by-nc-3.0": "CC-BY-NC-4.0",
    "cc-by-nc-sa-4.0": "CC-BY-NC-SA-4.0",
    "cc-by-nc-sa-3.0": "CC-BY-NC-SA-4.0",
    "cc-by-nc-nd-4.0": "CC-BY-NC-ND-4.0",
    "odc-by": "ODC-BY-1.0",
    "odc-by-1.0": "ODC-BY-1.0",
    "odbl": "ODbL-1.0",
    "odbl-1.0": "ODbL-1.0",
    "cdla-permissive-2.0": "CDLA-Permissive-2.0",
    "cdla-permissive-1.0": "CDLA-Permissive-2.0",
    "mpl-2.0": "MPL-2.0",
    "lgpl-3.0": "LGPL-3.0",
    "lgpl": "LGPL-3.0",
    "gpl-3.0": "GPL-3.0",
    "gpl-2.0": "GPL-3.0",
    "gpl": "GPL-3.0",
    "agpl-3.0": "AGPL-3.0",
    "llama2": "Llama-Community",
    "llama3": "Llama-Community",
    "llama3.1": "Llama-Community",
    "llama3.2": "Llama-Community",
    "llama3.3": "Llama-Community",
    "gemma": "Gemma-Terms-of-Use",
    "openrail": "OpenRAIL",
    "openrail++": "OpenRAIL",
    "creativeml-openrail-m": "OpenRAIL",
    "bigscience-bloom-rail-1.0": "OpenRAIL",
    "rail": "OpenRAIL",
    "unknown": "Unspecified",
    "none": "Unspecified",
    "": "Unspecified",
    "other": "Custom/Other",
}

README_PATTERNS: list[tuple[str, str]] = [
    (r"\bflux\.?1[\-\s]*dev\s+non[\-\s]*commercial\b", "FLUX-1-Dev-NC"),
    (r"\bllama\s*3(?:\.[123])?\s+community\s+license\b|\bmeta\s+llama\s+[23]\b.*?\blicense\b", "Llama-Community"),
    (r"\bgemma\s+terms\s+of\s+use\b|\bgemma\s+license\b", "Gemma-Terms-of-Use"),
    (r"\bstability\s+ai\s+community\s+license\b", "Stability-Community"),
    (r"\bcreativeml\s+openrail|\bopenrail\+\+|\bbigscience\s+rail\b", "OpenRAIL"),
    (r"\bdeepseek\s+model\s+license\b", "DeepSeek-License"),
    (r"\bqwen\s+research\s+license\b|\bqwen\s+license\b", "Qwen-Research"),
    (r"\bcc[\-\s]*by[\-\s]*nc[\-\s]*nd(?:[\-\s]*[34]\.0)?\b", "CC-BY-NC-ND-4.0"),
    (r"\bcc[\-\s]*by[\-\s]*nc[\-\s]*sa(?:[\-\s]*[34]\.0)?\b", "CC-BY-NC-SA-4.0"),
    (r"\bcc[\-\s]*by[\-\s]*nc(?:[\-\s]*[34]\.0)?\b|non[\-\s]*commercial\s+use\s+only", "CC-BY-NC-4.0"),
    (r"\bfor\s+(?:academic|research)\s+(?:purposes\s+)?only\b|\bnon[\-\s]*commercial\s+research\s+only\b", "Academic-Research-Only"),
    (r"\bcc[\-\s]*by[\-\s]*sa[\-\s]*4\.0\b", "CC-BY-SA-4.0"),
    (r"\bcc[\-\s]*by[\-\s]*sa[\-\s]*3\.0\b", "CC-BY-SA-3.0"),
    (r"\bcc[\-\s]*by[\-\s]*4\.0\b", "CC-BY-4.0"),
    (r"\bcc[\-\s]*by[\-\s]*3\.0\b", "CC-BY-3.0"),
    (r"\bcc0[\-\s]*1\.0\b|\bcreative\s+commons\s+zero\b", "CC0-1.0"),
    (r"\bodc[\-\s]*by\b", "ODC-BY-1.0"),
    (r"\bodbl\b", "ODbL-1.0"),
    (r"\bapache[\-\s]*(?:license[\-\s]*)?(?:version\s*)?2\.0\b", "Apache-2.0"),
    (r"\bmit\s+license\b|\blicensed\s+under\s+(?:the\s+)?mit\b", "MIT"),
    (r"\bbsd[\-\s]*3[\-\s]*clause\b", "BSD-3-Clause"),
    (r"\bbsd[\-\s]*2[\-\s]*clause\b", "BSD-2-Clause"),
    (r"\bagpl[\-\s]*3\.0\b", "AGPL-3.0"),
    (r"\bgpl[\-\s]*3\.0\b|\bgnu\s+general\s+public\s+license\b", "GPL-3.0"),
    (r"\blgpl[\-\s]*3\.0\b", "LGPL-3.0"),
    (r"\bmpl[\-\s]*2\.0\b", "MPL-2.0"),
]


def normalize_single_license(raw: str | None) -> str:
    if not raw:
        return "Unspecified"
    s = str(raw).strip().lower()
    if s in EXACT_ALIAS_MAP:
        return EXACT_ALIAS_MAP[s]
    if "flux" in s and ("nc" in s or "non-commercial" in s or "dev" in s):
        return "FLUX-1-Dev-NC"
    if "llama" in s:
        return "Llama-Community"
    if "gemma" in s:
        return "Gemma-Terms-of-Use"
    if "stability" in s:
        return "Stability-Community"
    if "openrail" in s or "rail" in s:
        return "OpenRAIL"
    if "deepseek" in s:
        return "DeepSeek-License"
    if "qwen" in s and ("research" in s or "license" in s):
        return "Qwen-Research"
    if "apache" in s and "2" in s:
        return "Apache-2.0"
    if "cc-by-nc-nd" in s:
        return "CC-BY-NC-ND-4.0"
    if "cc-by-nc-sa" in s:
        return "CC-BY-NC-SA-4.0"
    if "cc-by-nc" in s or "non-commercial" in s or "noncommercial" in s:
        return "CC-BY-NC-4.0"
    if "cc-by-sa-4" in s:
        return "CC-BY-SA-4.0"
    if "cc-by-sa" in s:
        return "CC-BY-SA-3.0"
    if "cc-by-4" in s:
        return "CC-BY-4.0"
    if "cc-by" in s:
        return "CC-BY-3.0"
    if "cc0" in s:
        return "CC0-1.0"
    if "bsd-3" in s:
        return "BSD-3-Clause"
    if "bsd-2" in s:
        return "BSD-2-Clause"
    if "agpl" in s:
        return "AGPL-3.0"
    if "lgpl" in s:
        return "LGPL-3.0"
    if "gpl" in s:
        return "GPL-3.0"
    if "mpl" in s:
        return "MPL-2.0"
    if "odc-by" in s:
        return "ODC-BY-1.0"
    if "odbl" in s:
        return "ODbL-1.0"
    if "cdla" in s and "permissive" in s:
        return "CDLA-Permissive-2.0"
    if "academic" in s or "research-only" in s or "research only" in s:
        return "Academic-Research-Only"
    if "mit" == s or s.startswith("mit "):
        return "MIT"
    return "Custom/Other"


def extract_readme_licenses(readme_text: str | None) -> list[str]:
    """Scan README body (excluding YAML front matter) for explicit license declarations."""
    if not readme_text:
        return []
    # Strip YAML front matter
    body = re.sub(r"^\ufeff?---\s*\r?\n.*?\r?\n---\s*", "", readme_text, count=1, flags=re.DOTALL)
    # Focus especially on license section + intro (first 12000 chars)
    sample = body[:12000].lower()
    found: list[str] = []
    for pat, canon in README_PATTERNS:
        if re.search(pat, sample, flags=re.IGNORECASE):
            if canon not in found:
                found.append(canon)
    return found


def extract_entity_license_record(entity: dict[str, Any], entity_type: str = "model") -> dict[str, Any]:
    """
    Multi-source license extraction + reconciliation for a model or dataset.
    Returns canonical license(s), 5-dim profile, source breakdown, and discrepancy flags.
    """
    eid = entity.get("id", "")
    tags = entity.get("tags") or []
    fm = entity.get("_yaml_front_matter") or {}
    card_data = entity.get("cardData") or {}
    readme = entity.get("_readme_text") or ""

    # Source 1: HF platform tags
    raw_tag_lics = [t[len("license:"):] for t in tags if isinstance(t, str) and t.startswith("license:")]
    norm_tag_lics = [normalize_single_license(x) for x in raw_tag_lics]

    # Source 2: YAML front matter & cardData (including license_name)
    yaml_lic_raw = fm.get("license") or card_data.get("license")
    yaml_lic_name = fm.get("license_name") or card_data.get("license_name") or ""
    yaml_lic_link = fm.get("license_link") or card_data.get("license_link") or ""
    yaml_list = [yaml_lic_raw] if isinstance(yaml_lic_raw, str) else (yaml_lic_raw if isinstance(yaml_lic_raw, list) else [])
    norm_yaml_lics = [normalize_single_license(x) for x in yaml_list if str(x).strip()]
    norm_yaml_name = normalize_single_license(yaml_lic_name) if yaml_lic_name else "Unspecified"

    # Source 3: README body text
    readme_lics = extract_readme_licenses(readme)

    # Reconcile primary canonical license with priority:
    #   1) Specific named custom license in license_name (when tag is 'other')
    #   2) Specific standard tag license
    #   3) Specific YAML license
    #   4) README body license (if tag missing or 'other')
    #   5) Custom/Other or Unspecified
    primary = "Unspecified"
    primary_source = "none"

    specific_tags = [x for x in norm_tag_lics if x not in ("Unspecified", "Custom/Other")]
    specific_yaml = [x for x in norm_yaml_lics if x not in ("Unspecified", "Custom/Other")]

    if specific_tags:
        primary = specific_tags[0]
        primary_source = "hf_tag"
    elif norm_yaml_name not in ("Unspecified", "Custom/Other"):
        primary = norm_yaml_name
        primary_source = "yaml_license_name"
    elif specific_yaml:
        primary = specific_yaml[0]
        primary_source = "yaml_front_matter"
    elif readme_lics:
        primary = readme_lics[0]
        primary_source = "readme_text"
    elif "Custom/Other" in norm_tag_lics or "Custom/Other" in norm_yaml_lics or yaml_lic_name:
        primary = "Custom/Other"
        primary_source = "hf_tag_other"

    # Discrepancy detection (Platform tag vs Card/README)
    discrepancy_type = "consistent"
    discrepancy_detail = ""
    if not raw_tag_lics and readme_lics:
        discrepancy_type = "tag_missing_readme_present"
        discrepancy_detail = f"平台缺少 license 标签，但 README 正文提及 {', '.join(readme_lics[:3])}"
    elif "Custom/Other" in norm_tag_lics and primary not in ("Custom/Other", "Unspecified"):
        discrepancy_type = "tag_other_refined_by_card"
        discrepancy_detail = f"平台标签笼统标为 other，通过卡片/正文细化为 {primary}"
    elif specific_tags and readme_lics:
        # Check if README mentions a stricter/different license not in tag
        tag_set = set(specific_tags)
        if primary not in readme_lics:
            # Avoid false alarm when README only mentions an upstream/component license casually
            # Flag if a restrictive license (NC / GPL / Llama / Gemma / RAIL) appears in README while tag is permissive
            primary_fam = LICENSE_KB.get(primary, {}).get("family", "")
            restrictive_in_readme = [
                r for r in readme_lics
                if LICENSE_KB.get(r, {}).get("family") in ("Non-Commercial", "Strong-Copyleft", "Custom-AI-Model", "RAIL")
                and r not in tag_set
            ]
            if primary_fam == "Permissive" and restrictive_in_readme:
                discrepancy_type = "tag_permissive_readme_restrictive"
                discrepancy_detail = f"平台标签为宽松许可 {primary}，但卡片正文出现受限许可表述 {', '.join(restrictive_in_readme[:2])}"
    elif not raw_tag_lics and not readme_lics:
        discrepancy_type = "all_sources_missing"
        discrepancy_detail = "平台标签、YAML 元数据与 README 正文均未识别到明确许可证"

    profile = dict(LICENSE_KB.get(primary, LICENSE_KB["Custom/Other"]))
    url = f"https://huggingface.co/{eid}" if entity_type == "model" else f"https://huggingface.co/datasets/{eid}"

    return {
        "entity_id": eid,
        "entity_type": entity_type,
        "canonical_license": primary,
        "primary_source": primary_source,
        "raw_tag_licenses": raw_tag_lics,
        "yaml_license_name": yaml_lic_name,
        "yaml_license_link": yaml_lic_link,
        "readme_detected_licenses": readme_lics,
        "discrepancy_type": discrepancy_type,
        "discrepancy_detail": discrepancy_detail,
        "profile": profile,
        "evidence_url": url,
    }


def get_license_profile(canonical_license: str) -> dict[str, Any]:
    return dict(LICENSE_KB.get(canonical_license, LICENSE_KB["Custom/Other"]))
