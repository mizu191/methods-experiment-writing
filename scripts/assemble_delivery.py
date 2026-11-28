#!/usr/bin/env python3
"""从唯一证据台账装配 result.json 与 evidence.md（stdlib + case_contract.py）。

输入：
  --case       原始 case.json
  --ledger     /app/work/evidence-ledger.json
  --draft      含原 output_contract 字段及 change_record/uncertainty 的 JSON 对象
  --manuscript 已写入的最终可编辑成稿
  --output-dir /app/output
默认只打印预览；显式 --finalize 才原子写入 result.json/evidence.md/台账副本。
"""
import argparse
import json
import os
import sys

from case_contract import normalize_contract, placeholder

ELEMENTS = ["steps", "setup", "parameters", "data", "baseline", "repro"]
UNRESOLVED = {"unverified", "conflict", "missing"}


def read_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def write_atomic(path, text):
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(temp, path)


def cell(value):
    if value is None:
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")[:240]


def gap_from(row):
    name = row.get("missing") or row.get("name") or row.get("fact") or "未命名要素"
    element = row.get("element") or "unknown"
    impact = row.get("impact") or f"{element} 中的 {name} 缺少可核验依据。"
    question = row.get("question") or f"请提供 {name} 的来源、适用范围或确认取值。"
    return {"element": element, "missing": name, "impact": impact,
            "question": question, "evidence_ids": [row["evidence_id"]]}


def coverage_from(ledger):
    coverage = []
    extra_gaps = []
    for element in ELEMENTS:
        rows = [row for row in ledger if row.get("element") == element]
        states = {row.get("status") for row in rows}
        if not rows:
            row = {"element": element, "status": "missing", "reason": "台账无该要素记录"}
            coverage.append(row)
            extra_gaps.append({
                "element": element, "missing": element,
                "impact": f"{element} 尚未进入证据台账，无法确认正文覆盖。",
                "question": f"请补充 {element} 的材料证据；若不适用，请给出设计依据。",
                "evidence_ids": [],
            })
        elif "missing" in states:
            coverage.append({"element": element, "status": "missing", "reason": "存在缺失证据"})
        elif states & {"unverified", "conflict"}:
            coverage.append({"element": element, "status": "partial", "reason": "存在待确认或冲突证据"})
        elif states and states <= {"not_applicable"}:
            coverage.append({"element": element, "status": "not_applicable",
                             "reason": rows[0].get("reason") or "材料表明该要素不适用"})
        else:
            coverage.append({"element": element, "status": "covered"})
    return coverage, extra_gaps


def evidence_markdown(ledger):
    lines = [
        "# 证据与修改记录", "",
        "本文件由 `scripts/assemble_delivery.py` 从唯一证据台账生成。行号与短引文用于复核，科学语义仍以原始材料为准。", "",
        "| evidence_id | element | name/fact | value | scope/run/stage | origin | source | quote | status |",
        "|-|-|-|-|-|-|-|-|-|",
    ]
    for row in ledger:
        lines.append("| " + " | ".join([
            cell(row.get("evidence_id")), cell(row.get("element")),
            cell(row.get("fact") or row.get("name")), cell(row.get("value")),
            cell(f"{row.get('scope')}/{row.get('run')}/{row.get('stage')}"),
            cell(row.get("origin")), cell(row.get("source")), cell(row.get("quote")),
            cell(row.get("status")),
        ]) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--ledger", required=True)
    parser.add_argument("--draft", required=True)
    parser.add_argument("--manuscript", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--language", default="zh")
    parser.add_argument("--finalize", action="store_true")
    args = parser.parse_args()

    try:
        case = read_json(args.case)
        draft = read_json(args.draft)
        ledger = read_json(args.ledger)
        if not isinstance(case, dict) or not isinstance(draft, dict):
            raise ValueError("case 与 draft 根节点必须是对象")
        if not isinstance(ledger, list) or not all(isinstance(row, dict) for row in ledger):
            raise ValueError("ledger 必须是对象数组")
        if not os.path.isfile(args.manuscript):
            raise ValueError(f"成稿不存在: {args.manuscript}")
    except Exception as exc:
        print(json.dumps({"error": "input_validation_failed", "detail": str(exc)}, ensure_ascii=False))
        return 2

    ids = [row.get("evidence_id") for row in ledger]
    errors = []
    if not ledger or any(not rid for rid in ids) or len(ids) != len(set(ids)):
        errors.append("ledger 必须非空且 evidence_id 非空、唯一")
    for index, row in enumerate(ledger):
        if row.get("status") == "verified" and (not row.get("source") or not row.get("quote")):
            errors.append(f"ledger[{index}] verified 但 source/quote 为空")

    raw = None
    for key in ("output_contract", "outputContract", "output-contract"):
        if key in case:
            raw = case[key]
            break
    fields, warnings = normalize_contract(raw)
    case_id = case.get("case_id") or case.get("caseId") or case.get("id")
    coverage, coverage_gaps = coverage_from(ledger)
    gaps = [gap_from(row) for row in ledger if row.get("status") in UNRESOLVED] + coverage_gaps
    confirmations = [{"item": row["missing"], "reason": row["impact"],
                      "question": row["question"], "evidence_ids": row["evidence_ids"]}
                     for row in gaps]
    fsm = []
    for row in ledger:
        status = row.get("status")
        if status not in ("verified", "unverified", "conflict"):
            continue
        fsm.append({
            "evidence_id": row["evidence_id"],
            "fact": row.get("fact") or row.get("name") or "未命名事实",
            "value": row.get("value"), "unit": row.get("unit"),
            "scope": f"{row.get('scope')}/{row.get('run')}/{row.get('stage')}",
            "source": row.get("source"), "quote": row.get("quote"),
            "origin": row.get("origin"),
            "confidence": "unverified" if status == "missing" else status,
        })

    manuscript = os.path.abspath(args.manuscript)
    out = os.path.abspath(args.output_dir)
    result = {
        "case_id": case_id,
        "status": "partial" if gaps else "success",
        "deliverable": {"path": manuscript, "format": os.path.splitext(manuscript)[1].lstrip(".").lower(),
                        "language": args.language},
        "element_coverage": coverage,
        "fact_source_map": fsm,
        "change_record": draft.get("change_record") if isinstance(draft.get("change_record"), list) else [],
        "confirmations": confirmations,
        "gaps": gaps,
        "uncertainty": draft.get("uncertainty") or (
            f"尚有 {len(gaps)} 项材料缺口或待确认内容；详见 gaps。"
            if gaps else "结构与来源检查已完成；科学语义仍以原始材料为准。"),
    }
    missing_contract = []
    for field in fields:
        name = field["name"]
        if name in draft:
            result[name] = draft[name]
        elif name not in result:
            result[name] = placeholder(field)
            missing_contract.append(name)
    if draft.get("status") == "failed":
        result["status"] = "failed"

    evidence = evidence_markdown(ledger)
    summary = {
        "case_id": case_id, "status": result["status"],
        "ledger_records": len(ledger), "fact_source_map": len(fsm),
        "gaps": len(gaps), "missing_contract_fields": missing_contract,
        "errors": errors, "warnings": warnings, "finalized": bool(args.finalize),
    }
    if args.finalize and not errors:
        os.makedirs(out, exist_ok=True)
        write_atomic(os.path.join(out, "result.json"), json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        write_atomic(os.path.join(out, "evidence.md"), evidence)
        write_atomic(os.path.join(out, "evidence-ledger.json"), json.dumps(ledger, ensure_ascii=False, indent=2) + "\n")
        summary["files"] = [os.path.join(out, name) for name in
                            ("result.json", "evidence.md", "evidence-ledger.json")]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if errors or missing_contract else 0


if __name__ == "__main__":
    sys.exit(main())
