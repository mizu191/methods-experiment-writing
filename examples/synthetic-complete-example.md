# 完整合成示例：从材料到成稿与 result.json

> 本页全部为**合成示例（synthetic example）**，只用于演示接口、覆盖关系、冲突/缺口处理与完整交付；不是任何正式测试案例的输入、白板或答案。

## 1. 合成输入

`case.json`：

```json
{
  "case_id": "synthetic-demo",
  "task": "根据材料补写中文方法与实验章节。",
  "output_contract": {
    "methods_text": {"type": "path", "required": true, "description": "可编辑成稿路径"},
    "parameters": {"type": "array", "required": true, "description": "有效参数数组"}
  },
  "materials": ["configs/", "train.py", "run.sh", "logs/train.log", "data/README.md", "baselines/README.md"]
}
```

材料片段：

```yaml
# configs/train.yaml
training:
  epochs: 20
  batch_size: 32
  optimizer: adam
model:
  name: DemoNet
```

```yaml
# configs/eval.yaml
evaluation:
  batch_size: 64
```

```python
# train.py（节选）
parser.add_argument("--lr", default=0.001)
```

```bash
# run.sh
python train.py --config configs/train.yaml --lr 0.0003
```

```text
# logs/train.log
lr=0.0003
epoch 20/20
```

```markdown
# data/README.md
SyntheticSet 含 1200 个样本，归一化到 [0,1]，按类别分层以 8:1:1 划分。
# baselines/README.md
BaselineB 在相同数据划分上评测。
```

材料未提供随机种子、SyntheticSet 版本、BaselineB 版本及其调参预算。

## 2. 候选值与有效值判定

- `lr`：代码默认 `0.001`，CLI 与运行日志均为 `0.0003`；执行链完整，因此主运行有效值为 **3e-4**，默认值被覆盖，不是冲突。
- `batch_size`：训练为 **32**，评测为 **64**；两者 scope 不同，不是冲突。
- `epochs`：配置与日志均为 **20**，记为 verified。
- 随机种子、数据集版本、基线版本与调参预算：无来源，进入 gaps/confirmations。

台账记录示例：

```json
[
  {"evidence_id":"E001","element":"parameters","name":"learning_rate","value":"3e-4","unit":null,"scope":"train","run":"main","stage":"training","source":"logs/train.log:1","quote":"lr=0.0003","origin":"runtime_log","status":"verified"},
  {"evidence_id":"E002","element":"parameters","name":"learning_rate","value":"0.001","unit":null,"scope":"train","run":"main","stage":"training","source":"train.py:2","quote":"default=0.001","origin":"default","status":"verified","not_used_reason":"被 CLI 与日志有效值覆盖"},
  {"evidence_id":"E003","element":"parameters","name":"batch_size","value":64,"unit":"样本","scope":"eval","run":"main","stage":"evaluation","source":"configs/eval.yaml:3","quote":"batch_size: 64","origin":"config","status":"verified"}
]
```

## 3. 合成成稿 `methods.md`

### 方法

本研究以 SyntheticSet 的归一化样本为输入，使用 DemoNet 完成模型训练与评测。训练阶段依据分层划分后的训练子集更新参数，验证子集仅用于过程选择，测试子集仅用于最终评测；三个子集不混用。训练完成后，使用独立评测配置读取模型输出并进行指标计算。

### 实验设置

主训练运行采用 Adam 优化器，学习率为 3e-4，批大小为 32，共训练 20 轮。学习率由运行命令与日志共同确认，代码中的默认值 0.001 被覆盖。评测阶段的批大小为 64；该值属于评测作用域，不与训练批大小合并。

| 参数 | 有效值 | 作用域 | 来源 |
|-|-|-|-|
| learning_rate | 3e-4 | train/main | run.sh、logs/train.log |
| batch_size | 32 | train/main | configs/train.yaml |
| batch_size | 64 | eval/main | configs/eval.yaml |
| epochs | 20 | train/main | configs/train.yaml、logs/train.log |

### 数据与对照

SyntheticSet 含 1200 个样本，数值归一化到 [0,1]，并按类别分层以 8:1:1 划分训练、验证和测试子集。BaselineB 使用相同数据划分进行评测，但其版本与调参预算未在材料中给出，因此本文不声称双方已完成同预算比较。

### 复现与限制

主运行命令为 `python train.py --config configs/train.yaml --lr 0.0003`。【待确认：数据划分与模型初始化的随机种子未在材料中给出】【待确认：SyntheticSet 的版本与获取哈希未给出】【待确认：BaselineB 的版本及调参预算未给出】。因此，当前材料可支持主流程与主要参数的复写，但不足以保证逐位复现或严格的同预算基线比较。

## 4. 合成 `result.json`

```json
{
  "case_id": "synthetic-demo",
  "status": "partial",
  "methods_text": "/app/output/methods.md",
  "parameters": [
    {"name":"learning_rate","value":"3e-4","scope":"train/main","source":"logs/train.log:1"},
    {"name":"batch_size","value":32,"scope":"train/main","source":"configs/train.yaml:4"},
    {"name":"batch_size","value":64,"scope":"eval/main","source":"configs/eval.yaml:3"},
    {"name":"epochs","value":20,"scope":"train/main","source":"configs/train.yaml:3"}
  ],
  "deliverable": {"path":"/app/output/methods.md","format":"markdown","language":"zh"},
  "element_coverage": [
    {"element":"steps","status":"covered"},
    {"element":"setup","status":"partial","reason":"随机种子未提供"},
    {"element":"parameters","status":"covered"},
    {"element":"data","status":"partial","reason":"数据集版本未提供"},
    {"element":"baseline","status":"partial","reason":"基线版本与调参预算未提供"},
    {"element":"repro","status":"partial","reason":"种子和数据版本缺失"}
  ],
  "fact_source_map": [
    {"evidence_id":"E001","fact":"学习率","value":"3e-4","scope":"train/main","source":"logs/train.log:1","quote":"lr=0.0003","confidence":"verified"},
    {"evidence_id":"E003","fact":"评测批大小","value":64,"scope":"eval/main","source":"configs/eval.yaml:3","quote":"batch_size: 64","confidence":"verified"}
  ],
  "change_record": [
    {"type":"modified","location":"实验设置第1段","before":"使用常见学习率","after":"学习率为3e-4","reason":"CLI与运行日志共同确认有效值","evidence_id":"E001"}
  ],
  "confirmations": [
    {"item":"随机种子","reason":"材料未提供","question":"数据划分与模型初始化的随机种子分别是多少？","evidence_ids":[]},
    {"item":"数据集版本","reason":"材料未提供","question":"SyntheticSet 的版本、下载链接或哈希是什么？","evidence_ids":[]},
    {"item":"基线可比性","reason":"版本和调参预算未提供","question":"BaselineB 的版本及调参预算是什么？","evidence_ids":[]}
  ],
  "gaps": [
    {"element":"setup","missing":"随机种子","impact":"无法保证逐位复现","question":"数据划分与初始化种子分别是多少？","evidence_ids":[]},
    {"element":"repro","missing":"随机种子与数据版本","impact":"无法完整复现数据版本与随机过程","question":"请补充随机种子及 SyntheticSet 版本或哈希。","evidence_ids":[]},
    {"element":"data","missing":"数据集版本","impact":"无法确认数据一致性","question":"SyntheticSet 的版本或哈希是什么？","evidence_ids":[]},
    {"element":"baseline","missing":"基线版本与调参预算","impact":"不能声称同预算公平比较","question":"BaselineB 的版本及调参预算是什么？","evidence_ids":[]}
  ],
  "uncertainty": "主流程与有效参数已确认；随机种子、数据集版本和基线可比性仍需作者确认。"
}
```

## 5. 自查预期

实际运行时，可将本例合同字段与 `change_record` 写入 `contract-fields.json`，再用 `assemble_delivery.py --finalize` 从台账派生结果和 `evidence.md`，避免手工同步多份清单。

该合成交付应通过结构、字段类型、真实路径、六类覆盖和缺口同步检查。数值反查只产生人工复核提示；章节编号或 `[0,1]` 等 token 不应被机械判为错误。
