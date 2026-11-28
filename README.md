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
│   ├── domain-routing.md            # ML/湿实验/模拟/观测的六要素映射与 N/A
│   ├── evidence-and-conflicts.md    # 来源、覆盖链、作用域、冲突与推导规则
│   ├── bilingual-chapter.md         # 中英骨架、步骤句式、修改前后示例
│   ├── style-guide.md               # 学术语气、证据强度、数字与单位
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
│   ├── material_inventory.py        # 材料清点与缺失提示
│   ├── extract_parameters.py        # 结构化参数候选、作用域与覆盖/冲突分组
│   └── self_check.py                # 契约、路径、来源、覆盖、缺口同步自查
└── examples/
    ├── minimal-example.md
    └── synthetic-complete-example.md # 完整合成流程；不是正式案例答案
```

## 调用与输入输出

1. 读取 `/input/task.md`、`/input/case.json` 和实际材料。
2. 用 `case_contract.py` 解析 `case_id`、`output_contract` 字段/类型/必填性；显式 `--init` 可创建不覆盖已有文件的最小交付骨架。
3. 在 `/app/work/` 建立证据台账，完成六类覆盖和双向对齐；交付前复制到 `/app/output/evidence-ledger.json`。
4. 在 `/app/output/` 写 `methods.md`、`evidence.md`、`evidence-ledger.json` 与 `result.json`。
5. 运行 `self_check.py --case /input/case.json --output-dir /app/output --ledger /app/output/evidence-ledger.json`，按失败项修复。

`result.json` 必须包含准确 `case_id`、`status` 和原 `output_contract` 全字段。合同字段的类型与含义优先于本 Skill 的补充结构。

## 依赖与失败处理

- 4 个脚本均为 Python stdlib-only；TOML 解析使用 Python 3.11+ 的 `tomllib`，不可用时其他格式仍可处理。
- 脚本或 Python 不可用时手工降级并记录，不阻断写作。
- 材料缺失、冲突、无来源、版本不明、权限不足分别记录；不编造事实或来源。
- 只有合同明确要求时才生成 LaTeX/Office/幻灯片/图及 PDF/PNG 预览。

## 验证范围

`self_check.py` 检查：输出目录和 result 对象、case_id 一致性、合同字段/类型/必填值、真实可编辑成稿路径、六类覆盖、缺口条目、来源结构、正文与 JSON 缺口同步、status 一致性、修改记录/不确定性、台账 ID 回溯。数值反查仅产生人工复核 warning。它不证明科学语义正确。

版本：v2.0（契约优先、覆盖链、领域路由与完整合成示例）。
