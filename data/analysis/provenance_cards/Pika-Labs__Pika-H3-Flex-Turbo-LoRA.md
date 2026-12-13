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

## 2. 上游基模型谱系
- (Hop 1) `finetuned_from` -> `Iwannapose/minimax_h3_pdmd_2nfe_comfyui` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA)
- (Hop 1) `finetuned_from` -> `Pika-Labs/Pika-H3-Flex` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- (Hop 1) `finetuned_from` -> `lightx2v/Minimax-h3-Turbo` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- (Hop 1) `finetuned_from` -> `MiniMaxAI/MiniMax-H3` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- (Hop 1) `finetuned_from` -> `WarmBloodAban/Minimax-h3_Singularity` (https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA/blob/main/README.md)
- (Hop 2) `finetuned_from` -> `MiniMaxAI/MiniMax-H3` (https://huggingface.co/Iwannapose/minimax_h3_pdmd_2nfe_comfyui)
- (Hop 2) `finetuned_from` -> `MiniMaxAI/MiniMax-H3` (https://huggingface.co/Pika-Labs/Pika-H3-Flex)
- (Hop 2) `finetuned_from` -> `MiniMaxAI/MiniMax-H3` (https://huggingface.co/WarmBloodAban/Minimax-h3_Singularity)

## 3. 关联训练数据集
- 未在元数据中声明训练数据集

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 Pika-Labs/Pika-H3-Flex 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/Pika-Labs/Pika-H3-Flex
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 lightx2v/Minimax-h3-Turbo 许可未声明或未收录，无法完整验证 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 的继承兼容性。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/lightx2v/Minimax-h3-Turbo
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 MiniMaxAI/MiniMax-H3 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/MiniMaxAI/MiniMax-H3
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 MiniMaxAI/MiniMax-H3 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/MiniMaxAI/MiniMax-H3
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 MiniMaxAI/MiniMax-H3 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/MiniMaxAI/MiniMax-H3
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 MiniMaxAI/MiniMax-H3 采用 Custom/Other，须人工确认衍生模型 Pika-Labs/Pika-H3-Flex-Turbo-LoRA 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/Pika-Labs/Pika-H3-Flex-Turbo-LoRA, https://huggingface.co/MiniMaxAI/MiniMax-H3
