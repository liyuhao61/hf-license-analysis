# 模型—数据集出处卡片：`cross-encoder/ms-marco-MiniLM-L6-v2`

- **Hugging Face 链接**：https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2
- **作者 / 组织**：cross-encoder
- **任务类型**：text-ranking
- **下载量 / 点赞量**：49,861,108 / 331
- **规范化许可证**：`Apache-2.0`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Insufficient Information`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 无限制 |
| 领域限制 | 无 |

许可候选：Apache-2.0。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 0 项上游仍需核实。是否适用于当前权重需分别确认。

- cross-encoder/ms-marco-MiniLM-L6-v2 → cross-encoder/ms-marco-MiniLM-L12-v2 (Hop 1) `quantized_from` -> `cross-encoder/ms-marco-MiniLM-L12-v2` (https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2)
- cross-encoder/ms-marco-MiniLM-L6-v2 → cross-encoder/ms-marco-MiniLM-L12-v2 → microsoft/MiniLM-L12-H384-uncased (Hop 2) `quantized_from` -> `microsoft/MiniLM-L12-H384-uncased` (https://huggingface.co/cross-encoder/ms-marco-MiniLM-L12-v2)

## 3. 数据集引用和用途
- `sentence-transformers/msmarco` · `Unspecified` [用途待核实](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 数据集用途待核实** (`R17_DATASET_ROLE`)
  - 说明：发现 1 项数据集引用，缺少明确训练或评测证据。详见关联列表。
  - 证据：https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2, https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/blob/main/README.md
