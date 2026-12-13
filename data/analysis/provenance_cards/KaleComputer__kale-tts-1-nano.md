# 模型—数据集出处卡片：`KaleComputer/kale-tts-1-nano`

- **Hugging Face 链接**：https://huggingface.co/KaleComputer/kale-tts-1-nano
- **作者 / 组织**：KaleComputer
- **任务类型**：text-to-speech
- **下载量 / 点赞量**：675 / 19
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

## 2. 上游基模型谱系
- (Hop 1) `finetuned_from` -> `KaleComputer/kale-tts-1-base` (https://huggingface.co/KaleComputer/kale-tts-1-nano)
- (Hop 2) `finetuned_from` -> `hexgrad/Kokoro-82M` (https://huggingface.co/KaleComputer/kale-tts-1-base)
- (Hop 3) `finetuned_from` -> `yl4579/StyleTTS2-LJSpeech` (https://huggingface.co/hexgrad/Kokoro-82M)

## 3. 关联训练数据集
- `KaleComputer/kale-tts-1-data` — 许可证：`CC-BY-4.0`

## 4. 兼容性分析与证据链
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 yl4579/StyleTTS2-LJSpeech 许可未声明或未收录，无法完整验证 KaleComputer/kale-tts-1-nano 的继承兼容性。
  - 证据：https://huggingface.co/KaleComputer/kale-tts-1-nano, https://huggingface.co/yl4579/StyleTTS2-LJSpeech
