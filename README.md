# 方法与实验章节写作 Skill —— 使用与维护说明

## 这是什么

一个可被 Agent 调用的 Skill，用于把零散的科研材料（代码、配置、日志、数据说明、论文底稿）整理成**可复现、可追溯**的"方法与实验"章节，并显式标注缺口与人工确认项。

核心方法不是填空式模板，而是四步闭环：**抽取要素 → 对齐正文 → 发现缺口并追问 → 成稿交付**。

## 适用场景

- 撰写 / 改写 / 校对论文的 Method / Methods / Experiment / Experimental Setup / Implementation Details 章节。
- 输入为代码、yaml/json/toml 配置、日志、requirements/Dockerfile、数据集说明、README、PDF。
- 需要保证事实与来源一致、标注缺口、给出可复现信息。

## 不适用场景

- 纯理论推导章节（无实验材料）。
- 完全凭空写综述（无任何事实底稿可引用）。
- 用户明确要求"不要标注缺口、直接给出流畅成稿"且授权放弃来源约束时（此时应提示风险，而非静默放弃）。

## 文件结构

```
methods-experiment-writing/
├── SKILL.md                        # Skill 本体（frontmatter + 工作流 + 硬性规则）
├── templates/
│   ├── element-checklist.md        # 六类要素清单
│   ├── parameter-table.md          # 参数表模板
│   ├── dataset-table.md            # 数据集表模板
│   ├── baseline-table.md           # 对照实验表模板
│   ├── reproduction-checklist.md   # 复现清单
│   ├── source-map.md               # 事实-来源映射模板
│   ├── gap-question-list.md        # 缺口追问清单
│   └── result-json.md              # result.json 结构与示例
├── examples/
│   └── minimal-example.md          # 最小调用示例（示意）
└── README.md                       # 本文件
```

## 依赖与版本

- 无第三方运行时依赖；SKILL.md 与模板均为 UTF-8 文本。
- 运行环境由平台提供（科学 Python、PDF 抽取/渲染、OCR、LaTeX 编译、Office 渲染等工具，见 `environment/resources.yaml`）。
- 本 Skill 版本：v1.0（见各文件内容）。

## 输入输出

- 输入：`/input/case.json`（含 `case_id`、任务、`output_contract`、材料路径）与 `/input/task.md`。
- 输出：`/app/output/` 下的成稿（Markdown，必要时 LaTeX/Office/幻灯片/图 + PDF/PNG 预览）、事实-来源映射、`result.json`。

## 关键方法（创新点与边界）

1. **要素抽取**：从代码/配置/日志/数据说明中结构化抽取六类要素，每条带来源。
2. **参数对齐**：正文数值与参数表逐项核对，禁止补造数值。
3. **条件校验**：训练/验证/测试条件分开，对照条件逐项核可比性。
4. **缺口追问**：把"不确定处"转成具体、可回答的问题，而不是套话。

**边界**：本 Skill 不执行实验，不生成实验结果，不替代作者的科学判断；它保证"材料里有什么就写什么、缺什么就标什么"。当材料本身错误时，本 Skill 无法发现语义层面的错误，只能做一致性检查与缺口标注。

## 需人工确认项（常见）

- 材料冲突以哪份为准。
- 无来源参数、数据集版本、随机种子、重复次数、基线版本。
- 语言/受众/格式偏好（若 task.md 未指定）。

## 失败处理

- 材料缺失 → 标 `[材料缺失]` 并写 partial。
- 配置冲突 → 双列来源，交作者裁决。
- 参数无来源 → 标 `[无来源]`，不写死值。
- 数据集版本不明 → 标 `[版本待确认]`。
- 权限不足 → 标 `[无法读取]`，记录路径与错误。
- 输出目录不可写 → 记录错误，改写到可写目录并说明。

## 维护信息

- 改进方向：针对不同学科（ML/CV/NLP/计算物理/材料）增加字段级抽取规则；增加从日志自动推导 epoch/时间成本的规则；沉淀失败模式与优质样例。
- 提交者：SciMaster（本 Skill 为参赛提交版本）。
