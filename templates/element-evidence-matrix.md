# 要素—证据矩阵（唯一台账的正文视图）

每一行对应一个可定位证据或一个明确缺口；`evidence_id` 与 `evidence-ledger.json` 一致。正文、参数表、来源映射、缺口清单均从同一台账派生。

| evidence_id | element | 正文锚点/claim | value + unit | scope/run/stage | source + quote | origin | status | 不采用原因/追问 |
|-|-|-|-|-|-|-|-|-|
| E001 | parameters | 主运行学习率 | 3e-4 | train/main/training | logs/train.log:18 “lr=0.0003” | runtime_log | verified | — |
| E002 | parameters | 主运行学习率默认值 | 1e-3 | train/main/training | train.py:41 “default=1e-3” | default | verified | 被 CLI 与日志有效值覆盖 |
| E003 | parameters | 评测批大小 | 64 | eval/main/evaluation | eval.yaml:5 “batch_size: 64” | config | verified | 与训练批大小不同作用域 |
| E004 | setup | 随机种子 | 未知 | all/main | source: null | — | unverified | “数据划分与初始化种子分别是多少？” |

## 两遍对齐记录

### 正文 → 证据

| 正文位置 | 数值/论断 | evidence_id | 结果 |
|-|-|-|-|
| 实验设置第 1 段 | 学习率 3e-4 | E001 | 一致 |
| 方法步骤第 2 段 | 20 轮 | E010 | 一致 |

### 证据 → 正文

| evidence_id | 是否采用 | 正文位置或不采用原因 |
|-|-|-|
| E001 | 是 | 实验设置第 1 段 |
| E002 | 否 | 被覆盖，仅在覆盖链说明 |
| E003 | 是 | 评测设置段 |

完成判据：正文无台账外事实；高优先级证据均“采用”或有不采用原因；所有 `unverified/conflict` 都进入正文待确认标记和 JSON 缺口清单。
