# 模型—数据集出处卡片：`jhu-clsp/mmBERT-small`

- **Hugging Face 链接**：https://huggingface.co/jhu-clsp/mmBERT-small
- **作者 / 组织**：jhu-clsp
- **任务类型**：fill-mask
- **下载量 / 点赞量**：50,832 / 118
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
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 2 项上游仍需核实。是否适用于当前权重需分别确认。

- 未在元数据中声明上游基模型

## 3. 数据集引用和用途
- `jhu-clsp/mmBERT-decay-data` · `MIT` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L1909)
- `jhu-clsp/mmBERT-midtraining-data` · `MIT` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L1908)
- `orionweller/mmBERT-pretrain-p1-fineweb2-langs` · `MIT` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L1905)
- `orionweller/mmBERT-pretrain-p2-fineweb2-remaining` · `MIT` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L1906)
- `orionweller/mmBERT-pretrain-p3-others` · `MIT` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L1907)
- `jhu-clsp/mmbert-pretrain-p2-fineweb2-langs` · `Unspecified` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L2265)
- `jhu-clsp/mmbert-pretrain-p3-fineweb2-langs` · `Unspecified` [训练](https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L2266)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 jhu-clsp/mmBERT-small 引用的训练数据集 jhu-clsp/mmbert-pretrain-p2-fineweb2-langs 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/jhu-clsp/mmBERT-small, https://huggingface.co/datasets/jhu-clsp/mmbert-pretrain-p2-fineweb2-langs, https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L2265
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 jhu-clsp/mmBERT-small 引用的训练数据集 jhu-clsp/mmbert-pretrain-p3-fineweb2-langs 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/jhu-clsp/mmBERT-small, https://huggingface.co/datasets/jhu-clsp/mmbert-pretrain-p3-fineweb2-langs, https://huggingface.co/jhu-clsp/mmBERT-small/blob/abc32620dd4f6ab06f5fbe905dc25f310618e09f/README.md#L2266
