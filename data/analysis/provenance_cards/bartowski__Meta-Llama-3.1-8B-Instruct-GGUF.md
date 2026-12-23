# 模型—数据集出处卡片：`bartowski/Meta-Llama-3.1-8B-Instruct-GGUF`

- **Hugging Face 链接**：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF
- **作者 / 组织**：bartowski
- **任务类型**：text-generation
- **下载量 / 点赞量**：461,943 / 443
- **规范化许可证**：`Llama-Community`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Needs Legal Review`**

## 1. 许可证五维结构化画像
| 维度 | 结构化取值 |
|---|---|
| 使用范围 | 受限商用 |
| 署名要求 | 需署名 |
| 相同方式共享 | 无 |
| 衍生限制 | 条件限制 |
| 领域限制 | 有领域/用途限制 |

许可候选：Llama-Community。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 受限商用、署名 需署名、相同方式共享 无、衍生 条件限制、用途 有领域/用途限制。其中 0 项上游仍需核实。是否适用于当前权重需分别确认。

- bartowski/Meta-Llama-3.1-8B-Instruct-GGUF → meta-llama/Llama-3.1-8B-Instruct (Hop 1) `quantized_from` -> `meta-llama/Llama-3.1-8B-Instruct` (https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/blob/main/README.md)
- bartowski/Meta-Llama-3.1-8B-Instruct-GGUF → meta-llama/Llama-3.1-8B-Instruct → meta-llama/Llama-3.1-8B (Hop 2) `finetuned_from` -> `meta-llama/Llama-3.1-8B` (https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/blob/main/README.md)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 meta-llama/Llama-3.1-8B-Instruct 采用 Llama-Community，须人工确认衍生模型 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct, https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/blob/main/README.md, https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/blob/main/README.md
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 meta-llama/Llama-3.1-8B 采用 Llama-Community，须人工确认衍生模型 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Llama-3.1-8B, https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/blob/main/README.md, https://huggingface.co/meta-llama/Llama-3.1-8B/blob/d04e592bb4f6aa9cfee91e2e20afa771667e1d4b/README.md, https://huggingface.co/meta-llama/Llama-3.1-8B/blob/d04e592bb4f6aa9cfee91e2e20afa771667e1d4b/LICENSE
- **[Needs Legal Review] 模型含领域/商业门槛条款需合规审查** (`R13_MODEL_FIELD_POLICY_REVIEW`)
  - 说明：模型 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 采用 Llama-Community（按 Llama 版本核对用户规模、命名、用途政策和再分发条件。），商业落地前须核对月活/营收门槛与禁止用途清单。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/blob/main/README.md
