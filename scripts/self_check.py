#!/usr/bin/env python3
"""交付自查（stdlib only）：校验 result.json 与成稿的完整性与可追溯性。

用法:
    python self_check.py --output-dir <dir> [--output-contract field1,field2,...]

检查项 (8):
  1) result.json 存在且为合法 JSON
  2) result.json 含 case_id 且非空
  3) result.json 含 status (success/partial/failed)
  4) result.json 覆盖 output_contract 声明的每个字段
  5) result.json 含 fact_source_map 且非空
  6) 成稿文件存在且非空
  7) 成稿含六类要素关键词 (方法/步骤、设置/环境、参数、数据/划分、对照/基线、复现/限制)
  8) 缺口与待确认项被显式标注 (【待确认】/【无来源】/【冲突】 或 gaps/confirmations 非空)

输出 (JSON): {"checks":[{"id","name","pass","detail"}], "all_pass": bool}
"""
import os, sys, json, argparse, re

SIX_ELEMENT_RE = [
    ("steps", re.compile(r"步骤|方法|Method|Steps|Procedure|流程")),
    ("setup", re.compile(r"设置|环境|硬件|软件|版本|种子|Setup|Environment|hardware|seed")),
    ("parameters", re.compile(r"参数|学习率|batch|lr|Parameter|learning_rate")),
    ("data", re.compile(r"数据|划分|预处理|Dataset|split|train|validation|test")),
    ("baseline", re.compile(r"对照|基线|Baseline|对比|评价指标|指标")),
    ("repro", re.compile(r"复现|限制|Reproduc|Limitation|命令|command|依赖")),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--output-contract", default="")
    args = ap.parse_args()

    d = args.output_dir
    checks = []

    rj_path = os.path.join(d, "result.json")
    result = None
    if os.path.isfile(rj_path):
        try:
            result = json.load(open(rj_path, "r", encoding="utf-8"))
            checks.append({"id": 1, "name": "result.json 合法 JSON", "pass": True, "detail": rj_path})
        except Exception as e:
            checks.append({"id": 1, "name": "result.json 合法 JSON", "pass": False, "detail": str(e)})
    else:
        checks.append({"id": 1, "name": "result.json 合法 JSON", "pass": False, "detail": "missing"})

    case_id_ok = bool(result and result.get("case_id"))
    checks.append({"id": 2, "name": "case_id 非空", "pass": case_id_ok,
                   "detail": str(result.get("case_id")) if result else "no result.json"})

    status_ok = bool(result and result.get("status") in ("success", "partial", "failed"))
    checks.append({"id": 3, "name": "status 诚实取值", "pass": status_ok,
                   "detail": str(result.get("status")) if result else "no result.json"})

    contract = [c.strip() for c in args.output_contract.split(",") if c.strip()]
    missing_contract = [c for c in contract if result is None or c not in result]
    checks.append({"id": 4, "name": "output_contract 字段覆盖", "pass": not missing_contract,
                   "detail": f"missing={missing_contract}" if missing_contract else f"covered={len(contract)}"})

    fsm = result.get("fact_source_map") if result else None
    checks.append({"id": 5, "name": "fact_source_map 非空", "pass": bool(isinstance(fsm, list) and fsm),
                   "detail": f"{len(fsm)} 条" if isinstance(fsm, list) else "无"})

    # 找成稿文件
    manuscript = None
    cand = (result or {}).get("deliverable") or {}
    cand_path = cand.get("path") if isinstance(cand, dict) else None
    if cand_path:
        p = os.path.join(d, os.path.basename(cand_path))
        if os.path.isfile(p):
            manuscript = p
    if manuscript is None:
        for f in os.listdir(d):
            if f.lower().endswith((".md", ".tex", ".txt")) and f != "result.json":
                manuscript = os.path.join(d, f)
                break
    if manuscript and os.path.isfile(manuscript):
        text = open(manuscript, "r", encoding="utf-8", errors="replace").read()
        checks.append({"id": 6, "name": "成稿文件存在且非空", "pass": bool(text.strip()),
                       "detail": manuscript})
        hits = [name for name, rx in SIX_ELEMENT_RE if rx.search(text)]
        missing_elems = [name for name, rx in SIX_ELEMENT_RE if not rx.search(text)]
        checks.append({"id": 7, "name": "六类要素覆盖", "pass": len(hits) >= 5,
                       "detail": f"命中={hits} 缺失={missing_elems}"})
        flag = bool(re.search(r"【待确认|【无来源|【冲突|\[无来源|\[待确认|\[冲突", text))
        gaps_ok = bool((result or {}).get("gaps") or (result or {}).get("confirmations"))
        checks.append({"id": 8, "name": "缺口/待确认显式标注", "pass": flag or gaps_ok,
                       "detail": f"正文标注={flag} 清单={gaps_ok}"})
    else:
        checks.append({"id": 6, "name": "成稿文件存在且非空", "pass": False, "detail": "未找到成稿"})
        checks.append({"id": 7, "name": "六类要素覆盖", "pass": False, "detail": "无成稿"})
        checks.append({"id": 8, "name": "缺口/待确认显式标注", "pass": False, "detail": "无成稿"})

    all_pass = all(c["pass"] for c in checks)
    print(json.dumps({"checks": checks, "all_pass": all_pass}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
