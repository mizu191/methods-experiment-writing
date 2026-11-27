# 参数表模板（Parameter Table）

正文数值必须与此表一致；来源必须可回溯到具体文件与行号。

| 参数名 | 取值 | 单位 | 作用对象 | 来源 | 状态 |
|-|-|-|-|-|-|
| learning_rate | 3e-4 | — | Adam 优化器 | `configs/train.yaml:12` | verified |
| batch_size | 32 | 样本 | 训练 | `train.py:88`（argparse 默认） | verified |
| epochs | 100 | 轮 | 训练 | `logs/train.log`（`epoch 100/100`） | verified |
| weight_decay | 1e-4 | — | 正则 | 未在材料中找到 | unverified |

**状态取值**：
- `verified`：有明确来源。
- `unverified`：材料中找不到，正文标 `[无来源]`，进入确认清单。
- `conflict`：多份材料不一致，双列来源并交作者裁决。

**来源格式**：`文件路径:行号` 或 `文件路径（第 N 行）`，附一句短引文便于复核。
