"""Generate the figures in docs/final using only the current analysis summary."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/final"
INK, GRAY, BLUE, TEAL, AMBER = "#152F42", "#53687A", "#3158AD", "#007B70", "#B55422"


def figure(title, note):
    fig = plt.figure(figsize=(12, 5.25), facecolor="white")
    fig.text(.04, .89, title, size=20, weight="bold", color=INK)
    fig.text(.04, .80, note, size=11, color=GRAY)
    return fig


def bars(fig, x, heading, rows, total, colors):
    ax = fig.add_axes([x, .105, .44, .52])
    ax.set_xlim(0, 1)
    ax.set_ylim(-.6, len(rows)-.4)
    ax.invert_yaxis()
    ax.axis("off")
    ax.text(0, 1.08, heading, size=13, transform=ax.transAxes, color=INK, weight="bold")
    for i, (label, count) in enumerate(rows):
        ratio = count / max(total, 1)
        color = colors[i] if isinstance(colors, list) else colors
        ax.text(0, i, label, ha="left", va="center", size=10, color=INK)
        ax.barh(i, .43, left=.32, height=.45, color="#EDF1F4")
        ax.barh(i, .43*ratio, left=.32, height=.45, color=color)
        ax.text(.84, i, str(count), ha="right", va="center", size=10, color=INK)
        ax.text(1, i, f"{ratio:.1%}", ha="right", va="center", size=10, color=color)


def save(fig, filename, date):
    fig.text(.04, .035, "第 24 组    /    Hugging Face 公开样本    ·    最近补采 " + date, color=GRAY, size=9)
    fig.savefig(OUT / filename, dpi=145)
    plt.close(fig)


def main():
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    for font in ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei", "Source Han Sans SC"):
        if font in fonts:
            plt.rcParams["font.family"] = font
            break
    else:
        raise RuntimeError("请先安装中文字体，如 Noto Sans CJK SC")
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / "data/analysis/summary.json").read_text(encoding="utf8"))
    date = data["collected_at"][:10]
    fig = figure("模型与数据集的主许可分布", "各列按本类样本总数计算占比。每个仓库仅统计一次，多项许可在详情中保留。")
    for kind, label, color, x in [("model", "模型", BLUE, .04), ("dataset", "数据集", TEAL, .52)]:
        dist = data[kind + "_license_distribution"]
        rows = sorted(dist.items(), key=lambda r: -r[1])
        main_rows = [(key.replace("Unspecified", "未识别"), n) for key, n in rows[:6]]
        main_rows.append(("其余类别合计", sum(n for _, n in rows[6:])))
        total = sum(dist.values())
        bars(fig, x, f"{label}  ·  {total} 个", main_rows, total, [AMBER if k == "未识别" else color for k, _ in main_rows])
    save(fig, "licenses.png", date)
    levels = data["compatibility_level_distribution"]
    roles = data["dataset_roles"]
    fig = figure("引用用途与模型风险分级", "左图按模型和数据集的配对计数，右图按模型计数。只有明确用于训练的配对才进入训练许可规则。")
    rows = [(label, roles.get(k, 0)) for k, label in [
        ("trained_on", "训练或微调"), ("evaluated_on", "评测"), ("dataset_reference", "用途待核实")]]
    bars(fig, .04, f"数据集引用  ·  {sum(roles.values())} 对", rows, sum(roles.values()), [TEAL, BLUE, AMBER])
    rows = [(label, levels.get(k, 0)) for k, label in [
        ("Conflict", "冲突信号"), ("Needs Legal Review", "需要复核"), ("Insufficient Information", "信息不足"),
        ("Likely Compatible", "可能兼容"), ("Compatible", "兼容")]]
    bars(fig, .52, f"最高风险等级  ·  {sum(levels.values())} 个", rows, sum(levels.values()), ["#AC263F", AMBER, GRAY, BLUE, TEAL])
    save(fig, "risks.png", date)


if __name__ == "__main__":
    main()
