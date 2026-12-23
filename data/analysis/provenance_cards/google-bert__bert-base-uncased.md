# 模型—数据集出处卡片：`google-bert/bert-base-uncased`

- **Hugging Face 链接**：https://huggingface.co/google-bert/bert-base-uncased
- **作者 / 组织**：google-bert
- **任务类型**：fill-mask
- **下载量 / 点赞量**：29,382,896 / 2,846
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
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 Share-Alike、衍生 条件限制、用途 无。其中 2 项上游仍需核实。是否适用于当前权重需分别确认。

- 未在元数据中声明上游基模型

## 3. 数据集引用和用途
- `bookcorpus/bookcorpus` · `Unspecified` [训练](https://huggingface.co/google-bert/bert-base-uncased/blob/main/README.md#L183)
- `legacy-datasets/wikipedia` · `CC-BY-SA-3.0` [训练](https://huggingface.co/google-bert/bert-base-uncased/blob/main/README.md#L184)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 google-bert/bert-base-uncased 引用的训练数据集 bookcorpus/bookcorpus 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/google-bert/bert-base-uncased, https://huggingface.co/datasets/bookcorpus/bookcorpus, https://huggingface.co/google-bert/bert-base-uncased/blob/main/README.md#L183, https://huggingface.co/datasets/bookcorpus/bookcorpus/blob/main/README.md
- **[Needs Legal Review] 训练数据集含 Share-Alike 条款但模型未沿用** (`R10_SA_DATASET_NON_SA_MODEL`)
  - 说明：训练数据集 legacy-datasets/wikipedia 采用 CC-BY-SA-3.0（Share-Alike），模型 google-bert/bert-base-uncased 采用 Apache-2.0；模型权重是否构成数据衍生品存在法律边界争议，需人工复核。
  - 证据：https://huggingface.co/google-bert/bert-base-uncased, https://huggingface.co/datasets/legacy-datasets/wikipedia, https://huggingface.co/google-bert/bert-base-uncased/blob/main/README.md#L184, https://huggingface.co/datasets/legacy-datasets/wikipedia/blob/main/README.md
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 legacy-datasets/wikipedia 需核对许可来源。检测到多项声明，需核对适用对象、并列许可与可选许可。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/google-bert/bert-base-uncased, https://huggingface.co/datasets/legacy-datasets/wikipedia, https://huggingface.co/datasets/legacy-datasets/wikipedia/blob/main/README.md, https://huggingface.co/google-bert/bert-base-uncased/blob/main/README.md#L184
