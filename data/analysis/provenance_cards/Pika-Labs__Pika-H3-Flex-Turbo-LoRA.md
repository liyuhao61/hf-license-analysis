# 模型—数据集出处卡片：`Pika-Labs/Pika-H3-Flex-Turbo-LoRA`

- **Hugging Face 链接**：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA
- **作者 / 组织**：Pika-Labs
- **任务类型**：image-to-video
- **下载量 / 点赞量**：202,769 / 213
- **规范化许可证**：`Apache-2.0`（主要来源：`readme_text`）
- **综合兼容等级**：**`Needs Legal Review`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 无限制 |
| 领域限制 | 无 |

许可候选：Apache-2.0。仅从正文提及的许可推断，需核对适用对象。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 3 项上游仍需核实。是否适用于当前权重需分别确认。

- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → Iwannapose/minimax_h3_pdmd_2nfe_comfyui (Hop 1) `finetuned_from` -> `Iwannapose/minimax_h3_pdmd_2nfe_comfyui` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA)
- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → Pika-Labs/Pika-H3-Flex (Hop 1) `finetuned_from` -> `Pika-Labs/Pika-H3-Flex` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → lightx2v/Minimax-h3-Turbo (Hop 1) `finetuned_from` -> `lightx2v/Minimax-h3-Turbo` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → MiniMaxAI/MiniMax-H3 (Hop 1) `finetuned_from` -> `MiniMaxAI/MiniMax-H3` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → WarmBloodAban/Minimax-h3_Singularity (Hop 1) `finetuned_from` -> `WarmBloodAban/Minimax-h3_Singularity` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- Pika-Labs/Pika-H3-Flex-Turbo-LoRA → Iwannapose/minimax_h3_pdmd_2nfe_comfyui → pdmd2026/pdmd_2NFE_lora (Hop 2) `converted_from` -> `pdmd2026/pdmd_2NFE_lora` (https://huggingface.co/Iwannapose/minimax_h3_pdmd_2nfe_comfyui/blob/main/README.md#L16)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型许可的来源或适用范围待复核** (`R03_TAG_README_CONFLICT`)
  - 说明：仅从正文提及的许可推断，需核对适用对象。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 Pika-Labs/Pika-H3-Flex 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/Pika-Labs/Pika-H3-Flex, https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md, https://huggingface.co/Pika-Labs/Pika-H3-Flex/blob/main/README.md
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 lightx2v/Minimax-h3-Turbo 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/lightx2v/Minimax-h3-Turbo, https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md, https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/README.md, https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/LICENSE
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 MiniMaxAI/MiniMax-H3 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/MiniMaxAI/MiniMax-H3, https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md, https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/README.md
