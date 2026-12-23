# 模型—数据集出处卡片：`mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF`

- **Hugging Face 链接**：https://huggingface.co/mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF
- **作者 / 组织**：mradermacher
- **任务类型**：未声明
- **下载量 / 点赞量**：1,288,196 / 27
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

- mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF → khazarai/Qwen3.5-9B-Kimi-k3-Distilled (Hop 1) `quantized_from` -> `khazarai/Qwen3.5-9B-Kimi-k3-Distilled` (https://huggingface.co/mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF)
- mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF → khazarai/Qwen3.5-9B-Kimi-k3-Distilled → unsloth/Qwen3.5-9B (Hop 2) `finetuned_from` -> `unsloth/Qwen3.5-9B` (https://huggingface.co/khazarai/Qwen3.5-9B-Kimi-k3-Distilled)
- mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF → khazarai/Qwen3.5-9B-Kimi-k3-Distilled → unsloth/Qwen3.5-9B → Qwen/Qwen3.5-9B (Hop 3) `finetuned_from` -> `Qwen/Qwen3.5-9B` (https://huggingface.co/unsloth/Qwen3.5-9B)
- mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF → khazarai/Qwen3.5-9B-Kimi-k3-Distilled → unsloth/Qwen3.5-9B → Qwen/Qwen3.5-9B → Qwen/Qwen3.5-9B-Base (Hop 4) `finetuned_from` -> `Qwen/Qwen3.5-9B-Base` (https://huggingface.co/Qwen/Qwen3.5-9B)

## 3. 数据集引用和用途
- `greghavens/kimi-k3-coding-and-debugging-traces` · `CC-BY-4.0` [用途待核实](https://huggingface.co/mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF)

## 4. 兼容性分析与证据链
- **[Insufficient Information] 数据集用途待核实** (`R17_DATASET_ROLE`)
  - 说明：发现 1 项数据集引用，缺少明确训练或评测证据。详见关联列表。
  - 证据：https://huggingface.co/mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF, https://huggingface.co/mradermacher/Qwen3.5-9B-Kimi-k3-Distilled-GGUF/blob/main/README.md
