# 事实-来源映射模板（Fact–Source Map）

正文中的关键数字、术语、引用、图表、论断，逐条给出可回溯来源。

```json
[
  { "fact": "学习率", "value": "3e-4", "source": "configs/train.yaml:12", "quote": "lr: 3e-4", "confidence": "verified" },
  { "fact": "训练轮数", "value": "100", "source": "logs/train.log", "quote": "epoch 100/100", "confidence": "verified" },
  { "fact": "数据集划分比例", "value": "8:1:1", "source": "未找到", "quote": null, "confidence": "unverified" },
  { "fact": "批次大小", "value": "32 或 64", "source": "configs/a.yaml:10 vs configs/b.yaml:11", "quote": "batch_size: 32 / batch_size: 64", "confidence": "conflict" }
]
```

**confidence 取值**：
- `verified`：有明确来源。
- `unverified`：材料中无来源，正文标 `[无来源]`。
- `conflict`：多来源冲突，双列并交作者裁决。

规则：`value` 保留原文数值与单位；`quote` 给短引文；`source` 给文件与行号；找不到就写"未找到"，**不要编一个来源**。
