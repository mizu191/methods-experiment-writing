# 参数表模板

| 参数名 | 有效值 | 单位 | 作用对象 | scope/run/stage | origin | 来源 | 覆盖链/冲突 | 状态 |
|-|-|-|-|-|-|-|-|-|
| learning_rate | 3e-4 | — | Adam/train | train/main/training | cli+runtime_log | `run.sh:8`; `train.log:18` | default 1e-3 → CLI 3e-4 → log 3e-4 | verified |
| batch_size | 32 | 样本 | 训练 | train/main/training | config | `train.yaml:12` | — | verified |
| batch_size | 64 | 样本 | 评测 | eval/main/evaluation | config | `eval.yaml:5` | 与训练不同作用域，非冲突 | verified |
| seed | 未知 | — | 数据划分/初始化 | all/main | — | 未找到 | — | unverified |

规则：同名不同 scope 不是冲突；默认值被实际运行覆盖不是冲突；同 scope 的有效来源不一致才是 conflict。统一单位后再比较。`verified` 必须有来源；无来源不要写死值。
