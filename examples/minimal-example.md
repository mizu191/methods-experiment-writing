# 最小调用示例（Minimal Example）

> 本页输入与输出均为**示意（示例）**，用于说明接口与完整使用流程，不冒充正式案例结果。

## 输入（示意）

`/input/case.json`：

```json
{
  "case_id": "demo-case",
  "task": "根据提供的代码与配置，为论文补写 Methods 章节（方法与实验设置），中文、面向期刊读者。",
  "output_contract": {
    "methods_text": "方法章节正文（markdown 路径）",
    "parameters": "参数表（JSON 数组）"
  },
  "materials": ["code/train.py", "configs/train.yaml", "data/README.md"]
}
```

## 调用方式（示意）

Agent 加载本 Skill 后，按 SKILL.md 流程执行：

1. 读 `task.md` 与 `case.json`，抄下 `output_contract` 字段（`methods_text`、`parameters`）。
2. 读取三个材料文件，抽取六类要素并记录来源。
3. 对齐校验、标注缺口、写正文与参数表。
4. 输出到 `/app/output`，生成 `result.json`。

## 输出（示意）

`/app/output/methods.md`（节选）：

> 模型使用 Adam 优化器训练，学习率 `3e-4`（来源：`configs/train.yaml:12`），共训练 100 轮（来源：`logs/train.log`，`epoch 100/100`）。数据划分比例为 8:1:1。随机种子在材料中未找到，标注 `【无来源】`，需作者确认。

`/app/output/result.json`（节选）：

```json
{
  "case_id": "demo-case",
  "status": "partial",
  "methods_text": "output/methods.md",
  "parameters": [
    { "name": "learning_rate", "value": "3e-4", "unit": null, "target": "Adam", "source": "configs/train.yaml:12", "status": "verified" },
    { "name": "seed", "value": null, "unit": null, "target": "数据划分", "source": null, "status": "unverified" }
  ],
  "fact_source_map": [
    { "fact": "学习率", "value": "3e-4", "source": "configs/train.yaml:12", "confidence": "verified" },
    { "fact": "随机种子", "value": null, "source": null, "confidence": "unverified" }
  ],
  "confirmations": [
    { "item": "随机种子", "question": "数据划分与初始化的随机种子分别是多少？" }
  ],
  "uncertainty": "正文已按材料写成；随机种子缺失，已标注待作者确认。"
}
```
