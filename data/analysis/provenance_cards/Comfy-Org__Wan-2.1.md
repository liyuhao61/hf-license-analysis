# 模型—数据集出处卡片：`Comfy-Org/Wan-2.1`

- **Hugging Face 链接**：https://huggingface.co/Comfy-Org/Wan-2.1
- **作者 / 组织**：Comfy-Org
- **任务类型**：未声明
- **下载量 / 点赞量**：7,502,196 / 1,063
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
上游已知条件中各维度最严格的一项为 商用 商用、署名 需署名、相同方式共享 无、衍生 无限制、用途 无。其中 12 项上游仍需核实。是否适用于当前权重需分别确认。

- Comfy-Org/Wan-2.1 → MAGREF-Video/MAGREF (Hop 1) `finetuned_from` -> `MAGREF-Video/MAGREF` (https://huggingface.co/Comfy-Org/Wan-2.1)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-FLF2V-14B-720P (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-FLF2V-14B-720P` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control-Camera (Hop 1) `derived_from` -> `alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control-Camera` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → alibaba-pai/Wan2.1-Fun-V1.1-14B-Control-Camera (Hop 1) `derived_from` -> `alibaba-pai/Wan2.1-Fun-V1.1-14B-Control-Camera` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control (Hop 1) `derived_from` -> `alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → alibaba-pai/Wan2.1-Fun-V1.1-1.3B-InP (Hop 1) `derived_from` -> `alibaba-pai/Wan2.1-Fun-V1.1-1.3B-InP` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-I2V-14B-480P (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-I2V-14B-480P` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-I2V-14B-720P (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-I2V-14B-720P` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-T2V-1.3B (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-T2V-1.3B` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-T2V-14B (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-T2V-14B` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-VACE-1.3B (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-VACE-1.3B` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → Wan-AI/Wan2.1-VACE-14B (Hop 1) `derived_from` -> `Wan-AI/Wan2.1-VACE-14B` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → htdong/Wan-Alpha (Hop 1) `derived_from` -> `htdong/Wan-Alpha` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)
- Comfy-Org/Wan-2.1 → MeiGen-AI/InfiniteTalk (Hop 1) `derived_from` -> `MeiGen-AI/InfiniteTalk` (https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md)

## 3. 数据集引用和用途
- 当前快照缺少明确的训练用途证据

## 4. 兼容性分析与证据链
- **[Needs Legal Review] 多基模型仓库需按文件复核** (`R15_AGGREGATE`)
  - 说明：该仓库有 14 个直接基模型，需核对具体权重文件对应的许可。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Comfy-Org/Wan-2.1/blob/ddc3310a3aea914622253a6ef0f14b114ef62f3d/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 MAGREF-Video/MAGREF 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/MAGREF-Video/MAGREF
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.1-FLF2V-14B-720P 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Wan-AI/Wan2.1-FLF2V-14B-720P, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control-Camera 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control-Camera, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.1-Fun-V1.1-14B-Control-Camera 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/alibaba-pai/Wan2.1-Fun-V1.1-14B-Control-Camera, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/alibaba-pai/Wan2.1-Fun-V1.1-1.3B-Control, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 alibaba-pai/Wan2.1-Fun-V1.1-1.3B-InP 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/alibaba-pai/Wan2.1-Fun-V1.1-1.3B-InP, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.1-I2V-14B-480P 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-480P, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.1-I2V-14B-720P 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-720P, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.1-T2V-1.3B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 Wan-AI/Wan2.1-T2V-14B 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/Wan-AI/Wan2.1-T2V-14B, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 htdong/Wan-Alpha 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/htdong/Wan-Alpha, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
- **[Insufficient Information] 上游基模型许可信息缺失** (`R08_BASE_UNSPECIFIED`)
  - 说明：上游基模型 MeiGen-AI/InfiniteTalk 许可未声明或未收录，无法完整验证 Comfy-Org/Wan-2.1 的继承兼容性。
  - 证据：https://huggingface.co/Comfy-Org/Wan-2.1, https://huggingface.co/MeiGen-AI/InfiniteTalk, https://huggingface.co/Comfy-Org/Wan-2.1/blob/main/README.md
