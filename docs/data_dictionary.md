# 数据字典（Data Dictionary）

对应项目模块一（采集整合）与模块二（许可规范）输出表结构说明。

## 1. 模型表（`data/processed/models.csv`）
| 字段名 | 类型 | 说明 |
|---|---|---|
| `model_id` | string | Hugging Face 模型唯一标识（`org/name`） |
| `author` | string | 模型发布组织或作者 |
| `pipeline_tag` | string | 主任务类型（如 `text-generation`、`feature-extraction`） |
| `downloads` | int | 近 30 天下载量 |
| `likes` | int | 社区点赞数 |
| `last_modified` | string | 最近更新时间戳（ISO-8601） |
| `gated` | bool/str | 是否需要申请访问（Gated Model） |
| `license_tags` | string | 平台 `license:` 标签原始值（分号分隔） |
| `yaml_license` | string | 模型卡 YAML front matter 中的 `license` 字段 |
| `has_readme` | bool | 是否成功抓取模型卡 README.md |
| `base_models` | string | 关联上游基模型 ID 列表 |
| `datasets_count` | int | 关联训练数据集数量 |
| `url` | string | 模型原始页面证据 URL |

## 2. 数据集表（`data/processed/datasets.csv`）
| 字段名 | 类型 | 说明 |
|---|---|---|
| `dataset_id` | string | Hugging Face 数据集唯一标识 |
| `author` | string | 数据集发布组织或作者 |
| `downloads` | int | 近 30 天下载量 |
| `likes` | int | 社区点赞数 |
| `last_modified` | string | 最近更新时间 |
| `gated` | bool/str | 是否受限访问 |
| `license_tags` | string | 平台 `license:` 标签原始值 |
| `yaml_license` | string | 数据集卡 YAML front matter 中的许可字段 |
| `languages` | string | 语言标签列表 |
| `task_categories` | string | 任务类别标签 |
| `has_readme` | bool | 是否成功抓取数据集卡 README.md |
| `url` | string | 数据集原始页面证据 URL |

## 3. 关系表（`model_dataset_edges.csv` & `model_model_edges.csv`）
- `model_dataset_edges.csv`：`model_id`, `dataset_id`, `relation_type` (`trained_on`), `source`, `confidence`, `evidence_url`
- `model_model_edges.csv`：`child_model_id`, `parent_model_id`, `relation_type` (`finetuned_from` / `quantized_from` / `merged_from` / `distilled_from` / `converted_from` / `derived_from`), `source`, `confidence`, `evidence_url`

## 4. 许可证五维结构化画像（`data/analysis/license_profiles.json`）
| 维度字段 | 取值域 |
|---|---|
| `commercial_use` | `商用` / `受限商用` / `非商用` / `仅限学术` / `未声明` |
| `attribution` | `需署名` / `无需署名` / `未声明` |
| `share_alike` | `Share-Alike` / `无` / `未声明` |
| `derivative_restrictions` | `无限制` / `条件限制` / `严格限制` / `未声明` |
| `field_restrictions` | `无` / `有领域/用途限制` / `未声明` |

## 5. 兼容性分析结果（`data/analysis/compatibility_reports.json` & `conflicts_and_findings.csv`）
- 兼容等级枚举：`Compatible` / `Likely Compatible` / `Conflict` / `Insufficient Information` / `Needs Legal Review`
- 每条风险记录均携带 `rule_id`、`rule_name`、`severity`、`upstream_entity`、`explanation` 与 `evidence_urls` 证据链。
