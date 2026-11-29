---
name: methods-experiment-writing
description: 撰写、改写、校对、结构化、双语化或格式化学术论文的方法与实验章节。适用于从代码、配置、日志、数据/样本说明和论文底稿中抽取方法步骤、实验设置、参数、数据/样本、对照、复现与限制，生成事实准确、来源可回溯、缺口显式标注的可编辑成稿，并按 /input/case.json 的 output_contract 交付 /app/output/result.json。Use for writing, revising, proofreading, structuring, translating or formatting Methods & Experiments sections from research artifacts, with evidence traceability, scope-aware parameter alignment and explicit gap handling.
---

# 方法与实验章节写作

目标是把材料中的真实实验过程写成**可复现、可追溯、符合任务体裁与受众**的章节。执行核心是唯一证据台账：**契约定标 → 证据抽取 → 有效值/冲突判定 → 双向对齐 → 成稿 → 校验交付**。不要逐条套模板，也不要把成稿写成审计报告。

## 0. 运行时契约（最高优先级）

1. 先读 `/input/task.md`、`/input/case.json` 与实际资源清单，再读材料。**实际输入文件与原论文是事实依据**，不得根据文件名或领域标签补造内容。
2. 从 case 原样取得 `case_id`。解析 `output_contract` 的字段名、类型、必填性和字段含义；字段应写正文、路径、数组还是对象，以合同描述为准，不得一律填文件路径。
3. 识别任务动作：从零生成、改写、校对、双语/翻译、格式化/引用、结构化抽取，或它们的组合。按 `references/task-modes.md` 保留原稿范围、段锚点、修改记录或引用编号，不做合同外重写。
4. 最终产物写入 `/app/output/`（若输入明确指定其他目录则从其指定），工作文件写入 `/app/work/`。`result.json` 必须位于输出目录根部，包含准确 `case_id`、诚实 `status` 和**原 output_contract 的全部字段**。
5. **先交付再完善**：完成输入解析后立即生成合法的最小 `result.json` 和可编辑 `methods.md`，状态暂为 `partial`；随后增量更新。可运行 `python <SKILL_DIR>/scripts/case_contract.py /input/case.json --output-dir /app/output --init`；若已有文件，脚本不会覆盖。
6. 不为等待作者回复而停摆。把问题写入 `confirmations`/`gaps`，正文同步标注，继续完成其余部分。
7. 只在合同明确要求时生成 LaTeX/Office/幻灯片/图及其 PDF/PNG 预览；不要为无关格式消耗预算。

## 1. 材料清点与领域路由

运行一次材料清点，避免反复递归读取：

```bash
python <SKILL_DIR>/scripts/material_inventory.py <材料路径...> --expected <合同点名的文件,可选>
```

依据**实际内容**判断任务分支，并记录判定依据：

- **机器学习/数据驱动**：模型、数据划分、训练/验证/测试、超参数、种子、基线、指标、重复运行。
- **湿实验/材料实验**：样本与试剂、制备步骤、时间/温度/浓度、仪器型号与校准、空白/阳性/阴性对照、生物/技术重复。
- **计算模拟**：模型与泛函、体系/初始结构、网格、边界条件、求解器、收敛阈值、算力环境、基准算例。
- **观测/临床研究**：队列来源、纳入排除、采集流程、变量定义、质量控制、混杂控制、统计方法。

六类要素仍须逐项检查，但允许 `not_applicable`，且必须给出材料依据；不适用不等于缺失，不因此自动追问或降为 `partial`。领域字段映射见 `references/domain-routing.md`。

生成或改写完整章节时，六类覆盖是完整性判据；校对、格式化、双语或结构化任务以合同字段为完成判据，六类要素中有依据的 `not_applicable` 即可，不强制展开成稿。

## 2. 建立唯一证据台账

在工作目录建立 `evidence-ledger.json`，后续 `fact_source_map`、`gaps`、`confirmations` 和正文数值均从它派生；交付前将最终台账复制为 `/app/output/evidence-ledger.json`，供自查与复核。每条记录至少含：

```json
{
  "evidence_id": "E001",
  "element": "parameters",
  "name": "learning_rate",
  "value": "3e-4",
  "unit": null,
  "scope": "train",
  "run": "main",
  "stage": "training",
  "source": "logs/train.log:18",
  "quote": "lr=0.0003",
  "origin": "runtime_log",
  "status": "verified"
}
```

字段规则：

- `scope/run/stage` 用来区分 train 与 eval、不同模型、不同样本、不同运行；**不同作用域的同名参数不是冲突**。
- `origin` 区分 `default`、`config`、`cli`、`runtime_log`、`paper`、`data_doc`、`derived`。直接记录与推导值分开；推导值必须给公式和输入证据。
- `status` 用 `verified`（有来源）、`unverified`（无来源）、`conflict`（同作用域有效值冲突）、`not_applicable`（有依据的不适用）。
- 来源定位到 `文件:行号/页码`，并保留短引文。找不到来源就写 `unverified`，不得编造路径或引文。

可运行抽取脚本获得候选值，但**脚本输出是候选，不是最终事实**：

```bash
python <SKILL_DIR>/scripts/extract_parameters.py <高优先级配置/代码/日志...> --max 300
```

只深读合同相关的高优先级文件；大日志先检索关键词，限制脚本输出条数，不重复“全量清点—全量脚本—全量人工重读”。

### 有效值与覆盖链

对同一 `name + scope + run + stage` 建立候选组，区分以下情况：

1. **覆盖关系**：默认值、配置值、命令行值、运行日志同时出现时，若材料能证明执行链，采用实际运行值，并在台账保留覆盖链；不得把被覆盖的默认值列为冲突。
2. **真正冲突**：同一作用域、同一运行的两个有效来源给出不同值，且不能用覆盖关系解释。双列来源与值，交作者裁决。
3. **多作用域变体**：train/eval、不同模型或不同样本取值不同，分别写，不合并成单一“正确值”。
4. **材料不足**：不能证明覆盖链时，不自行套用优先级；标 `unverified` 或 `conflict` 并追问。

证据分类、冲突和推导规则见 `references/evidence-and-conflicts.md`。

## 3. 六类要素覆盖与双向对齐

将证据映射到六类要素，每类记录 `covered / partial / missing / not_applicable`：

1. **方法步骤**：有序写清输入 → 操作 → 输出 → 判断/终止条件；多步操作不得压成一句。
2. **实验设置**：按任务写硬件、软件版本、环境、仪器/校准、随机化/种子、重复次数；训练、验证、测试或不同实验阶段分别陈述，禁止条件串台。
3. **参数与来源**：名称、有效值、单位、作用对象、作用域、来源和覆盖链；正文与参数表一致。
4. **数据/样本与划分**：名称、版本、规模、来源、预处理/质控、划分或纳入排除、各子集用途、泄漏控制。
5. **对照实验**：基线/参考方法/空白或阴阳性对照及版本，可比预算、控制变量、指标、统计方式和重复次数。
6. **复现与限制**：代码版本、环境、命令、数据/样本获取、随机性、校准/收敛；限制指向具体未评估条件或失效场景，不写套话。

交付前做两遍对齐：

- **反向（正文 → 证据）**：逐个检查正文中的数值、版本、术语、图表和关键论断；每条都能在台账定位，或显式标为待确认。正文不得出现台账外的新事实。
- **正向（证据 → 正文）**：检查高优先级证据是否被采用；未采用者写明原因（被覆盖、属于其他作用域、与合同无关等），防止只写“能读通的主干”。

要素—证据矩阵模板见 `templates/element-evidence-matrix.md`。

## 4. 成稿：论文正文与审阅证据分层

按 task.md 的体裁、语言、受众、格式和字数写作。默认交付：

- `methods.md`：**可编辑、可投稿风格**的正文，组织逻辑优先于模板标题；保留必要的 `【待确认：具体问题】`、`【无来源】`、`【冲突：A vs B】` 标记。
- `evidence.md`：参数表、来源映射、覆盖链、冲突、缺口、修改记录，供复核。文件行号与短引文集中在这里，避免正文被审计信息淹没。
- `result.json`：结构化结果，字段与合同一致。

写作规则：

1. 保持原文的适用范围、限定词、不利结果与关键数字；配置值、测量值、计算值和文献报告值不得混写。
2. 中文采用正式、客观的书面语，用“本研究/本文/该方法”，避免“我/你”、宣传性措辞和无证据的强断言；英文用简洁的被动或主动学术句式。详见 `references/style-guide.md`。
3. 正文数值与参数表使用相同有效数字和单位；推导值给公式，图表编号与材料一致。
4. “与基线比较”必须落在同数据、同预算、同指标定义等可比条件上；条件不明时不得写成已证实的优势。
5. 限制只写材料支持的适用边界或未评估场景；材料没有证据时标待确认，不凭领域常识添加失效结论。
6. 中英文成稿骨架、步骤句式与修改前后示例见 `references/bilingual-chapter.md`；完整流程参照 `examples/synthetic-complete-example.md`（**合成示例，不是正式案例答案**）。

## 5. 结构化结果与状态

`result.json` 采用以下交付结构；**原 output_contract 字段优先级最高**，下列补充字段也是本 Skill 的必检项，不得替代或改名原字段：

```json
{
  "case_id": "<精确复制输入 case_id>",
  "status": "success | partial | failed",
  "<原 output_contract 字段>": "<按合同类型与含义填写>",
  "deliverable": {"path": "/app/output/methods.md", "format": "markdown", "language": "zh"},
  "element_coverage": [
    {"element": "steps|setup|parameters|data|baseline|repro", "status": "covered|partial|missing|not_applicable", "reason": "..."}
  ],
  "fact_source_map": [
    {"fact": "学习率", "value": "3e-4", "scope": "train/main", "source": "logs/train.log:18", "quote": "lr=0.0003", "confidence": "verified"}
  ],
  "change_record": [
    {"type": "added|modified|flagged", "location": "...", "before": "...", "after": "...", "reason": "...", "evidence_id": "E001"}
  ],
  "confirmations": [{"item": "...", "reason": "...", "question": "...", "evidence_ids": ["..."]}],
  "gaps": [{"element": "...", "missing": "...", "impact": "...", "question": "...", "evidence_ids": ["..."]}],
  "uncertainty": "总体不确定性、适用范围与仍未确认的内容"
}
```

`fact_source_map`、`element_coverage`、`gaps`、`confirmations` 必须从同一台账派生，避免数值在多份清单间漂移。可直接在 `result.json` 中手工书写；也可用可选脚本 `python <SKILL_DIR>/scripts/assemble_delivery.py --finalize` 生成（脚本不可用或未运行时，手工派生同样有效，不阻断）。

状态判定：

- `success`：合同要求的任务全部完成，所需事实均有来源；允许有依据的 `not_applicable`。
- `partial`：交付了可用成稿，但存在已标注的材料缺口、冲突或待确认项。
- `failed`：关键输入不可读或没有任何可编辑的有效产物。材料缺失、无法判断、脚本/工具失败分别记录，不混为一谈。

## 6. 校验与预算

1. 开始后尽早落盘最小合法结果；中段更新证据和正文；**最后约 20% 预算只用于合同校验、失败项修复和最终保存**。
2. 最终运行：

```bash
python <SKILL_DIR>/scripts/self_check.py --case /input/case.json --output-dir /app/output --ledger /app/output/evidence-ledger.json
```

3. 脚本输出 `checks`、`warnings`、`all_pass`；`all_pass=false` 时退出码非零。只修复失败项，最多再做一次针对性复查。脚本不能证明科学语义正确，只能检查结构、路径和证据一致性。
4. 保留实际运行命令、失败和降级情况；不要声称执行过未运行的脚本、渲染或实验。

## 硬性规则

1. 不补造数值、版本、种子、样本量、结果、引用或来源。
2. 不凭文件名、领域标签或脚本候选值直接下结论。
3. 区分作用域、覆盖关系与真冲突；不擅自选择冲突值。
4. 六类要素逐项覆盖或有依据地标 `not_applicable`。
5. 正文和证据双向对齐；缺口在正文与 JSON 同步出现。
6. 原 output_contract 全字段、准确 `case_id` 和诚实 `status` 是交付底线。
7. 部分结果必须先保存；工具失败可降级，但不得中断可完成的写作。

## 异常处理

| 情况 | 处置 |
|-|-|
| 材料缺失 | `gaps` 记录缺失文件、影响与追问；其余照写，`partial`。 |
| 配置/日志冲突 | 保留双方来源和作用域，标 `conflict`，进入 `confirmations`。 |
| 参数无来源 | 不写死值，标 `unverified`，给具体问题。 |
| 数据/样本版本不明 | 标待确认，追问版本、链接、哈希或批次。 |
| 权限不足/文件不可读 | 记录路径与错误，尝试可用替代材料，不猜内容。 |
| Python/脚本不可用 | 手工降级，记录到 `change_record`；不阻断。 |
| PDF 文本不足 | 按需再 OCR/渲染；与任务无关的页面不做全量处理。 |
| 输出目录不可写 | 记录错误，使用任务允许的可写目录并说明实际路径。 |

## 资源索引（按需读取）

- 任务模式路由：`references/task-modes.md`
- 领域路由：`references/domain-routing.md`
- 证据、覆盖与冲突：`references/evidence-and-conflicts.md`
- 中英骨架与句式：`references/bilingual-chapter.md`
- 风格规范：`references/style-guide.md`
- 六类写作粒度与强弱对照：`references/six-element-writing-guide.md`
- 失败模式：`references/failure-modes.md`
- 六类清单与矩阵：`templates/element-checklist.md`、`templates/element-evidence-matrix.md`
- 参数/数据/对照/复现/来源/缺口/结果模板：`templates/`
- 最小示例：`examples/minimal-example.md`
- 完整合成示例：`examples/synthetic-complete-example.md`
- 非 ML 计算模拟合成示例：`examples/synthetic-simulation-example.md`

`<SKILL_DIR>` 是本 `SKILL.md` 的实际所在目录，优先检查 `/skills/weekly-skill`；解析资源用该目录的相对路径，不依赖进程当前工作目录。所有示例均为合成示意，不冒充正式案例结果。
