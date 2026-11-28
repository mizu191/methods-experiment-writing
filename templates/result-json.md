# result.json 结构与示例

`result.json` 必须含准确 `case_id`、诚实 `status` 和 case 原 `output_contract` 的每个字段。字段类型、必填性和含义按合同执行：要求正文就写正文，要求路径就写真实路径，不得一律填路径。

## 本 Skill 要求的补充字段

- `deliverable`：实际成稿绝对路径、格式、语言。
- `element_coverage`：六类状态及 N/A 理由。
- `fact_source_map`：由证据台账派生，含 scope/source/quote/confidence。
- `change_record`：位置、before/after、理由、evidence_id。
- `confirmations` 与 `gaps`：具体待确认问题、影响和证据 ID。
- `uncertainty`：整体边界与未决内容。

## 合成示意（不是正式案例结果）

```json
{
  "case_id": "synthetic-demo",
  "status": "partial",
  "methods_text": "output/methods.md",
  "deliverable": {"path": "/app/output/methods.md", "format": "markdown", "language": "zh"},
  "element_coverage": [
    {"element": "steps", "status": "covered"},
    {"element": "setup", "status": "partial", "reason": "随机种子未提供"},
    {"element": "parameters", "status": "covered"},
    {"element": "data", "status": "partial", "reason": "数据集版本未提供"},
    {"element": "baseline", "status": "partial", "reason": "基线调参预算未提供"},
    {"element": "repro", "status": "partial", "reason": "种子缺失影响完全复现"}
  ],
  "fact_source_map": [
    {"evidence_id": "E001", "fact": "学习率", "value": "3e-4", "scope": "train/main", "source": "logs/train.log:18", "quote": "lr=0.0003", "confidence": "verified"}
  ],
  "change_record": [
    {"type": "modified", "location": "实验设置第1段", "before": "使用常见学习率", "after": "学习率为3e-4", "reason": "CLI与日志共同确认", "evidence_id": "E001"}
  ],
  "confirmations": [
    {"item": "随机种子", "reason": "材料未提供", "question": "数据划分与初始化种子分别是多少？", "evidence_ids": ["E020"]}
  ],
  "gaps": [
    {"element": "setup", "missing": "随机种子", "impact": "无法保证逐位复现", "question": "数据划分与初始化种子分别是多少？", "evidence_ids": ["E020"]},
    {"element": "data", "missing": "数据集版本", "impact": "无法确认数据一致性", "question": "数据集版本、链接或哈希是什么？", "evidence_ids": []},
    {"element": "baseline", "missing": "基线调参预算", "impact": "不能声称同预算比较", "question": "各基线的调参预算分别是多少？", "evidence_ids": []},
    {"element": "repro", "missing": "随机种子与数据版本", "impact": "无法完整复现", "question": "请补充随机种子及数据集版本或哈希。", "evidence_ids": ["E020"]}
  ],
  "uncertainty": "主流程与有效参数已确认；随机种子、数据集版本和基线预算仍需作者确认。"
}
```
