# 模型—数据集出处卡片：`empero-ai/Qwen3.8-2B-Distill-GGUF`

- **Hugging Face 链接**：https://huggingface.co/empero-ai/Qwen3.8-2B-Distill-GGUF
- **作者 / 组织**：empero-ai
- **任务类型**：text-generation
- **下载量 / 点赞量**：609,775 / 188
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
- (Hop 1) `quantized_from` -> `empero-ai/Qwen3.8-2B-Distill` (https://huggingface.co/empero-ai/Qwen3.8-2B-Distill-GGUF)
- (Hop 1) `quantized_from` -> `empero-ai/Qwen3.8-2B` (https://huggingface.co/empero-ai/Qwen3.8-2B-Distill-GGUF/blob/main/README.md)
- (Hop 2) `finetuned_from` -> `Qwen/Qwen3.5-2B` (https://huggingface.co/empero-ai/Qwen3.8-2B-Distill)

## 3. 关联训练数据集
- 未在元数据中声明训练数据集

## 4. 兼容性分析与证据链
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 empero-ai/Qwen3.8-2B 许可未声明或未收录，无法完整验证 empero-ai/Qwen3.8-2B-Distill-GGUF 的继承兼容性。
  - 证据：https://huggingface.co/empero-ai/Qwen3.8-2B-Distill-GGUF, https://huggingface.co/empero-ai/Qwen3.8-2B
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Qwen/Qwen3.5-2B 许可未声明或未收录，无法完整验证 empero-ai/Qwen3.8-2B-Distill-GGUF 的继承兼容性。
  - 证据：https://huggingface.co/empero-ai/Qwen3.8-2B-Distill-GGUF, https://huggingface.co/Qwen/Qwen3.5-2B
