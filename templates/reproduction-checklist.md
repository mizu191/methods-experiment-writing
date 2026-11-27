# 复现清单（Reproduction Checklist）

| 项 | 内容 | 来源 | 状态 |
|-|-|-|-|
| 代码版本 | commit / tag | `.git` / `README` |  |
| 环境 | Docker 镜像 / conda env / Python 版本 | `Dockerfile` / `requirements.txt` |  |
| 依赖 | 关键库及版本 | `requirements.txt` / `environment.yml` |  |
| 运行命令 | 训练 / 评测命令 | `README` / `Makefile` / 日志 |  |
| 数据获取 | 数据集下载链接 / 版本 / 哈希 | `data/README` |  |
| 随机种子 | 各环节种子 | 配置 / 脚本 |  |
| 重复次数 | 独立运行次数与统计 | 日志 / 脚本 |  |
| 硬件 | GPU/CPU 型号与数量 | 日志 / 说明 |  |

**规则**：
- 缺哪项标哪项，进入缺口清单；不要写"环境见官方文档"这类不可复现的套话。
- 命令必须是材料里真实存在的（或可从前述材料明确推出），不编造。
