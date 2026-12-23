# 模型—数据集出处卡片：`Comfy-Org/Wan-2.2`

- **Hugging Face 链接**：https://huggingface.co/Comfy-Org/Wan-2.2
- **作者 / 组织**：Comfy-Org
- **任务类型**：image-to-video
- **下载量 / 点赞量**：13,867,669 / 1,091
- **规范化许可证**：`Apache-2.0`（主要来源：`hf_tag`）
- **综合兼容等级**：**`Needs Legal Review`**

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
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 11 项上游仍需核实。是否适用于当前权重需分别确认。

- Comfy-Org/Wan-2.2 → Wan-AI/Wan2.2-Animate-14B (Hop 1) `finetuned_from` -> `Wan-AI/Wan2.2-Animate-14B` (https://huggingface.co/Comfy-Org/Wan-2.2)
- Comfy-Org/Wan-2.2 → nvidia/ChronoEdit-14B-Diffusers (Hop 1) `derived_from` -> `nvidia/ChronoEdit-14B-Diffusers` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-Fun-A14B-Control-Camera (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-Fun-A14B-Control-Camera` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-Fun-A14B-Control (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-Fun-A14B-Control` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-Fun-5B-Control (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-Fun-5B-Control` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-Fun-5B-InP (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-Fun-5B-InP` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-Fun-A14B-InP (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-Fun-A14B-InP` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → alibaba-pai/Wan2.2-VACE-Fun-A14B (Hop 1) `derived_from` -> `alibaba-pai/Wan2.2-VACE-Fun-A14B` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → Wan-AI/Wan2.2-I2V-A14B (Hop 1) `derived_from` -> `Wan-AI/Wan2.2-I2V-A14B` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → Wan-AI/Wan2.2-S2V-14B (Hop 1) `derived_from` -> `Wan-AI/Wan2.2-S2V-14B` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → Wan-AI/Wan2.2-T2V-A14B (Hop 1) `derived_from` -> `Wan-AI/Wan2.2-T2V-A14B` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → Wan-AI/Wan2.2-TI2V-5B (Hop 1) `derived_from` -> `Wan-AI/Wan2.2-TI2V-5B` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)
- Comfy-Org/Wan-2.2 → lightx2v/Wan2.2-Distill-Loras (Hop 1) `derived_from` -> `lightx2v/Wan2.2-Distill-Loras` (https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 多基模型仓库需按文件复核** (`R15_AGGREGATE`)
  - 说明：该仓库有 13 个直接基模型，需核对具体权重文件对应的许可。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.2-Animate-14B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/Wan-AI/Wan2.2-Animate-14B
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 nvidia/ChronoEdit-14B-Diffusers 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/nvidia/ChronoEdit-14B-Diffusers, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-Fun-A14B-Control-Camera 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-Control-Camera, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-Fun-A14B-Control 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-Control, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-Fun-5B-Control 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-Fun-5B-Control, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-Fun-5B-InP 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-Fun-5B-InP, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-Fun-A14B-InP 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-InP, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.2-VACE-Fun-A14B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/alibaba-pai/Wan2.2-VACE-Fun-A14B, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.2-S2V-14B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/Wan-AI/Wan2.2-S2V-14B, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.2-T2V-A14B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.2-TI2V-5B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.2 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.2, https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B, https://huggingface.co/Comfy-Org/Wan-2.2/blob/main/README.md
