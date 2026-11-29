# 方法与实验章节写作 Skill

把代码、配置、日志、数据/样本说明和论文底稿整理为**可复现、可追溯、可编辑**的方法与实验章节，并显式标注材料缺口、冲突和人工确认项。

核心不是填空模板，而是：**契约优先 → 唯一证据台账 → 有效值/冲突判定 → 双向对齐 → 论文成稿 → 严格自查**。

## 适用与边界

适用于撰写、改写或校对 Methods / Experiments / Experimental Setup / Implementation Details 等章节，支持机器学习、湿实验、计算模拟和观测研究。纯理论推导、无事实底稿的凭空综述不属于本 Skill 的目标。

本 Skill 不执行实验，不生成实验结果，不替代作者的科学判断。脚本只提供候选抽取和结构校验；最终有效值、冲突和科学语义必须依据实际材料判断。

## 文件结构

```
methods-experiment-writing/
├── SKILL.md
├── README.md
├── LICENSE
├── references/
│   ├── task-modes.md                # 生成/改写/校对/双语/格式/结构化模式
│   ├── domain-routing.md            # ML/湿实验/模拟/观测的六要素映射与 N/A
│   ├── evidence-and-conflicts.md    # 来源、覆盖链、作用域、冲突与推导规则
│   ├── bilingual-chapter.md         # 中英骨架、步骤句式、修改前后示例
│   ├── style-guide.md               # 学术语气、证据强度、数字与单位
│   ├── six-element-writing-guide.md # 六类要素的信息粒度与强弱写法对照
│   └── failure-modes.md             # 常见失败模式与修复
├── templates/
│   ├── element-checklist.md
│   ├── element-evidence-matrix.md   # 要素—证据—正文双向矩阵
│   ├── parameter-table.md
│   ├── dataset-table.md
│   ├── baseline-table.md
│   ├── reproduction-checklist.md
│   ├── source-map.md
│   ├── gap-question-list.md
│   └── result-json.md
├── scripts/
│   ├── case_contract.py             # 解析契约；显式 --init 创建最早交付骨架
│   ├── assemble_delivery.py         # 可选：从台账派生 result/evidence
│   ├── material_inventory.py        # 材料清点与缺失提示
│   ├── extract_parameters.py        # 结构化参数候选、作用域与覆盖/冲突分组
│   └── self_check.py                # 契约、路径、来源、覆盖、缺口同步自查
└── examples/
    ├── minimal-example.md
    ├── synthetic-complete-example.md # 完整合成流程；不是正式案例答案
    └── synthetic-simulation-example.md # 非 ML 计算模拟示例；不是正式案例答案
```

## 调用与输入输出

1. 读取 `/input/task.md`、`/input/case.json` 和实际材料。
2. 用 `case_contract.py` 解析 `case_id`、`output_contract` 字段/类型/必填性；显式 `--init` 可创建不覆盖已有文件的最小交付骨架。
3. 在 `/app/work/` 建立证据台账，完成六类覆盖和双向对齐；若使用可选装配器，才需把合同字段写入 `contract-fields.json`。
4. 在 `/app/output/` 写 `methods.md`、`evidence.md`、台账副本和 `result.json`；`assemble_delivery.py --finalize` 是可选派生工具，不运行脚本时手工派生同样有效。
5. 运行 `self_check.py --case /input/case.json --output-dir /app/output --ledger /app/output/evidence-ledger.json`，按失败项修复。

`result.json` 必须包含准确 `case_id`、`status` 和原 `output_contract` 全字段。合同字段的类型与含义优先于本 Skill 的补充结构。

## 依赖与失败处理

- 5 个脚本均为 Python stdlib-only；TOML 解析使用 Python 3.11+ 的 `tomllib`，不可用时其他格式仍可处理。
- 脚本或 Python 不可用时手工降级并记录，不阻断写作。
- 材料缺失、冲突、无来源、版本不明、权限不足分别记录；不编造事实或来源。
- 只有合同明确要求时才生成 LaTeX/Office/幻灯片/图及 PDF/PNG 预览。

## 安装与路径

- 评测环境由平台将本目录安装为 `/skills/weekly-skill`；本地复用时将完整目录复制到 Agent 的 Skill 扫描目录，保留相对结构。
- 无需 `pip install` 或访问作者个人文件。脚本通过 `<SKILL_DIR>/scripts/` 定位，不依赖进程当前工作目录。
- 输入路径为 `/input/case.json`、`/input/task.md`；工作文件在 `/app/work/`，最终结果在 `/app/output/`。

## 需人工确认项

- 同一作用域的有效值冲突及其权威来源。
- 无来源参数、随机种子、重复次数、数据/样本版本和基线可比条件。
- 合同未明确的语言、受众、格式，以及翻译中的术语选择。
- 材料未覆盖的限制只能标为未评估，不由 Skill 自动推断为失效结论。

## 验证范围

`self_check.py` 检查：输出目录和 result 对象、case_id 一致性、合同字段/类型/必填值、真实可编辑成稿路径、六类覆盖、缺口条目、来源结构、正文与 JSON 缺口同步、status 一致性、修改记录/不确定性、台账 ID 回溯。数值反查仅产生人工复核 warning。它不证明科学语义正确。

## 维护信息

- 修改台账字段时，须同步更新 `assemble_delivery.py`、`self_check.py`、模板和全部示例，避免接口漂移。
- 每次修订至少运行一次完整合成夹具和一个失败夹具，检查退出码、资源路径与 UTF-8 编码。
- 新增领域规则只扩展字段映射，不降低“无来源不补造、冲突不擅断、合同字段不遗漏”的底线。

版本：v3.3（基于全版本复盘，仅新增六类写作质量指导和非 ML 合成示例；流程、脚本与自查规则不变）。
