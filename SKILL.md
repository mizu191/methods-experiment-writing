---
name: methods-experiment-writing
description: 撰写、改写或校对学术论文的"方法与实验"章节。当任务要求从代码、配置文件、日志、数据说明、论文底稿等原始材料中抽取实验要素，生成可复现、可追溯、覆盖方法步骤/实验设置/参数/数据集/对照实验/复现与限制六类要素的成稿，并显式标注缺口、冲突与人工确认项时使用。Use when writing, revising or proofreading a Methods & Experiments section from source code, configs, logs, data descriptions and manuscript drafts, requiring evidence traceability and explicit gap flagging.
---

# 方法与实验章节写作（Methods & Experiments Writing）

把散落的实验材料（代码、配置、日志、数据说明、底稿）整理成**可复现、可追溯**的方法与实验章节，而不是只留下能读通的主干。本 Skill 的核心不是填空式模板，而是**"抽取要素 → 对齐正文 → 发现缺口并追问 → 成稿交付"**的验证驱动写作流程。

## 何时使用

- 任务要求"写/改写/校对/结构化"论文的 Method、Methods、Experiment、Experimental Setup、Implementation Details 或实验章节。
- 输入包含零散的科研材料：Python/Shell 脚本、yaml/json/toml 配置、训练/评测日志、requirements/Dockerfile、数据集说明、README、论文 PDF、图表。
- 要求保持事实与来源一致、标注缺口、给出可复现信息。

## 四句质量基线（必须同时满足）

1. **写得全**：六类要素（①方法步骤 ②实验设置 ③参数与来源 ④数据集与划分 ⑤对照实验 ⑥复现与限制）都要覆盖，不能只写主干。
2. **写得准**：正文出现的每个参数值、版本、划分、训练/评测条件都必须能追溯到材料；禁止为段落顺畅而补造数值。
3. **做得着**：读者能按步骤与参数复做实验；版本、环境、随机种子、命令、数据获取方式尽量给全。
4. **说得住**：材料缺口、冲突、不确定处显式标出并交作者确认；限制条件指向具体失效场景，不写套话。

## 第 0 步：读取输入并定标

先读事实底稿与任务约束，再动手写。按以下顺序读取：

1. `/input/task.md`（或任务说明）→ 明确：要生成/改写/校对什么、目标体裁、受众、语言、格式、字数、完成标准。
2. `/input/case.json`（或案例输入）→ 记录：`case_id`、任务要求、**`output_contract`**（输出字段清单，逐条抄下字段名）、材料路径、体裁/受众/格式约束。
3. 资源清单（`environment/resources.yaml` 或 case 中声明的材料）→ 定位所有可用材料的真实路径。
4. 实际材料：**必须读取真实文件内容**（代码、配置、日志、数据说明、PDF），不能只看文件名或领域标签就假定内容。PDF 用 pdf-text-tool 抽取文本；需要版式时用 pdf-render-tool。

> 路径约定：若环境变量或 case.json 指定了工作目录/输出目录，以它为准；无指定时，工作产物写在 `/app/work`，最终产物写到 `/app/output`。所有路径以实际读取到的为准，不要臆造。

## 第 1 步：抽取要素（Evidence Extraction）

对每个可用材料，抽取六类要素。**每条要素必须记录来源**：`文件路径 + 行号/段 + 原文片段（短引文）`。来源缺一不可，找不到来源的数值一律标"无来源"。

> 可用辅助脚本加速抽取：先运行 `python <SKILL_DIR>/scripts/material_inventory.py <材料目录...>` 做材料清点；对每个配置/代码文件运行 `python <SKILL_DIR>/scripts/extract_parameters.py <文件...>` 得到结构化参数表与冲突列表。脚本是 stdlib-only，缺失或 Python 不可用时降级为手工读取抽取，不阻断流程。`<SKILL_DIR>` 的定位见"辅助脚本"一节。

1. **方法步骤**：从主入口脚本、notebook、`__main__`、train/eval 脚本抽取有序步骤。每步写清：输入 → 操作 → 输出 → 判断/终止条件。多步操作拆开写，不压成一句。
2. **实验设置**：硬件（GPU/CPU/内存）、软件与版本（Python/框架/库）、运行环境（Docker 镜像、conda、requirements）、随机种子、重复次数、训练/验证/测试分别怎么用。**训练、验证、测试条件分开写，禁止串台**。
3. **参数**：从配置文件和 argparse 默认值抽取参数名、取值、单位、作用对象、来源。参数表模板见 `templates/parameter-table.md`。
4. **数据集与划分**：数据集名称、版本/DOI、规模（样本数）、预处理步骤、划分比例、划分随机方式（stratified？seed？）、各子集用途。模板见 `templates/dataset-table.md`。
5. **对照实验**：基线对象及版本、对照条件是否同预算/同数据/同超参搜索、评价指标、统计方式（均值±标准差、显著性检验、重复次数）。模板见 `templates/baseline-table.md`。
6. **复现与限制**：代码版本（commit）、环境、运行命令、数据获取方式、随机种子；限制落到具体失效场景与适用范围。模板见 `templates/reproduction-checklist.md`。

抽取时给每类要素一个覆盖状态标记：`已覆盖 / 部分 / 缺失`。

## 第 2 步：对齐校验（Alignment）

在成稿前做一次一致性检查，防止正文与材料不符：

- 正文每个数值，逐项与第 1 步的抽取表对齐。数值一致才可写入；不一致要么改正，要么在正文标注"材料间冲突"。
- 参数表与正文数值必须一致；数据集版本、划分比例、种子、批次大小、学习率、epoch 数等高频错位项逐项核对。
- **禁止**：为了段落顺畅补写材料里没有的数值（如"训练 300 个 epoch"但日志没有）、把相似但不同的配置混为一谈、用领域常识替代材料事实。
- 发现两个材料对同一事实给出不同值时，**两个都保留并标冲突**，交给作者裁决，不要擅自选一个。

## 第 3 步：发现缺口并追问（Gap & Question）

缺口与不确定处**显式标出**，而不是默默跳过。每类缺口生成**具体的、可回答的问题**（引用具体缺失项），不写"请作者确认"这类套话。分类：

- **参数无来源**：正文需要的某参数在材料中找不到 → 标 `[无来源]`，问"该值来自哪份配置/日志，还是需要补充？"
- **配置冲突**：两份材料数值不一致 → 标 `[冲突]`，列出双方来源，问"以哪份为准？"
- **数据集版本不明** → 标 `[版本待确认]`，问"数据集具体版本/下载链接/哈希是什么？"
- **种子/重复次数缺失** → 标 `[种子缺失]`，问"随机种子与重复次数分别是多少？"
- **对照条件不可比** → 标 `[对照不可比]`，问"基线是否在同一预算/数据/超参搜索下运行？"
- **材料缺失/权限不足** → 标 `[材料缺失]` 或 `[无法读取]`，说明缺什么文件、影响哪一步。

模板与追问清单见 `templates/gap-question-list.md`。

## 第 4 步：成稿（Write the Chapter）

按 task.md 指定的体裁、受众、语言、格式写作。默认结构（可依任务调整，但六类要素都要落位）：

- **方法步骤**：编号列表或分节，逐步写；每步一句话讲清"输入→操作→输出"。
- **实验设置**：单独一节或表格，训练/验证/测试分列，硬件/软件/版本/种子/重复次数写全。
- **参数**：用参数表承载，正文只引用并强调关键参数，避免正文与表格重复且冲突。
- **数据集与划分**：一段 + 一张数据集表，版本与划分写清。
- **对照实验**：基线、对照条件、指标、统计方式写清；"与基线比较"必须落在可比条件上。
- **复现与限制**：复现清单 + 限制到具体失效场景。

写作规则：

1. 数字、术语、引用、图表、关键论断，凡来自材料的一律标注来源（括号 `[来源: 文件名:行号]` 或脚注/引用），不新增材料外事实。
2. 缺口、冲突、待确认处**保留在正文的对应位置**用 `【待确认：具体问题】`、`【无来源】`、`【冲突：A vs B】` 显式标注，同时汇总到交付的确认清单里。
3. 语言/格式遵循 task.md；无指定时用简体中文，术语保留英文原名，数值保留有效数字与单位。
4. 不要为了"读起来完整"而虚构；宁可留 `【待确认】` 也不补造。

## 第 5 步：结构化交付（Deliver）

把最终结果写到输出目录，至少包含：

1. **成稿**：可编辑文稿（Markdown；若任务要求 LaTeX/Word/幻灯片/图，则同时产出对应格式，并为 Office/幻灯片/图生成真实 PDF/PNG 预览）。
2. **事实-来源映射**：数字、术语、引用、图表、关键论断的来源/修改记录，逐条可回溯。模板见 `templates/source-map.md`。
3. **`result.json`**：结构见下。

交付后建议运行 `python <SKILL_DIR>/scripts/self_check.py --output-dir <输出目录>` 做 8 项自查；自查未过项要修正或如实说明。

### result.json 结构

```json
{
  "case_id": "<来自 /input/case.json 的 case_id>",
  "status": "success | partial | failed",
  "<output_contract 中要求的每一个字段>": "<对应内容或文件路径>",
  "deliverable": { "path": "output/methods.md", "format": "markdown", "language": "zh" },
  "fact_source_map": [
    { "fact": "学习率 3e-4", "value": "3e-4", "source": "configs/train.yaml:12", "confidence": "verified" }
  ],
  "change_record": [
    { "type": "added|modified|flagged", "item": "…", "reason": "…" }
  ],
  "confirmations": [
    { "item": "epoch 数", "reason": "日志与配置不一致", "question": "以哪份为准？" }
  ],
  "gaps": [
    { "element": "实验设置", "missing": "随机种子", "impact": "无法复现随机初始化", "question": "随机种子是多少？" }
  ],
  "uncertainty": "<一句话说明整体不确定性与边界>"
}
```

要求：

- **`case_id` 必填**，取自输入，不臆造。
- **`output_contract` 的每个字段都必须出现在 result.json**，字段名原样保留。
- `status` 诚实：全部完成且无需作者介入为 `success`；有缺口但已标注为 `partial`；无法完成或材料严重缺失为 `failed`。
- `fact_source_map` 覆盖正文中的关键数值/术语/引用；`confidence` 用 `verified`（有来源）/`unverified`（无来源）/`conflict`（冲突）。
- 运行失败、材料缺失、无法判断要**分别说明**，不要混写。

## 硬性规则（违反即错）

1. 不补造材料里没有的数值、版本、种子、结果、引用。
2. 每条关键事实必须有来源或明确标"无来源"。
3. 训练/验证/测试条件分开，禁止串台。
4. 材料间冲突必须双列并交作者裁决，不擅自选一个。
5. 缺口与人工确认项显式标注并进入 `confirmations`/`gaps`。
6. `result.json` 必须含 `case_id` 和 `output_contract` 全部字段。
7. 先读真实文件再写，不看文件名/标签就假定内容。
8. 输出可编辑、可继续改；未确认部分明确标注。
9. 预算内先保存"诚实的部分结果"，再逐步完善；不要为凑完整而编造。

## 异常处理（识别并处置，不停摆）

| 情况 | 处置 |
|-|-|
| 材料缺失 | 在 `gaps` 记"材料缺失"，说明缺哪个文件、影响哪类要素；能写的部分照写，标 partial。 |
| 配置冲突 | 双列冲突来源，标 `[冲突]`，进入 `confirmations`。 |
| 参数无来源 | 标 `[无来源]`，不写死值，进入 `confirmations`。 |
| 数据集版本不明 | 标 `[版本待确认]`，追问具体版本/链接/哈希。 |
| 权限不足/文件不可读 | 标 `[无法读取]`，记录路径与错误，改用其他材料，必要时 `status: partial`。 |
| 材料语言/格式异常 | 先尝试 PDF 抽取、OCR、渲染；仍失败则如实记录，不猜内容。 |
| 输出目录不可写 | 写失败要记录错误，优先改写到可写目录并说明。 |

## 自查清单（交付前逐项过一遍）

- [ ] 六类要素是否都出现并落位（步骤/设置/参数/数据/对照/复现与限制）？
- [ ] 正文每个数值都能回溯到材料，且与参数表一致？
- [ ] 训练/验证/测试是否分开，没有串台？
- [ ] 是否存在补造数值（应没有）？
- [ ] 缺口、冲突、待确认项是否显式标注并汇总？
- [ ] `result.json` 是否含 `case_id` + `output_contract` 全部字段 + 诚实 status？
- [ ] 事实-来源映射是否逐条可回溯？
- [ ] 成稿是否可编辑、未确认部分是否标注？
- [ ] Office/幻灯片/图产物是否有真实 PDF/PNG 预览？

## 辅助脚本（可选工具，缺失时降级为手工）

本 Skill 附带 3 个 stdlib-only Python 脚本，用于结构化抽取与自查。运行前先定位 `<SKILL_DIR>`：即本 `SKILL.md` 所在目录（可能是 `/skills/weekly-skill/` 或 `/app/submission/`，用实际读取到的路径；不确定时用 `find`/`ls` 找 `scripts/` 子目录）。

1. `python <SKILL_DIR>/scripts/material_inventory.py <路径...>` → 输出材料清点 JSON（文件、大小、类别、缺失）。
2. `python <SKILL_DIR>/scripts/extract_parameters.py <文件...>` → 输出参数表与冲突列表 JSON。
3. `python <SKILL_DIR>/scripts/self_check.py --output-dir <交付目录> [--output-contract 字段1,字段2,...]` → 输出 8 项自查 JSON。

规则：脚本找不到、Python 不可用或脚本报错时，**不阻断流程**，降级为手工读取抽取与自查，并在 `result.json` 的 `change_record` 里注明"辅助脚本不可用，已手工降级"。

## 相关模板

- 六类要素清单：`templates/element-checklist.md`
- 参数表：`templates/parameter-table.md`
- 数据集表：`templates/dataset-table.md`
- 对照实验表：`templates/baseline-table.md`
- 复现清单：`templates/reproduction-checklist.md`
- 事实-来源映射：`templates/source-map.md`
- 缺口追问清单：`templates/gap-question-list.md`
- result.json 结构与示例：`templates/result-json.md`

最小调用示例见 `examples/minimal-example.md`（其中的输入输出为**示例**，不冒充正式案例结果）。
