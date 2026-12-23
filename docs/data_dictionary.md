# 数据字典与判定规则

所有文件相对仓库根目录。JSON 与 JS 使用 UTF-8，CSV 使用 UTF-8，读取时可用 `utf-8-sig`。实体 ID 保留大小写。模型、数据集、许可和作者的图节点分别使用 `model:`、`dataset:`、`license:`、`author:` 前缀，避免同名覆盖。引用方向从当前对象指向来源。

## 采集与清洗

| 位置 | 主要字段 | 定义 |
|---|---|---|
| `data/raw/snapshot.json` | `base_collected_at, collected_at, counts` | 起始快照、最后补采的 UTC 时间、四类记录数。各仓库的观察时间不完全相同 |
| `models[], datasets[]` | `id, author, downloads, likes, tags, pipeline_tag, lastModified, gated, sha, cardData` | Hub 原始信息。早期记录可能缺少版本。作者缺失时列表使用仓库名前缀，缺失下载量在列表按 0 展示 |
| 实体内附加字段 | `_readme_text, _yaml_front_matter, _license_file, _license_text, _retrieved_at` | 可读的卡片片段、头部元数据、根目录许可文件名与内容片段、增量采集时间。未返回的正文或文件不等同于不存在 |
| `aliases.models, aliases.datasets` | 旧 ID → 实际 ID | 记录平台返回的规范名称。归一化后同一对实体只保留一条同类依赖 |
| `data/raw/collect_log.json` | `batches, errors, enrichment, counts` | 初次扩采批次、初次错误、后续逐轮补采和当前数量。`error_count` 计顶层错误，后续错误另列，重试可能重复同一对象 |
| `data/processed/models.csv` | `model_id, author, pipeline_tag, downloads, likes, last_modified, gated, license_tags, yaml_license, has_readme, base_models, datasets_count, url` | 一行一个已收录模型，`base_models` 为直接基模型，`datasets_count` 只统计训练关系 |
| `data/processed/datasets.csv` | `dataset_id, languages, task_categories` 及共用列 | 一行一个已收录数据集，语言与任务列表分别最多展示 8 项和 6 项 |

实体 CSV 的列表用分号连接。模型及数据集清单按下载量降序。简化 YAML 解析器覆盖常见标量和列表，嵌套结构优先参考 API 卡片字段。头部格式异常时仍可能漏读。

## 依赖与证据

`model_dataset_edges.csv` 以 `model_id, dataset_id` 为键。`model_model_edges.csv` 以 `child_model_id, parent_model_id` 为键。共用 `relation_type, source, confidence, evidence_url, evidence_text`。证据包含原句节选、元数据摘要或模型表格行。优先使用提交版本链接，缺失版本时回退到仓库主页或 main。

| 关系 | 记录条件 |
|---|---|
| `trained_on` | 卡片中有训练、预训练、微调、对齐或训练划分的文本依据 |
| `evaluated_on` | 有评测或验证用途文本，且没有找到优先的训练证据。可能包括评测示例 |
| `dataset_reference` | 只有标签、头部等一般性引用，或未能区分用途 |
| `finetuned_from, quantized_from, merged_from` | 微调或适配、量化、合并 |
| `distilled_from, converted_from, derived_from` | 蒸馏、格式转换、一般衍生。蒸馏模型表中写明 Base Model 时记一般衍生，不能由此确定教师模型 |
| `created_by, licensed_under` | 指向作者和主许可，仅在完整图谱中存储 |

同一模型和数据集兼有训练与评测时，主关系按训练、评测、一般引用依次保留。`high` 表示显式类型标签、明确表格对应或相关语句含仓库链接等，`medium` 包括正文名称匹配、根据模型名推测子类型等，`low` 用于未确认用途的引用。这些等级不代表统计概率。

## 规范化与图

[许可画像](../data/analysis/license_profiles.json) 中 `models` 和 `datasets` 按 ID 索引。

- `raw_tag_licenses, yaml_licenses, yaml_license_name, yaml_license_link` 保存声明，`readme_detected_licenses, license_file_licenses` 保存匹配结果。
- `canonical_license` 是用于统计的主类别。优先取明确标签，其次为可识别的许可名称、YAML 或 cardData 声明、许可文件、正文，最后保留自定义或未知状态。`primary_source` 标明其来源。
- `declared_licenses` 保存已归类的声明，`license_candidates` 另纳入正文候选。多许可不能仅凭排列顺序判断“同时适用”或“任选其一”。`Custom/Other` 表示有声明但未能归入具体规则，`Unspecified` 表示未识别到明确声明。
- `discrepancy_type, discrepancy_detail, needs_review` 标记多声明、额外提及、来源差异或仅有正文等情况。`consistent` 仅表示没命中差异规则。`card_url, license_file_url, card_excerpt, license_excerpt` 供查证。
- `profile` 包含 `commercial_use, attribution, share_alike, derivative_restrictions, field_restrictions` 及家族、标识和说明。自定义协议按家族归类，版本与精确适用条件需要回看原文。

[图谱](../data/analysis/supply_chain_graph.json) 的 `nodes` 和 `edges` 含作者与主许可。`external_stub=true` 表示只知道引用 ID，没有采集到该对象的档案。节点统计包括外部占位，许可分布和风险分母不包括。上游查询广度优先，最多 6 跳，每个祖先保留一条最短路径。网页展示模型和数据集的邻域，许可作为节点属性。API 邻域可附带许可节点，停止从许可节点继续展开。

## 风险与判定优先级

[模型报告](../data/analysis/compatibility_reports.json) 每个模型一条。`upstream_terms` 针对上游模型与直接训练数据，从已知条件中按维度选出限制最强的一项，`sources` 指向对应实体，`unresolved` 单列待核实来源。概览不推断所有条件自动传递到权重。

| 规则 | 触发条件 |
|---|---|
| R01 / R02 / R03 | 自身许可未知、自定义、来源或范围待核实 |
| R04 / R05 / R06 | 基模型非商用而下游允许商用、受限基模型转向宽松声明、上游共享条件未沿用 |
| R07 / R08 | 上游定制条款需确认、上游许可缺失或未收录 |
| R09 / R10 | 模型商用范围与非商用或学术限用训练数据存在张力、训练数据带有相同方式共享条件 |
| R11 / R12 | 训练数据许可为其他类、未知或未收录 |
| R13 / R14 | 模型自身有领域或商业门槛、训练数据许可来源或范围不明确 |
| R15 / R16 | 直接父节点超过 8 个、上游模型许可声明有疑问 |
| R17 / R18 | 数据集用途不清、缺少基模型及可用训练或一般引用线索 |

每条 `findings` 记录规则编号、名称、等级、严重度、来源对象、说明、路径和证据。多跳、中低置信度、聚合仓库或相关许可需核实，会把冲突信号降为复核。最终取最高优先级，依次为 `Conflict`、`Needs Legal Review`、`Insufficient Information`。未触发提示且有直接训练证据、自身与已知上游均属宽松或公共领域类别时取 `Compatible`，其余无提示情形取 `Likely Compatible`。

[提示明细](../data/analysis/conflicts_and_findings.csv) 每条提示一行，`finding_level` 是该提示的等级，`overall_level` 是模型最终等级。`summary.json` 中 `coverage` 记录匹配数与剔除聚合仓库后的可比模型对数，`derived_license_shift` 的口径为所有两端已收录的直接父子对。

## SQLite 查询

运行分析后，本地 `data/analysis/analysis.sqlite3` 包含 `nodes, edges, declarations, findings, snapshot` 五张表和 `training` 视图。以下查询复核训练覆盖率与主要规则分布。

```sql
SELECT COUNT(*) AS training_pairs, SUM(external = 0) AS matched_pairs,
       COUNT(DISTINCT model) AS models, COUNT(DISTINCT dataset) AS dataset_ids
FROM training;

SELECT rule, COUNT(*) AS signals, COUNT(DISTINCT model) AS affected_models
FROM findings GROUP BY rule ORDER BY signals DESC;

SELECT source, relation, evidence_url FROM edges
WHERE target = 'dataset:bookcorpus/bookcorpus' ORDER BY relation;
```
