#!/usr/bin/env python3
"""交付结构与证据一致性自查（stdlib + 同目录 case_contract.py）。

只检查结构、路径和证据一致性，不证明科学语义正确。
退出码：0=全部通过；1=有失败项；2=输入/目录错误。
"""
import argparse
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

from case_contract import normalize_contract

ELEMENTS = ["steps", "setup", "parameters", "data", "baseline", "repro"]
STATUSES = {"covered", "partial", "missing", "not_applicable"}
MARKERS = re.compile(
    r"【待确认|【无来源|【冲突|\[待确认|\[无来源|\[冲突|"
    r"\[材料缺失|\[无法读取|\[版本待确认|\[种子缺失|\[对照不可比"
)


class Report:
    def __init__(self):
        self.checks = []
        self.warnings = []

    def add(self, ident, name, passed, detail):
        self.checks.append({"id": ident, "name": name, "pass": bool(passed), "detail": detail})

    @property
    def all_pass(self):
        return all(row["pass"] for row in self.checks)


def read_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def empty(value):
    return value is None or (isinstance(value, str) and not value.strip()) or (
        isinstance(value, (list, dict)) and len(value) == 0)


def type_ok(value, kind):
    if not kind:
        return True
    if isinstance(kind, list):
        return any(type_ok(value, item) for item in kind)
    return {
        "string": lambda v: isinstance(v, str),
        "text": lambda v: isinstance(v, str),
        "path": lambda v: isinstance(v, str),
        "array": lambda v: isinstance(v, list),
        "list": lambda v: isinstance(v, list),
        "object": lambda v: isinstance(v, dict),
        "dict": lambda v: isinstance(v, dict),
        "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "boolean": lambda v: isinstance(v, bool),
        "null": lambda v: v is None,
    }.get(kind, lambda v: True)(value)


def office_text(path):
    """用 stdlib 提取 DOCX/PPTX 文本以检查待确认标记。"""
    with zipfile.ZipFile(path) as archive:
        if path.lower().endswith(".docx"):
            names = ["word/document.xml"]
        else:
            names = sorted(name for name in archive.namelist()
                           if name.startswith("ppt/slides/slide") and name.endswith(".xml"))
        chunks = []
        for name in names:
            root = ET.fromstring(archive.read(name))
            chunks.extend(node.text or "" for node in root.iter()
                          if node.tag.endswith("}t"))
        return "\n".join(chunks)


def resolve_deliverable(output_dir, value):
    if not isinstance(value, dict):
        return None
    raw = value.get("path")
    if not isinstance(raw, str) or not raw.strip():
        return None
    candidates = [raw] if os.path.isabs(raw) else [
        os.path.join(output_dir, raw),
        os.path.join(os.path.dirname(output_dir), raw),
        os.path.join(output_dir, os.path.basename(raw)),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return os.path.abspath(path)
    return None


def coverage_map(value):
    if isinstance(value, list):
        return {row.get("element"): row for row in value if isinstance(row, dict) and row.get("element")}
    if isinstance(value, dict):
        return {key: (row if isinstance(row, dict) else {"status": row}) for key, row in value.items()}
    return {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", help="原始 case.json；用于精确核对 case_id 与 output_contract")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--output-contract", default="", help="无 --case 时的逗号分隔字段兜底")
    parser.add_argument("--ledger", help="evidence-ledger.json 路径（可选）")
    args = parser.parse_args()

    report = Report()
    out = os.path.abspath(args.output_dir)
    if not os.path.isdir(out):
        report.add(1, "输出目录存在", False, out)
        print(json.dumps({"checks": report.checks, "warnings": [], "all_pass": False}, ensure_ascii=False, indent=2))
        return 2
    report.add(1, "输出目录存在", True, out)

    case = None
    case_error = None
    if args.case:
        try:
            case = read_json(args.case)
            if not isinstance(case, dict):
                raise ValueError("case.json 根节点不是对象")
        except Exception as exc:
            case_error = str(exc)
    report.add(2, "case.json 可读取", case is not None if args.case else True,
               case_error or (args.case if args.case else "未提供；跳过输入一致性检查"))

    result_path = os.path.join(out, "result.json")
    result = None
    result_error = None
    if os.path.isfile(result_path):
        try:
            result = read_json(result_path)
            if not isinstance(result, dict):
                raise ValueError("result.json 根节点必须是对象")
        except Exception as exc:
            result_error = str(exc)
    else:
        result_error = "result.json 不存在"
    report.add(3, "result.json 为合法对象", isinstance(result, dict), result_error or result_path)

    result = result if isinstance(result, dict) else {}
    expected_case_id = None
    if case:
        expected_case_id = case.get("case_id") or case.get("caseId") or case.get("id")
    actual_case_id = result.get("case_id")
    case_ok = bool(actual_case_id) and (expected_case_id is None or actual_case_id == expected_case_id)
    report.add(4, "case_id 非空且与输入一致", case_ok,
               f"expected={expected_case_id!r}, actual={actual_case_id!r}")

    status = result.get("status")
    report.add(5, "status 取值合法", status in ("success", "partial", "failed"), repr(status))

    fields = []
    contract_warning = None
    if case is not None:
        raw = None
        for key in ("output_contract", "outputContract", "output-contract"):
            if key in case:
                raw = case[key]
                break
        fields, warnings = normalize_contract(raw)
        if raw is not None and not fields:
            contract_warning = "output_contract 存在但无法解析字段"
        elif raw is None:
            contract_warning = "case 未提供 output_contract"
    else:
        fields = [{"name": x.strip(), "required": True, "type": None}
                  for x in args.output_contract.split(",") if x.strip()]
        if not fields:
            contract_warning = "未提供合同字段；不做空转通过"
    missing, wrong_type, empty_required = [], [], []
    for field in fields:
        name = field["name"]
        # 本题要求原 output_contract 的所有字段都出现；required=false 只放宽非空要求。
        if name not in result:
            missing.append(name)
            continue
        value = result[name]
        if not type_ok(value, field.get("type")):
            wrong_type.append(name)
        if field.get("required", True) and empty(value):
            empty_required.append(name)
    contract_ok = bool(fields) and not missing and not wrong_type and not empty_required
    report.add(6, "output_contract 字段/类型/必填值", contract_ok,
               {"missing": missing, "wrong_type": wrong_type, "empty_required": empty_required,
                "warning": contract_warning, "field_count": len(fields)})

    deliverable_path = resolve_deliverable(out, result.get("deliverable"))
    manuscript = ""
    manuscript_error = None
    if deliverable_path:
        lower = deliverable_path.lower()
        is_editable = lower.endswith((".md", ".tex", ".txt", ".docx", ".pptx"))
        is_auxiliary = os.path.basename(lower) in ("readme.md", "license") or f"{os.sep}templates{os.sep}" in lower
        if is_editable and not is_auxiliary:
            if lower.endswith((".md", ".tex", ".txt")):
                manuscript = open(deliverable_path, "r", encoding="utf-8", errors="replace").read()
            else:
                try:
                    manuscript = office_text(deliverable_path)
                except Exception as exc:
                    manuscript_error = f"Office 正文文本提取失败: {exc}"
        else:
            manuscript_error = "deliverable 不是可编辑正文，或指向 README/模板"
    else:
        manuscript_error = "deliverable.path 未解析到真实文件"
    report.add(7, "可编辑成稿路径真实且非辅助文件", bool(manuscript.strip()),
               manuscript_error or deliverable_path)

    coverage = coverage_map(result.get("element_coverage"))
    coverage_errors = []
    for element in ELEMENTS:
        row = coverage.get(element)
        if not row:
            coverage_errors.append(f"{element}: absent")
            continue
        state = row.get("status")
        if state not in STATUSES:
            coverage_errors.append(f"{element}: invalid status {state!r}")
        if state == "not_applicable" and not str(row.get("reason", "")).strip():
            coverage_errors.append(f"{element}: N/A without reason")
    report.add(8, "六类要素状态完整", not coverage_errors, coverage_errors or "6/6")

    gaps = result.get("gaps")
    confirmations = result.get("confirmations")
    fsm = result.get("fact_source_map")
    gaps = gaps if isinstance(gaps, list) else []
    confirmations = confirmations if isinstance(confirmations, list) else []
    fsm = fsm if isinstance(fsm, list) else []
    gap_errors = [f"gaps[{i}] 缺 element/missing/impact/question" for i, row in enumerate(gaps)
                  if not isinstance(row, dict) or any(empty(row.get(k)) for k in ("element", "missing", "impact", "question"))]
    report.add(9, "缺口条目具体可回答", not gap_errors, gap_errors or f"{len(gaps)} 条")

    source_errors = []
    for i, row in enumerate(fsm):
        if not isinstance(row, dict):
            source_errors.append(f"fact_source_map[{i}] 非对象")
            continue
        confidence = row.get("confidence")
        if confidence not in ("verified", "unverified", "conflict"):
            source_errors.append(f"fact_source_map[{i}] confidence 非法")
        if confidence == "verified" and (empty(row.get("source")) or empty(row.get("quote"))):
            source_errors.append(f"fact_source_map[{i}] verified 但 source/quote 为空")
        if empty(row.get("fact")):
            source_errors.append(f"fact_source_map[{i}] fact 为空")
    report.add(10, "来源映射结构有效", bool(fsm) and not source_errors,
               source_errors or f"{len(fsm)} 条")

    marker_found = bool(MARKERS.search(manuscript))
    gap_sync = (not gaps and not confirmations and not marker_found) or ((gaps or confirmations) and marker_found)
    report.add(11, "正文待确认标记与 JSON 缺口同步", gap_sync,
               f"gaps={len(gaps)}, confirmations={len(confirmations)}, manuscript_marker={marker_found}")

    unresolved_states = [e for e in ELEMENTS if coverage.get(e, {}).get("status") in ("partial", "missing")]
    gap_elements = {row.get("element") for row in gaps if isinstance(row, dict)}
    unresolved_without_gaps = [e for e in unresolved_states if e not in gap_elements]
    status_consistent = (not (status == "success" and (gaps or confirmations or unresolved_states))
                         and not unresolved_without_gaps)
    report.add(12, "status/六类未决项与 gaps 一致", status_consistent,
               f"status={status}, unresolved={unresolved_states}, gaps={len(gaps)}, confirmations={len(confirmations)}, unresolved_without_gaps={unresolved_without_gaps}")

    changes = result.get("change_record")
    uncertainty = result.get("uncertainty")
    report.add(13, "修改记录与不确定性说明存在",
               isinstance(changes, list) and isinstance(uncertainty, str) and bool(uncertainty.strip()),
               f"change_record={len(changes) if isinstance(changes, list) else 'invalid'}, uncertainty={'present' if uncertainty else 'missing'}")

    if args.ledger:
        try:
            ledger = read_json(args.ledger)
            rows_are_objects = isinstance(ledger, list) and all(isinstance(row, dict) for row in ledger)
            ids = [row.get("evidence_id") for row in ledger] if rows_are_objects else []
            ledger_ok = (rows_are_objects and bool(ledger) and len(ids) == len(set(ids)) and all(ids))
            report.add(14, "证据台账可读且 ID 唯一", ledger_ok, f"records={len(ledger) if isinstance(ledger, list) else 'invalid'}")
            ledger_ids = set(ids)
            referenced = []
            referenced.extend(row.get("evidence_id") for row in fsm if isinstance(row, dict))
            referenced.extend(row.get("evidence_id") for row in (changes if isinstance(changes, list) else []) if isinstance(row, dict))
            for group in (gaps, confirmations):
                for row in group:
                    if isinstance(row, dict):
                        referenced.extend(row.get("evidence_ids") or [])
            referenced = [rid for rid in referenced if rid]
            orphan = sorted(set(rid for rid in referenced if rid not in ledger_ids))
            report.add(15, "所有证据 ID 引用可回溯到台账", not orphan, f"orphan_ids={orphan}, referenced={len(referenced)}")
        except Exception as exc:
            report.add(14, "证据台账可读且 ID 唯一", False, str(exc))

    evidence_path = os.path.join(out, "evidence.md")
    evidence_ok = os.path.isfile(evidence_path) and os.path.getsize(evidence_path) > 0
    report.add(16, "证据说明文件存在且非空", evidence_ok, evidence_path)

    # 数值反查只作 warning：章节编号、引用编号等不能机械判错。
    if manuscript and manuscript != "binary editable deliverable":
        known = json.dumps({"fact_source_map": fsm}, ensure_ascii=False)
        numbers = sorted(set(re.findall(r"(?<![A-Za-z_])\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", manuscript)))
        unmapped = [n for n in numbers if n not in known]
        if unmapped:
            report.warnings.append({"type": "numeric_reverse_review", "tokens": unmapped[:50],
                                    "note": "仅提示人工复核；章节号/引用号可能误报，不直接影响 all_pass。"})

    print(json.dumps({"checks": report.checks, "warnings": report.warnings,
                      "all_pass": report.all_pass,
                      "scope_note": "本脚本不证明科学语义或实验结果正确。"}, ensure_ascii=False, indent=2))
    return 0 if report.all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
