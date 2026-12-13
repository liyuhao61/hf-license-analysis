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

## 2. 上游基模型谱系
- (Hop 1) `finetuned_from` -> `black-forest-labs/flux-3-image-klein` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy)
- (Hop 1) `derived_from` -> `black-forest-labs/flux-3-image-klein-base` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md)
- (Hop 1) `derived_from` -> `black-forest-labs/flux-3-image-klein-pup` (https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/blob/main/README.md)
- (Hop 2) `finetuned_from` -> `Qwen/Qwen3.5-9B` (https://huggingface.co/black-forest-labs/flux-3-image-klein-pup)

## 3. 关联训练数据集
- 未在元数据中声明训练数据集

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 模型使用自定义或 other 许可** (`R02_MODEL_CUSTOM_OTHER`)
  - 说明：模型 black-forest-labs/flux-3-image-klein-comfy 标注为 other/自定义协议，超出标准 SPDX 规则边界，需人工审阅原始许可全文。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 black-forest-labs/flux-3-image-klein 采用 Custom/Other，须人工确认衍生模型 black-forest-labs/flux-3-image-klein-comfy 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/black-forest-labs/flux-3-image-klein
- **[Needs Legal Review] 基模型含自定义/领域用途政策需核验条款传递** (`R07_BASE_CUSTOM_POLICY_PASS`)
  - 说明：上游基模型 black-forest-labs/flux-3-image-klein-base 采用 Custom/Other，须人工确认衍生模型 black-forest-labs/flux-3-image-klein-comfy 是否完整传递了 Acceptable Use / 命名与再分发条款。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/black-forest-labs/flux-3-image-klein-base
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Qwen/Qwen3.5-9B 许可未声明或未收录，无法完整验证 black-forest-labs/flux-3-image-klein-comfy 的继承兼容性。
  - 证据：https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy, https://huggingface.co/Qwen/Qwen3.5-9B
