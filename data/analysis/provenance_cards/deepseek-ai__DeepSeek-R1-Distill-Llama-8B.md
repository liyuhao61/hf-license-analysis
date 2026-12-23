# 模型—数据集出处卡片：`deepseek-ai/DeepSeek-R1-Distill-Llama-8B`

- **Hugging Face 链接**：https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B
- **作者 / 组织**：deepseek-ai
- **任务类型**：text-generation
- **下载量 / 点赞量**：60,585 / 892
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

许可候选：MIT, Apache-2.0。正文还涉及其他许可，需区分模型权重、代码与上游组件。

## 2. 上游基模型谱系
上游已知条件中各维度最严格的一项为 商用 受限商用、署名 需署名、相同方式共享 无、衍生 条件限制、用途 有领域/用途限制。其中 0 项上游仍需核实。是否适用于当前权重需分别确认。

- deepseek-ai/DeepSeek-R1-Distill-Llama-8B → meta-llama/Llama-3.1-8B (Hop 1) `derived_from` -> `meta-llama/Llama-3.1-8B` (https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B/blob/main/README.md#L108)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型许可的来源或适用范围待复核** (`R03_TAG_README_CONFLICT`)
  - 说明：正文还涉及其他许可，需区分模型权重、代码与上游组件。
  - 证据：https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B, https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B/blob/main/README.md
- **[Needs Legal Review] 基模型含领域/商业限制但衍生模型标为无限制宽松许可** (`R05_BASE_RESTRICTED_TO_PERMISSIVE`)
  - 说明：上游基模型 meta-llama/Llama-3.1-8B (Llama-Community) 附带用途/商业限制条款，衍生模型 deepseek-ai/DeepSeek-R1-Distill-Llama-8B 标为宽松许可 MIT，可能遗漏下游条款传递义务。 依赖关系或许可范围需核实，降级为复核项。
  - 证据：https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B, https://huggingface.co/meta-llama/Llama-3.1-8B, https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-8B/blob/main/README.md#L108, https://huggingface.co/meta-llama/Llama-3.1-8B/blob/d04e592bb4f6aa9cfee91e2e20afa771667e1d4b/README.md, https://huggingface.co/meta-llama/Llama-3.1-8B/blob/d04e592bb4f6aa9cfee91e2e20afa771667e1d4b/LICENSE
