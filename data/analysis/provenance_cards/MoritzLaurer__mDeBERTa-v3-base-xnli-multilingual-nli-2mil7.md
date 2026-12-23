# 模型—数据集出处卡片：`MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`

- **Hugging Face 链接**：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7
- **作者 / 组织**：MoritzLaurer
- **任务类型**：zero-shot-classification
- **下载量 / 点赞量**：709,902 / 410
- **规范化许可证**：`MIT`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Needs Legal Review`**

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
上游已知条件中各维度最严格的一项为 商用 非商用、署名 需署名、相同方式共享 无、衍生 条件限制、用途 有领域/用途限制。其中 4 项上游仍需核实。是否适用于当前权重需分别确认。

- 未在元数据中声明上游基模型

## 3. 数据集引用和用途
- `fever/fever` · `CC-BY-SA-3.0` [用途待核实](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7)
- `MoritzLaurer/multilingual-NLI-26lang-2mil7` · `Unspecified` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L135)
- `facebook/xnli` · `Unspecified` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L135)
- `nyu-mll/multi_nli` · `CC-BY-3.0` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174)
- `facebook/anli` · `CC-BY-NC-4.0` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174)
- `lingnli` · `Unspecified` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174)
- `alisawuffles/WANLI` · `CC-BY-4.0` [训练](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 数据集用途待核实** (`R17_DATASET_ROLE`)
  - 说明：发现 1 项数据集引用，缺少明确训练或评测证据。详见关联列表。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 引用的训练数据集 MoritzLaurer/multilingual-NLI-26lang-2mil7 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/datasets/MoritzLaurer/multilingual-NLI-26lang-2mil7, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L135, https://huggingface.co/datasets/MoritzLaurer/multilingual-NLI-26lang-2mil7/blob/510a233972a0d7ff0f767d82f46e046832c10538/README.md, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 引用的训练数据集 facebook/xnli 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/datasets/facebook/xnli, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L135, https://huggingface.co/datasets/facebook/xnli/blob/b8dd5d7af51114dbda02c0e3f6133f332186418e/README.md, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 nyu-mll/multi_nli 需核对许可来源。检测到多项声明，需核对适用对象、并列许可与可选许可。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/datasets/nyu-mll/multi_nli, https://huggingface.co/datasets/nyu-mll/multi_nli/blob/main/README.md, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
- **[Needs Legal Review] 商用模型使用非商用/学术限用训练数据集** (`R09_COMMERCIAL_MODEL_NC_DATASET`)
  - 说明：模型 MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 (MIT) 支持商用，但其训练数据集 facebook/anli 采用 CC-BY-NC-4.0（非商用），存在高风险许可冲突。 依赖关系或许可范围需核实，降级为复核项。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/datasets/facebook/anli, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174, https://huggingface.co/datasets/facebook/anli/blob/8e4813d81f46d313dac7892e1c28076917cfcdf9/README.md, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 引用的训练数据集 lingnli 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7, https://huggingface.co/datasets/lingnli, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/README.md#L174, https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/blob/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/LICENSE
