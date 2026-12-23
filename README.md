# AI 谱系及开源许可证分析

《开源软件开发导论》实践 4-2 · 第 24 组

李雨豪（24371018）、张世涵（24371418）、钱畅（23371322）

给定一个 Hugging Face 仓库，可以查它声明了什么许可、用了哪些训练数据、从哪些基模型衍生，以及哪项上游条件需要回到原文确认。也可以从数据集出发反查模型。

## 本地演示

在文件管理器中打开 [web/index.html](web/index.html)，保持 `web` 目录中的四个文件在一起。离线可搜索、筛选、查看图谱、导出 Markdown 和 JSON。点击 Hugging Face 原文链接时需要联网。

1. 搜索 `DeepSeek-R1-Distill-Qwen-7B`，选择「查看图谱」，从一跳切到两跳。点击箭头查看模型卡表格证据。
2. 切换到「数据集」，搜索 `bookcorpus`。7 个模型引用了它，其中 6 个有训练证据。选择一个模型查看其许可来源。
3. 在「风险与证据」按 `R09` 筛选，核对触发原因与最终等级。在「样本统计」查看总体分布。详细步骤见[答辩讲稿](docs/final/答辩讲稿.md)。

## 本次结果

| 项目 | 2026-12-23 补采后的本地快照 |
|---|---|
| 收录记录 | 697 个模型、252 个数据集 |
| 关系 | 420 对模型衍生关系、210 对训练关系、25 对评测关系、272 对用途待核实引用 |
| 证据 | 849 份卡片正文、107 份许可文件内容、64 条仓库别名映射 |
| 图谱 | 1,480 个节点、2,825 条有向边，含外部引用、作者与许可节点 |
| 风险筛查 | 18 条规则、937 条提示。按模型最高等级统计，0 个潜在冲突、202 个需复核、344 个信息不足、141 个可能兼容、10 个兼容 |
| 验证 | 29 项自动化测试，含 54 个定向回归案例。另有 80 项独立复核任务待两名组员标注 |

只收集公开元数据与可访问的文档内容。数据集提及、训练用途和评测用途分别记录。主许可与多个候选项同时保留。结果仅用于定位需核实的证据，不构成法律判断。零个最高等级冲突不能证明样本均可商用。

[结题报告](docs/final/结题报告.md) · [数据字典与规则](docs/data_dictionary.md) · [独立复核手册](docs/annotation_guide.md) · [汇总统计](data/analysis/summary.json) · [评估结果](data/analysis/evaluation.json) · [中期材料](docs/midterm/)

## 从快照复现

在仓库根目录执行。Python 3.10+，分析、API、离线网页和测试只用标准库或浏览器原生功能，无需账号。重新分析前请关闭正打开本地 SQLite 文件的工具。服务启动后会缓存数据，重新生成后重启服务。

```powershell
python -X utf8 src/run_analysis.py
python -X utf8 src/evaluate.py
python -X utf8 -m unittest discover -s tests -v
python -X utf8 src/serve_api.py 8765
```

浏览器打开 [本地服务](http://127.0.0.1:8765/)，用 Ctrl+C 停止。测试会在回环地址短暂启动随机端口的 HTTP 服务，无需公网。需要重绘报告中的两幅图时，安装 `matplotlib` 并准备微软雅黑或 Noto Sans CJK SC 等中文字体，执行 `python -X utf8 src/generate_charts.py`。仓库已有生成的 PNG。

## 数据流与文件

| 阶段 | 实现 | 输出 |
|---|---|---|
| 采样、补齐与别名 | `collect_hf.py`、`expand_sample.py`、`enrich_closure.py` | [快照](data/raw/snapshot.json)、[日志](data/raw/collect_log.json) |
| 关系与许可 | `relations.py`、`license_normalizer.py` | [对象与关系 CSV](data/processed/)、[许可画像](data/analysis/license_profiles.json) |
| 追溯与风险筛查 | `build_graph.py`、`compatibility_analyzer.py` | [图谱](data/analysis/supply_chain_graph.json)、[全部报告](data/analysis/compatibility_reports.json)、[逐项提示](data/analysis/conflicts_and_findings.csv) |
| 生成与查询 | `run_analysis.py`、`export_sqlite.py`、`serve_api.py` | [代表性出处卡](data/analysis/provenance_cards/)、`web/app_data.js`、本地 `data/analysis/analysis.sqlite3` |
| 验证 | `evaluate.py`、`tests/` | [固定案例与复核表](data/review/)、[评估 JSON](data/analysis/evaluation.json) |

Python 脚本都在 [src](src/) 下。SQLite 是可重建索引，不纳入 Git。每个模型都可从网页导出，批量卡片只保留排名靠前的模型和 [固定案例](docs/case_studies.txt)。报告文字对应当前快照，换样后需要按新统计更新文字和案例。

## 本机只读 API

| GET 路径 | 参数与返回值 |
|---|---|
| `/api/summary` | 覆盖率、分布和图谱统计 |
| `/api/catalog` | 与离线网页相同的模型、数据集及网络数据 |
| `/api/search?q=Qwen&license=Apache-2.0&limit=5` | 模型报告列表。可用 `q`、`license`、`level`、`commercial`、`author`、`task`、`min_downloads`、`limit` 和 `offset` |
| `/api/datasets?dataset_id=bookcorpus/bookcorpus` | 单个数据集和引用它的模型。省略 ID 按列表查询，支持上述筛选中除 `level` 外的条件 |
| `/api/provenance?model_id=google-bert/bert-base-uncased` | 许可、报告、上游路径、直接下游、训练数据和全部数据集引用 |
| `/api/license-conflicts?level=Needs%20Legal%20Review` | 按模型最终等级筛选，默认 `Conflict`。逐项规则提示另见 CSV 或网页 |
| `/api/network?node_id=model:Qwen/Qwen3-8B&hops=2` | 一跳或两跳邻域，数据集用 `dataset:` 前缀。省略节点时返回图统计 |

列表的 `count` 为分页前总数，`limit` 可取 1 至 500，默认 100。非法分页、负下载量或无效跳数返回 400，未知对象或接口返回 404。查询中有空格、中文等字符时请按 URL 编码。

## 可选的联网采集

固定快照已经够用。下列命令会更新本地原始数据和分析结果。为保留结题基线，可在项目副本中试验。不同日期的排行和访问权限会改变结果。

```powershell
python -X utf8 src/expand_sample.py --models 750 --datasets 280
python -X utf8 src/enrich_closure.py
python -X utf8 src/run_analysis.py
python -X utf8 src/evaluate.py --review-dir data/review_next
```

`expand_sample.py` 增量补足指定目标，`enrich_closure.py` 尝试补齐未收录的上游，相关缓存位于 `data/raw/.cache/`。`collect_hf.py` 单独运行会从初始采样方案重建并替换快照。抓取失败时保留日志和外部节点，不尝试取得受限内容。公开分发上游卡片与许可文本片段之前，请按来源和版本核对其使用条件。
