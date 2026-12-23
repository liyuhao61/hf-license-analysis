# 模型—数据集出处卡片：`allenai/OLMo-2-1124-7B-Instruct`

- **Hugging Face 链接**：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct
- **作者 / 组织**：allenai
- **任务类型**：text-generation
- **下载量 / 点赞量**：40,458 / 52
- **规范化许可证**：`Apache-2.0`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Needs Legal Review`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 无限制 |
| 领域限制 | 无 |

许可候选：Apache-2.0, Gemma-Terms-of-Use。正文还涉及其他许可，需区分模型权重、代码与上游组件。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 4 项上游仍需核实。是否适用于当前权重需分别确认。

- allenai/OLMo-2-1124-7B-Instruct → allenai/OLMo-2-1124-7B-DPO (Hop 1) `finetuned_from` -> `allenai/OLMo-2-1124-7B-DPO` (https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct)
- allenai/OLMo-2-1124-7B-Instruct → allenai/OLMo-2-1124-7B-DPO → allenai/OLMo-2-1124-7B-SFT (Hop 2) `finetuned_from` -> `allenai/OLMo-2-1124-7B-SFT` (https://huggingface.co/allenai/OLMo-2-1124-7B-DPO)
- allenai/OLMo-2-1124-7B-Instruct → allenai/OLMo-2-1124-7B-DPO → allenai/OLMo-2-1124-7B-SFT → allenai/OLMo-2-1124-7B (Hop 3) `finetuned_from` -> `allenai/OLMo-2-1124-7B` (https://huggingface.co/allenai/OLMo-2-1124-7B-SFT/blob/main/README.md)

## 3. 数据集引用和用途
- `allenai/RLVR-GSM` · `MIT` [训练](https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md#L23)
- `allenai/olmo-2-1124-7b-preference-mix` · `ODC-BY-1.0` [训练](https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md#L23)
- `allenai/tulu-3-sft-olmo-2-mixture` · `ODC-BY-1.0` [训练](https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md#L23)

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型许可的来源或适用范围待复核** (`R03_TAG_README_CONFLICT`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct, https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md
- **[Needs Legal Review] 上游许可的来源或适用范围待复核** (`R16_BASE_DECLARATIONS`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct, https://huggingface.co/allenai/OLMo-2-1124-7B-DPO, https://huggingface.co/allenai/OLMo-2-1124-7B-DPO/blob/main/README.md
- **[Needs Legal Review] 上游许可的来源或适用范围待复核** (`R16_BASE_DECLARATIONS`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct, https://huggingface.co/allenai/OLMo-2-1124-7B-SFT, https://huggingface.co/allenai/OLMo-2-1124-7B-DPO, https://huggingface.co/allenai/OLMo-2-1124-7B-SFT/blob/1de02c0175118a9de5854aec80a1f970e701e928/README.md
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 allenai/olmo-2-1124-7b-preference-mix 需核对许可来源。正文还涉及其他许可，需区分模型权重、代码与上游组件。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct, https://huggingface.co/datasets/allenai/olmo-2-1124-7b-preference-mix, https://huggingface.co/datasets/allenai/olmo-2-1124-7b-preference-mix/blob/main/README.md, https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md#L23, https://huggingface.co/datasets/allenai/olmo-2-1124-7b-preference-mix/blob/316c96f092e87bc07b30d04116280bb80d70a0fb/README.md
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 allenai/tulu-3-sft-olmo-2-mixture 需核对许可来源。正文还涉及其他许可，需区分模型权重、代码与上游组件。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct, https://huggingface.co/datasets/allenai/tulu-3-sft-olmo-2-mixture, https://huggingface.co/datasets/allenai/tulu-3-sft-olmo-2-mixture/blob/main/README.md, https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/blob/main/README.md#L23, https://huggingface.co/datasets/allenai/tulu-3-sft-olmo-2-mixture/blob/2d335ef93d9ad35e718e201c2aabefa08032a3d3/README.md
