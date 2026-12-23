# 双人独立复核手册

目标是检验程序对公开文档的读取与项目分级是否符合约定。复核不代替权利人对授权范围的说明。当前两份表均为空，不能报告人工准确率、误标率或一致率。

## 1. 分发与记录

- 固定样本见 [sample.csv](../data/review/sample.csv)。两名组员分别使用 [reviewer_A.csv](../data/review/reviewer_A.csv) 和 [reviewer_B.csv](../data/review/reviewer_B.csv)，独立完成相同的 80 项。独立填表期间只看原始资料和本手册，先不看网页分析结果、程序提示或对方的表格。
- 保留 CSV 的 UTF-8 编码、列名、编号、对象和链接。只编辑 `label` 与 `notes`。可按编号排序。`notes` 建议写“材料位置、原句摘要、版本、判定理由”，保留明确的反例和不同解释。
- `source` 指向主对象卡片，`target_url` 指向待核对的上游。优先依据快照中同一提交版本的卡片、标签、许可文件及 `cardData`。有些早期记录只有 main 链接，如线上内容有变化，以 [本地快照](../data/raw/snapshot.json) 的原始字段为准并在备注记录差异。不要把快照中程序生成的关系表当作原文。
- 训练与评测同时出现时，记录具体划分。仓库汇集多套权重时，说明证据覆盖哪些文件。正文没有出现某一训练关系，不能推断作者从未使用过这份数据。

## 2. 判定标准

| 任务 | 数量 | label 允许值与判定标准 |
|---|---:|---|
| model_license | 14 | 模型权重主许可。只涉及示例代码的许可不能单独作为权重主声明 |
| dataset_license | 14 | 数据集本身的主许可。核对上游来源与数据处理脚本是否另有声明 |
| role | 18 | `trained_on` 有训练、预训练、微调或对齐依据，`evaluated_on` 仅有评测或验证依据，`dataset_reference` 有引用但用途不清，`none` 未找到对该对象的引用 |
| parent | 14 | `yes` 明确的直接基模型、合并源、量化源或转换源。`no` 包括仅有间接关系、同表其他尺寸和无证据 |
| risk | 20 | 阅读自身、基模型及训练数据声明，按下述五级给出最高适用等级 |

对许可任务，先核对对象、文件和版本，再比较标签、卡片、README 与许可文件。将 `other` 配合具体许可名细化。多声明若无法辨别主次，按明确主声明、其次第一项适用声明记录，其他声明及不确定性写入备注。以下为程序接受的大小写敏感词表。

```text
Apache-2.0   MIT   BSD-3-Clause   BSD-2-Clause   Unlicense   CC0-1.0
CC-BY-4.0   CC-BY-3.0   CC-BY-2.5   CC-BY-2.0   ODC-BY-1.0   CDLA-Permissive-2.0
CC-BY-SA-4.0   CC-BY-SA-3.0   ODbL-1.0   MPL-2.0   LGPL-3.0   GPL-3.0   GPL-2.0   AGPL-3.0
CC-BY-NC-4.0   CC-BY-NC-3.0   CC-BY-NC-SA-4.0   CC-BY-NC-SA-3.0   CC-BY-NC-ND-4.0
Academic-Research-Only   Llama-Community   Gemma-Terms-of-Use   OpenRAIL   FLUX-1-Dev-NC
Stability-Community   Qwen-Research   DeepSeek-License   Custom/Other   Unspecified
```

`Custom/Other` 指有明确的其他或未归类协议，`Unspecified` 用于无法识别明确声明。先确认直接父节点和训练用途，再沿父节点追查可见上游。风险等级按以下顺序判定，具体规则见[数据字典](data_dictionary.md)。

1. `Conflict` 有明确直接依赖，双方适用范围清晰，出现项目规则定义的商用范围或共享条件冲突信号。
2. `Needs Legal Review` 多套权重范围混杂、多许可、自定义条款、用途门槛、间接限制或疑似冲突需核实。
3. `Insufficient Information` 缺少授权信息或必要的依赖证据，未发现更高优先级问题。
4. `Likely Compatible` 有可查上游且没有命中上述情形，但证据未达到下一档标准。
5. `Compatible` 当前查到的训练与基模型条件均落在项目规定的宽松范围，并有明确训练关系。

## 3. 评分和分歧裁决

在仓库根目录运行 `python -X utf8 src/evaluate.py`。脚本只创建尚不存在的表，不覆盖人工输入。两份表都填齐后按任务计算一致率与 Cohen’s κ。有分歧时生成 `data/review/adjudication.csv`。由第三位组员查原文，在该文件的 `label` 栏填裁决，保留备注中的原始意见，再运行同一命令。若裁决前改动过两人的标注，请先保留旧裁决表副本并核对分歧编号和原始意见。

结果见 [evaluation.json](../data/analysis/evaluation.json)。`pending` 表示未齐，`adjudication_required` 表示待裁决，`complete` 才有整批人工对照分数。分母为零的指标输出 null。换快照时使用 `--review-dir data/review_next`，新批次的表与评分结果保存在新目录。

- 一致率为原始两人判定相同的项数除以该任务总数。κ = (观察一致率 − 随机一致率) / (1 − 随机一致率)。随机一致率取两人每类边际比例乘积之和。
- 分类准确率为预测和裁决标签完全相同的比例。以训练关系或直接父节点为正类，精确率为 TP/(TP+FP)，召回率为 TP/(TP+FN)，F1 为 2TP/(2TP+FP+FN)。
- `tag_vs_review` 只比较平台与最终人工结果都有明确类别的记录。人工类别不在平台标签集合中计入差异。差异需要回看原文，不能直接当作平台误标。

## 4. 抽样边界

用固定随机种子 24042，按任务和初始预测分层。许可每类 9 项已知与 5 项其他或未知。用途含三个预测类别各 5 对和 3 对未抽出的候选，父节点含 10 对已抽出关系和 4 对额外候选。风险任务从本批实际存在的四个等级各抽 5 个。排除了 [开发期案例](../data/review/reference.csv) 中完全相同的任务和对象对，其他任务可能共享同一仓库。候选对的召回率不能代表全平台漏检率。若要检验完整召回，应另选模型逐篇穷举文档中的全部关系。
