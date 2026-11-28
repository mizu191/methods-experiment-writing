# 事实—来源映射模板

从唯一证据台账派生，不另行手工维护一套不一致的数值。

```json
[
  {
    "evidence_id": "E001",
    "fact": "主运行学习率",
    "value": "3e-4",
    "unit": null,
    "scope": "train/main/training",
    "source": "logs/train.log:18",
    "quote": "lr=0.0003",
    "origin": "runtime_log",
    "confidence": "verified"
  },
  {
    "evidence_id": "E020",
    "fact": "随机种子",
    "value": null,
    "scope": "all/main",
    "source": null,
    "quote": null,
    "confidence": "unverified"
  }
]
```

`confidence`：`verified / unverified / conflict`。`verified` 必须有非空 `source` 和 `quote`；`unverified` 的 `source` 为 null；`conflict` 需在台账保留双方来源。推导值另记 `origin: derived` 及公式和输入证据。不要编造来源、行号或引文。
