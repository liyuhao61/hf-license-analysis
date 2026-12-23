# 模型—数据集出处卡片：`KaleComputer/kale-tts-1-nano`

- **Hugging Face 链接**：https://huggingface.co/KaleComputer/kale-tts-1-nano
- **作者 / 组织**：KaleComputer
- **任务类型**：text-to-speech
- **下载量 / 点赞量**：675 / 19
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

许可候选：Apache-2.0, CC-BY-4.0。正文还涉及其他许可，需区分模型权重、代码与上游组件。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 4 项上游仍需核实。是否适用于当前权重需分别确认。

- KaleComputer/kale-tts-1-nano → KaleComputer/kale-tts-1-base (Hop 1) `finetuned_from` -> `KaleComputer/kale-tts-1-base` (https://huggingface.co/KaleComputer/kale-tts-1-nano)
- KaleComputer/kale-tts-1-nano → KaleComputer/kale-tts-1-base → hexgrad/Kokoro-82M (Hop 2) `finetuned_from` -> `hexgrad/Kokoro-82M` (https://huggingface.co/KaleComputer/kale-tts-1-base)
- KaleComputer/kale-tts-1-nano → KaleComputer/kale-tts-1-base → hexgrad/Kokoro-82M → yl4579/StyleTTS2-LJSpeech (Hop 3) `finetuned_from` -> `yl4579/StyleTTS2-LJSpeech` (https://huggingface.co/hexgrad/Kokoro-82M)

## 3. 数据集引用和用途
- `KaleComputer/kale-tts-1-data` · `CC-BY-4.0` [训练](https://huggingface.co/KaleComputer/kale-tts-1-nano/blob/main/README.md#L34)

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型许可的来源或适用范围待复核** (`R03_TAG_README_CONFLICT`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/KaleComputer/kale-tts-1-nano/blob/main/README.md
- **[Needs Legal Review] 上游许可的来源或适用范围待复核** (`R16_BASE_DECLARATIONS`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/KaleComputer/kale-tts-1-base, https://huggingface.co/KaleComputer/kale-tts-1-base/blob/main/README.md
- **[Needs Legal Review] 上游许可的来源或适用范围待复核** (`R16_BASE_DECLARATIONS`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/hexgrad/Kokoro-82M, https://huggingface.co/KaleComputer/kale-tts-1-base, https://huggingface.co/hexgrad/Kokoro-82M/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 yl4579/StyleTTS2-LJSpeech 许可未声明或未收录，无法完整验证 KaleComputer/kale-tts-1-nano 的继承兼容性。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/yl4579/StyleTTS2-LJSpeech, https://huggingface.co/hexgrad/Kokoro-82M, https://huggingface.co/yl4579/StyleTTS2-LJSpeech/blob/359e81ba0dc3756215905fa8e1f4ddbab6438a22/README.md
- **[Needs Legal Review] 训练数据集许可的来源或适用范围待复核** (`R14_DATASET_TAG_README_CONFLICT`)
  - 说明：训练数据集 KaleComputer/kale-tts-1-data 需核对许可来源。正文还涉及其他许可，需区分模型权重、代码与上游组件。，需人工复核是否允许商用训练。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/datasets/KaleComputer/kale-tts-1-data, https://huggingface.co/datasets/KaleComputer/kale-tts-1-data/blob/main/README.md, https://huggingface.co/KaleComputer/kale-tts-1-nano/blob/main/README.md#L34
