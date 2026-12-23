# 模型—数据集出处卡片：`autogluon/chronos-2`

- **Hugging Face 链接**：https://huggingface.co/autogluon/chronos-2
- **作者 / 组织**：autogluon
- **任务类型**：time-series-forecasting
- **下载量 / 点赞量**：117,686,623 / 51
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

许可候选：Apache-2.0。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 2 项上游仍需核实。是否适用于当前权重需分别确认。

- 未在元数据中声明上游基模型

## 3. 数据集引用和用途
- `autogluon/chronos_datasets` · `CC-BY-4.0` [训练](https://huggingface.co/autogluon/chronos-2/blob/main/README.md#L164)
- `Salesforce/GiftEvalPretrain` · `Apache-2.0` [训练](https://huggingface.co/autogluon/chronos-2/blob/main/README.md#L165)

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 autogluon/chronos_datasets 需核对许可来源。仅从正文提及的许可推断，需核对适用对象。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/autogluon/chronos-2, https://huggingface.co/datasets/autogluon/chronos_datasets, https://huggingface.co/datasets/autogluon/chronos_datasets/blob/main/README.md, https://huggingface.co/autogluon/chronos-2/blob/main/README.md#L164
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 Salesforce/GiftEvalPretrain 需核对许可来源。平台标签为宽松许可 Apache-2.0，但卡片正文出现受限许可表述 Academic-Research-Only，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/autogluon/chronos-2, https://huggingface.co/datasets/Salesforce/GiftEvalPretrain, https://huggingface.co/datasets/Salesforce/GiftEvalPretrain/blob/main/README.md, https://huggingface.co/autogluon/chronos-2/blob/main/README.md#L165
