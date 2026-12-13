# 模型—数据集出处卡片：`ASLP-lab/YingMusic-Singer-Plus`

- **Hugging Face 链接**：https://huggingface.co/ASLP-lab/YingMusic-Singer-Plus
- **作者 / 组织**：ASLP-lab
- **任务类型**：未声明
- **下载量 / 点赞量**：13,246 / 9
- **规范化许可证**：`CC-BY-4.0`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Conflict`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 无限制 |
| 领域限制 | 无 |

## 2. 上游基模型谱系
- 未在元数据中声明上游基模型

## 3. 关联训练数据集
- `ASLP-lab/LyricEditBench` — 许可证：`CC-BY-NC-SA-4.0`

## 4. 兼容性分析与证据链
- **[Conflict] 商用模型使用非商用/学术限用训练数据集** (`R09_COMMERCIAL_MODEL_NC_DATASET`)
  - 说明：模型 ASLP-lab/YingMusic-Singer-Plus (CC-BY-4.0) 支持商用，但其训练数据集 ASLP-lab/LyricEditBench 采用 CC-BY-NC-SA-4.0（非商用），存在高风险许可冲突。
  - 证据：https://huggingface.co/ASLP-lab/YingMusic-Singer-Plus, https://huggingface.co/datasets/ASLP-lab/LyricEditBench
