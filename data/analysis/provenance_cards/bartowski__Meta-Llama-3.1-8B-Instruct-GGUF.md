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

## 2. 上游基模型谱系
- (Hop 1) `quantized_from` -> `meta-llama/Llama-3.1-8B-Instruct` (https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF)
- (Hop 1) `quantized_from` -> `meta-llama/Meta-Llama-3.1-8B-Instruct` (https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/blob/main/README.md)
- (Hop 2) `finetuned_from` -> `meta-llama/Llama-3.1-8B` (https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct)
- (Hop 2) `finetuned_from` -> `meta-llama/Meta-Llama-3.1-8B` (https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/blob/main/README.md)

## 3. 关联训练数据集
- 未在元数据中声明训练数据集

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 meta-llama/Llama-3.1-8B-Instruct 采用 Llama-Community，须人工确认衍生模型 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 meta-llama/Meta-Llama-3.1-8B-Instruct 许可未声明或未收录，无法完整验证 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 的继承兼容性。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 meta-llama/Llama-3.1-8B 许可未声明或未收录，无法完整验证 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 的继承兼容性。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Llama-3.1-8B
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 meta-llama/Meta-Llama-3.1-8B 许可未声明或未收录，无法完整验证 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 的继承兼容性。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF, https://huggingface.co/meta-llama/Meta-Llama-3.1-8B
- **[Needs Legal Review] 模型含领域/商业门槛条款需合规审查** (`R13_MODEL_FIELD_POLICY_REVIEW`)
  - 说明：模型 bartowski/Meta-Llama-3.1-8B-Instruct-GGUF 采用 Llama-Community（Meta Llama 社区许可：MAU>7亿需额外授权，衍生模型名须含 Llama，且须附带 Acceptable Use Policy。），商业落地前须核对月活/营收门槛与禁止用途清单。
  - 证据：https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF
