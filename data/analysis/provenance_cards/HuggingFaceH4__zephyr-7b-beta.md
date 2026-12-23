# 模型—数据集出处卡片：`HuggingFaceH4/zephyr-7b-beta`

- **Hugging Face 链接**：https://huggingface.co/HuggingFaceH4/zephyr-7b-beta
- **作者 / 组织**：HuggingFaceH4
- **任务类型**：text-generation
- **下载量 / 点赞量**：50,088 / 1,862
- **规范化许可证**：`MIT`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Insufficient Information`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 无限制 |
| 领域限制 | 无 |

许可候选：MIT。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 1 项上游仍需核实。是否适用于当前权重需分别确认。

- HuggingFaceH4/zephyr-7b-beta → mistralai/Mistral-7B-v0.1 (Hop 1) `finetuned_from` -> `mistralai/Mistral-7B-v0.1` (https://huggingface.co/HuggingFaceH4/zephyr-7b-beta)

## 3. 数据集引用和用途
- `HuggingFaceH4/ultrachat_200k` · `MIT` [用途待核实](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta)
- `HuggingFaceH4/ultrafeedback_binarized` · `MIT` [用途待核实](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta)
- `openbmb/UltraChat` · `MIT` [训练](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta/blob/main/README.md#L246)
- `openbmb/UltraFeedback` · `Unspecified` [训练](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta/blob/main/README.md#L247)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 数据集用途待核实** (`R17_DATASET_ROLE`)
  - 说明：发现 2 项数据集引用，缺少明确训练或评测证据。详见关联列表。
  - 证据：https://huggingface.co/HuggingFaceH4/zephyr-7b-beta, https://huggingface.co/HuggingFaceH4/zephyr-7b-beta/blob/main/README.md
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 HuggingFaceH4/zephyr-7b-beta 引用的训练数据集 openbmb/UltraFeedback 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/HuggingFaceH4/zephyr-7b-beta, https://huggingface.co/datasets/openbmb/UltraFeedback, https://huggingface.co/HuggingFaceH4/zephyr-7b-beta/blob/main/README.md#L247
