# 中英文章节骨架与步骤句式

以下是**组织逻辑的示例**，不是要求逐字套用的固定标题。以 task.md 和实际材料为准；删除无内容标题，不补造事实。

## 中文骨架

### 方法

先用一段说明研究对象、总体流程和各步骤关系，再按可执行顺序展开：

1. **输入与预处理**：说明数据/样本/结构来源、预处理和质控。
2. **核心处理**：按“输入 → 操作 → 输出 → 判断条件”写每一步；给出算法/仪器/求解器及关键条件。
3. **输出与后处理**：说明评价对象、计算方法、统计或收敛判据。

### 实验设置

- 分开写实验阶段及其条件，避免训练/验证/测试或不同批次串台。
- 参数用表格集中呈现，正文解释关键选择及其作用对象。
- 数据/样本写名称、版本、规模、预处理、划分/纳排和用途。
- 对照写对象、版本、可比条件、指标和统计方式。

### 复现与限制

给出代码/输入版本、环境、命令、数据获取、随机性和重复次数。限制落到未评估条件或具体失效场景。

## English skeleton

### Methods

“First, [input] was obtained from [source] and preprocessed by [operation]. Next, [operation] was applied to [object], yielding [output]. The procedure terminated when [criterion].”

### Experimental setup

“All [runs/measurements] were performed using [environment/instrument]. Unless otherwise stated, [shared condition]. For [stage/run], [parameter] was set to [value + unit].”

“[Dataset/cohort] (version/source) contained [size]. It was divided into [subsets] using [randomization/splitting rule]; the subsets were used exclusively for [purposes].”

“[Baselines/controls] were evaluated under [same/different budget and data conditions]. [Metric] was computed as [definition], and results are reported as [statistic] over [replicates].”

### Reproducibility and limitations

“The implementation is available at [repository + version], and the exact commands are listed in [artifact]. The present evaluation does not cover [specific condition]; consequently, no conclusion is drawn for [scope].”

## 步骤句式（按证据选用）

- 中文：“以……为输入，采用……对……进行……，得到……；当……时停止/进入下一步。”
- 中文：“在……阶段，将……设为……（单位），用于……；该条件不用于……阶段。”
- English: “Using [input] as the starting point, we applied [operation] to [object] to obtain [output]; [criterion] determined termination.”
- English: “For [stage], [parameter] was set to [value + unit] for [object]; this setting was not used for [other stage].”

## 修改前后示例（合成）

- 原稿：“模型用常见参数训练，并与基线进行了公平比较。”
- 修改稿：“主运行使用 Adam 优化器，学习率为 3e-4，训练 20 轮；该有效值由运行命令与日志共同确认。基线 B 在相同数据划分上评测，但其调参预算未在材料中说明，因此本文不据此断言完全同预算比较。”

修改记录应写明位置、原文、新文、理由和证据 ID，而不是只写“优化表达”。
