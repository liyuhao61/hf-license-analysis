# 模型—数据集出处卡片：`Aratako/MioTTS-1.7B`

- **Hugging Face 链接**：https://huggingface.co/Aratako/MioTTS-1.7B
- **作者 / 组织**：Aratako
- **任务类型**：text-to-speech
- **下载量 / 点赞量**：588 / 15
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
- (Hop 1) `finetuned_from` -> `Qwen/Qwen3-1.7B-Base` (https://huggingface.co/Aratako/MioTTS-1.7B)

## 3. 关联训练数据集
- `nvidia/hifitts-2` — 许可证：`CC-BY-4.0`
- `amphion/Emilia-Dataset` — 许可证：`Unspecified`

## 4. 兼容性分析与证据链
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Qwen/Qwen3-1.7B-Base 许可未声明或未收录，无法完整验证 Aratako/MioTTS-1.7B 的继承兼容性。
  - 证据：https://huggingface.co/Aratako/MioTTS-1.7B, https://huggingface.co/Qwen/Qwen3-1.7B-Base
- **[Insufficient Information] 训练数据集许可缺失或外部未收录** (`R12_DATASET_UNSPECIFIED`)
  - 说明：模型 Aratako/MioTTS-1.7B 引用的训练数据集 amphion/Emilia-Dataset 缺少明确许可信息，无法完成完整合规核验。
  - 证据：https://huggingface.co/Aratako/MioTTS-1.7B, https://huggingface.co/datasets/amphion/Emilia-Dataset
