# result.json 结构与示例

`result.json` 必须包含 `case_id` 与 `/input/case.json` 中 `output_contract` 声明的**每一个字段**；字段名原样保留。其余字段为推荐结构。

## 结构

```json
{
  "case_id": "<来自输入，不臆造>",
  "status": "success | partial | failed",
  "<output_contract 字段>": "<值或文件路径>",
  "deliverable": { "path": "output/methods.md", "format": "markdown", "language": "zh" },
  "fact_source_map": [
    { "fact": "…", "value": "…", "source": "…", "quote": "…", "confidence": "verified|unverified|conflict" }
  ],
  "change_record": [
    { "type": "added|modified|flagged", "item": "…", "reason": "…" }
  ],
  "confirmations": [
    { "item": "…", "reason": "…", "question": "…" }
  ],
  "gaps": [
    { "element": "…", "missing": "…", "impact": "…", "question": "…" }
  ],
  "uncertainty": "…"
}
```

## 示例（示意，非正式案例结果）

```json
{
  "case_id": "case-001",
  "status": "partial",
  "methods_text": "output/methods.md",
  "deliverable": { "path": "output/methods.md", "format": "markdown", "language": "zh" },
  "fact_source_map": [
    { "fact": "学习率", "value": "3e-4", "source": "configs/train.yaml:12", "quote": "lr: 3e-4", "confidence": "verified" },
    { "fact": "epoch 数", "value": "100", "source": "logs/train.log", "quote": "epoch 100/100", "confidence": "verified" },
    { "fact": "随机种子", "value": "未找到", "source": null, "quote": null, "confidence": "unverified" }
  ],
  "change_record": [
    { "type": "flagged", "item": "随机种子", "reason": "材料中未找到 seed 设置" }
  ],
  "confirmations": [
    { "item": "随机种子", "reason": "配置与脚本均未设置", "question": "数据划分与初始化种子分别是多少？" }
  ],
  "gaps": [
    { "element": "实验设置", "missing": "随机种子", "impact": "无法复现随机初始化", "question": "随机种子是多少？" }
  ],
  "uncertainty": "正文主体已按材料写成；随机种子等个别设置缺失，已标注待作者确认。"
}
```

> 此示例为示意输出，不冒充正式案例结果。
