# 模型—数据集出处卡片：`black-forest-labs/flux-3-image-klein-comfy`

- **Hugging Face 链接**：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- **作者 / 组织**：black-forest-labs
- **任务类型**：image-to-image
- **下载量 / 点赞量**：895,014 / 4,842
- **规范化许可证**：`Custom/Other`（主要来源：`hf_tag_other`）
- **综合兼容等级**：**`Needs Legal Review`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 未声明 |
| 署名要求 | 未声明 |
| 相同方式共享 | 未声明 |
| 衍生限制 | 未声明 |
| 领域限制 | 未声明 |

许可候选：未识别。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 2 项上游仍需核实。是否适用于当前权重需分别确认。

- black-forest-labs/flux-3-image-klein-comfy → black-forest-labs/flux-3-image-klein (Hop 1) `finetuned_from` -> `black-forest-labs/flux-3-image-klein` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy)
- black-forest-labs/flux-3-image-klein-comfy → black-forest-labs/flux-3-image-klein-base (Hop 1) `derived_from` -> `black-forest-labs/flux-3-image-klein-base` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md)
- black-forest-labs/flux-3-image-klein-comfy → black-forest-labs/flux-3-image-klein-pup (Hop 1) `derived_from` -> `black-forest-labs/flux-3-image-klein-pup` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md)
- black-forest-labs/flux-3-image-klein-comfy → black-forest-labs/flux-3-image-klein-pup → Qwen/Qwen3.5-9B (Hop 2) `finetuned_from` -> `Qwen/Qwen3.5-9B` (https://huggingface.co/black-forest-labs/flux-3-image-klein-pup)
- black-forest-labs/flux-3-image-klein-comfy → black-forest-labs/flux-3-image-klein-pup → Qwen/Qwen3.5-9B → Qwen/Qwen3.5-9B-Base (Hop 3) `finetuned_from` -> `Qwen/Qwen3.5-9B-Base` (https://huggingface.co/Qwen/Qwen3.5-9B)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型使用自定义或 other 许可** (`R02_MODEL_CUSTOM_OTHER`)
  - 说明：模型 black-forest-labs/flux-3-image-klein-comfy 标注为 other/自定义协议，超出标准 SPDX 规则边界，需人工审阅原始许可全文。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 black-forest-labs/flux-3-image-klein 采用 Custom/Other，须人工确认衍生模型 black-forest-labs/flux-3-image-klein-comfy 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/black-forest-labs/flux-3-image-klein, https://huggingface.co/black-forest-labs/flux-3-image-klein/blob/main/README.md
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 black-forest-labs/flux-3-image-klein-base 采用 Custom/Other，须人工确认衍生模型 black-forest-labs/flux-3-image-klein-comfy 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/black-forest-labs/flux-3-image-klein-base, https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md, https://huggingface.co/black-forest-labs/flux-3-image-klein-base/blob/main/README.md
