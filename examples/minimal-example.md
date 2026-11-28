# 最小调用示例

> 本页为**合成示意**，不冒充正式案例结果。完整材料→台账→成稿→result 流程见 `synthetic-complete-example.md`。

## 输入（合成）

```json
{
  "case_id": "demo-case",
  "task": "根据代码与配置补写中文 Methods 章节。",
  "output_contract": {
    "methods_text": {"type": "path", "required": true},
    "parameters": {"type": "array", "required": true}
  },
  "materials": ["train.py", "configs/train.yaml", "logs/train.log"]
}
```

## 调用

```bash
python <SKILL_DIR>/scripts/case_contract.py /input/case.json --output-dir /app/output --init
python <SKILL_DIR>/scripts/material_inventory.py train.py configs/train.yaml logs/train.log
python <SKILL_DIR>/scripts/extract_parameters.py train.py configs/train.yaml logs/train.log
```

Agent 根据真实材料建立证据台账、区分默认值/配置/CLI/日志与作用域，写成稿，并把合同字段写入 `/app/work/contract-fields.json`。随后装配并自查：

```bash
python <SKILL_DIR>/scripts/assemble_delivery.py --case /input/case.json --ledger /app/work/evidence-ledger.json --draft /app/work/contract-fields.json --manuscript /app/output/methods.md --output-dir /app/output --finalize
python <SKILL_DIR>/scripts/self_check.py --case /input/case.json --output-dir /app/output --ledger /app/output/evidence-ledger.json
```

## 输出片段（合成）

成稿：

> 主训练运行采用 Adam 优化器，学习率为 3e-4，共训练 20 轮；学习率由运行日志确认。【待确认：随机种子未在材料中给出】

`result.json`：

```json
{
  "case_id": "demo-case",
  "status": "partial",
  "methods_text": "/app/output/methods.md",
  "parameters": [
    {"name": "learning_rate", "value": "3e-4", "scope": "train/main", "source": "logs/train.log:1"}
  ],
  "deliverable": {"path": "/app/output/methods.md", "format": "markdown", "language": "zh"},
  "element_coverage": [
    {"element": "steps", "status": "covered"},
    {"element": "setup", "status": "partial", "reason": "种子缺失"},
    {"element": "parameters", "status": "covered"},
    {"element": "data", "status": "covered"},
    {"element": "baseline", "status": "not_applicable", "reason": "本任务无对照实验"},
    {"element": "repro", "status": "partial", "reason": "种子缺失"}
  ],
  "fact_source_map": [
    {"fact": "学习率", "value": "3e-4", "source": "logs/train.log:1", "quote": "lr=0.0003", "confidence": "verified"}
  ],
  "change_record": [],
  "confirmations": [
    {"item": "随机种子", "reason": "材料未提供", "question": "数据划分与初始化种子分别是多少？"}
  ],
  "gaps": [
    {"element": "setup", "missing": "随机种子", "impact": "无法保证逐位复现", "question": "数据划分与初始化种子分别是多少？"},
    {"element": "repro", "missing": "随机种子", "impact": "无法复现随机过程", "question": "数据划分与初始化种子分别是多少？"}
  ],
  "uncertainty": "主要参数已确认；随机种子仍需作者确认。"
}
```
