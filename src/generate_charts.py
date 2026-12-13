#!/usr/bin/env python3
"""
Generate publication-grade PNG charts from real analysis results (data/analysis/summary.json)
Matching the Group 24 Opening PPT color theme:
  - Forest Green: #235347
  - Warm Terracotta Orange: #D96B27
  - Warm Paper Background: #F7F6F2 / #FFFFFF
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = ROOT / "data" / "analysis" / "summary.json"
OUT_DIR = Path(r"D:\study\kaiyuan\05_中期汇报\assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

PRIMARY = "#235347"
PRIMARY_MID = "#3A7D6B"
ACCENT = "#D96B27"
CONFLICT = "#C93B3B"
REVIEW = "#D9822B"
INSUFF = "#64748B"
LIKELY = "#3B9C82"
COMPAT = "#1F7A54"
INK = "#222B32"
MUTED = "#5F6C7B"
GRID = "#E6E8E3"


def chart_1_license_comparison(summary: dict) -> None:
    """Two-panel chart: Top model licenses (left) & Model vs Dataset license health (right)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("#FFFFFF")

    # Left: Top 9 Model Licenses
    m_dist = summary["model_license_distribution"]
    top_items = list(m_dist.items())[:9]
    labels = [k for k, _ in top_items][::-1]
    vals = [v for _, v in top_items][::-1]
    colors = []
    for k in labels:
        if k in ("Apache-2.0", "MIT", "CC-BY-4.0"):
            colors.append(PRIMARY)
        elif k in ("Unspecified", "Custom/Other"):
            colors.append(INSUFF)
        elif "NC" in k:
            colors.append(CONFLICT)
        else:
            colors.append(ACCENT)

    bars = ax1.barh(labels, vals, color=colors, height=0.64, edgecolor="none")
    ax1.set_title("模型规范化许可证分布（Top 9，N=204）", fontsize=12.5, fontweight="bold", color=INK, pad=10, loc="left")
    ax1.set_xlabel("模型数量", fontsize=10, color=MUTED)
    ax1.set_xlim(0, max(vals) * 1.18)
    ax1.grid(axis="x", linestyle="--", color=GRID, linewidth=0.8)
    ax1.set_axisbelow(True)
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)
    ax1.spines["left"].set_color("#CBD2D9")
    ax1.spines["bottom"].set_color("#CBD2D9")
    ax1.tick_params(axis="both", labelsize=9.5, colors=INK)

    for b, v in zip(bars, vals):
        pct = v / summary["overview"]["models_count"] * 100
        ax1.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v} ({pct:.1f}%)",
                 va="center", ha="left", fontsize=9, fontweight="bold", color=INK)

    # Legend note on left chart
    leg_patches = [
        patches.Patch(color=PRIMARY, label="宽松商用许可"),
        patches.Patch(color=ACCENT, label="受限商用/AI 定制条款"),
        patches.Patch(color=CONFLICT, label="非商用许可"),
        patches.Patch(color=INSUFF, label="未声明 / Other"),
    ]
    ax1.legend(handles=leg_patches, loc="lower right", frameon=True, facecolor="#FAFAFA", edgecolor="#E2E5E0", fontsize=8.5)

    # Right: Model vs Dataset Commercial & Missing Breakdown (100% stacked horizontal bars)
    m_comm = summary["model_commercial_distribution"]
    d_comm = summary["dataset_commercial_distribution"]
    m_tot = summary["overview"]["models_count"]
    d_tot = summary["overview"]["datasets_count"]

    cats = ["商用", "受限商用", "非商用", "未声明"]
    cat_colors = [PRIMARY, ACCENT, CONFLICT, "#94A3B8"]
    m_pcts = [m_comm.get(c, 0) / m_tot * 100 for c in cats]
    d_pcts = [d_comm.get(c, 0) / d_tot * 100 for c in cats]

    y_pos = [1, 0]
    y_labels = [f"模型\n(N={m_tot})", f"数据集\n(N={d_tot})"]
    left_m, left_d = 0.0, 0.0
    for c, col, mp, dp in zip(cats, cat_colors, m_pcts, d_pcts):
        ax2.barh(1, mp, left=left_m, height=0.42, color=col, label=c)
        ax2.barh(0, dp, left=left_d, height=0.42, color=col)
        if mp >= 7:
            ax2.text(left_m + mp / 2, 1, f"{mp:.1f}%", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        if dp >= 7:
            ax2.text(left_d + dp / 2, 0, f"{dp:.1f}%", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        left_m += mp
        left_d += dp

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(y_labels, fontsize=10, fontweight="bold", color=INK)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.6, 1.75)
    ax2.set_xlabel("占比 (%)", fontsize=10, color=MUTED)
    ax2.set_title("模型 vs 数据集商用属性与缺失率对比", fontsize=12.5, fontweight="bold", color=INK, pad=10, loc="left")
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["left"].set_color("#CBD2D9")
    ax2.spines["bottom"].set_color("#CBD2D9")
    ax2.legend(loc="upper center", ncol=4, frameon=False, fontsize=8.8, bbox_to_anchor=(0.5, 0.99))

    # Callout annotation highlighting 35.3% vs 3.9% gap (arrow touches bottom edge cleanly)
    ax2.annotate(
        "数据集商用属性未声明 36.8%\n（其中纯缺失 35.3%，为模型 9 倍）",
        xy=(82, -0.21), xytext=(38, -0.52),
        fontsize=8.6, fontweight="bold", color=CONFLICT,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FEF2F2", edgecolor="#FCA5A5"),
        arrowprops=dict(arrowstyle="->", color=CONFLICT, lw=1.2),
    )

    plt.tight_layout(pad=1.6)
    plt.savefig(OUT_DIR / "chart_license_dist.png", dpi=240, facecolor="#FFFFFF")
    plt.close(fig)


def chart_2_compatibility_and_shifts(summary: dict) -> None:
    """Two-panel chart: 5-Level Compatibility Breakdown (left) & Derived License Shift + Key Rules (right)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={"width_ratios": [1.15, 1.1]})
    fig.patch.set_facecolor("#FFFFFF")

    # Left: 5-level compatibility distribution
    order = [
        ("Compatible", "Compatible\n完全兼容", COMPAT),
        ("Likely Compatible", "Likely Compatible\n基本兼容", LIKELY),
        ("Insufficient Information", "Insufficient Info\n信息不足", INSUFF),
        ("Needs Legal Review", "Needs Legal Review\n需人工/法律复核", REVIEW),
        ("Conflict", "Conflict\n明确冲突", CONFLICT),
    ]
    dist = summary["compatibility_level_distribution"]
    m_tot = summary["overview"]["models_count"]
    labels = [x[1] for x in order][::-1]
    vals = [dist.get(x[0], 0) for x in order][::-1]
    cols = [x[2] for x in order][::-1]

    bars = ax1.barh(labels, vals, color=cols, height=0.58)
    ax1.set_xlim(0, max(vals) * 1.24)
    ax1.set_title("204 个模型五级兼容评估结果分布", fontsize=12.5, fontweight="bold", color=INK, pad=10, loc="left")
    ax1.set_xlabel("模型数量", fontsize=10, color=MUTED)
    ax1.grid(axis="x", linestyle="--", color=GRID, linewidth=0.8)
    ax1.set_axisbelow(True)
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)
    ax1.tick_params(axis="both", labelsize=9.2, colors=INK)

    for b, v in zip(bars, vals):
        pct = v / m_tot * 100
        ax1.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v} ({pct:.1f}%)",
                 va="center", ha="left", fontsize=9.2, fontweight="bold", color=INK)

    # Right: Top triggered risk rules
    rule_labels_cn = {
        "R08_BASE_UNSPECIFIED": "上游基模型许可缺失/未收录",
        "R12_DATASET_UNSPECIFIED": "训练数据集许可缺失/未收录",
        "R13_MODEL_FIELD_POLICY_REVIEW": "模型含定制/领域用途限制",
        "R07_BASE_CUSTOM_POLICY_PASS": "基模型定制条款需核验传递",
        "R02_MODEL_CUSTOM_OTHER": "模型标为 other 自定义许可",
        "R01_MODEL_UNSPECIFIED": "模型自身未声明许可证",
        "R04_BASE_NC_TO_COMMERCIAL": "基模型非商用→衍生可商用冲突",
        "R14_DATASET_TAG_README_CONFLICT": "数据集标签与正文声明冲突",
        "R09_COMMERCIAL_MODEL_NC_DATASET": "商用模型使用非商用数据集冲突",
    }
    rdist = summary["finding_rule_distribution"]
    r_items = [(rule_labels_cn.get(k, k), v, k) for k, v in rdist.items()]
    r_items = r_items[:8][::-1]
    r_names = [x[0] for x in r_items]
    r_vals = [x[1] for x in r_items]
    r_cols = [
        CONFLICT if x[2] in ("R04_BASE_NC_TO_COMMERCIAL", "R09_COMMERCIAL_MODEL_NC_DATASET", "R14_DATASET_TAG_README_CONFLICT")
        else (INSUFF if "UNSPECIFIED" in x[2] else ACCENT)
        for x in r_items
    ]

    bars2 = ax2.barh(r_names, r_vals, color=r_cols, height=0.6)
    ax2.set_xlim(0, max(r_vals) * 1.18)
    ax2.set_title(f"规则引擎检出风险频次（共 {summary['overview']['total_findings']} 条）", fontsize=12.5, fontweight="bold", color=INK, pad=10, loc="left")
    ax2.set_xlabel("触发次数", fontsize=10, color=MUTED)
    ax2.grid(axis="x", linestyle="--", color=GRID, linewidth=0.8)
    ax2.set_axisbelow(True)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.tick_params(axis="both", labelsize=9.0, colors=INK)

    for b, v in zip(bars2, r_vals):
        ax2.text(v + 1.8, b.get_y() + b.get_height() / 2, str(v),
                 va="center", ha="left", fontsize=9.2, fontweight="bold", color=INK)

    plt.tight_layout(pad=1.6)
    plt.savefig(OUT_DIR / "chart_compat_and_rules.png", dpi=240, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    chart_1_license_comparison(summary)
    chart_2_compatibility_and_shifts(summary)
    print("Generated charts in:", OUT_DIR)


if __name__ == "__main__":
    main()
