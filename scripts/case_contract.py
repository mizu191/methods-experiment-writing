#!/usr/bin/env python3
"""解析 case 契约并可选地创建最早可交付骨架（stdlib only）。

用法：
  python case_contract.py /input/case.json
  python case_contract.py /input/case.json --output-dir /app/output --init

默认只读取并打印规范化契约；只有显式 --init 才写文件。已有文件不会被覆盖。
"""
import argparse
import json
import os
import sys

ELEMENTS = ["steps", "setup", "parameters", "data", "baseline", "repro"]


def load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("case.json 根节点必须是对象")
    return value


def field_from_item(name, spec, default_required=True):
    if isinstance(spec, dict):
        return {
            "name": name,
            "type": spec.get("type") or spec.get("kind"),
            "required": spec.get("required", default_required),
            "description": spec.get("description") or spec.get("desc") or spec.get("meaning") or "",
        }
    return {"name": name, "type": None, "required": default_required,
            "description": spec if isinstance(spec, str) else ""}


def normalize_contract(raw):
    """返回 (fields, warnings)；支持常见映射、列表和 JSON-Schema 风格。"""
    warnings = []
    if raw is None:
        return [], ["missing_output_contract"]
    if isinstance(raw, dict):
        required_names = set(raw.get("required", [])) if isinstance(raw.get("required"), list) else set()
        if isinstance(raw.get("properties"), dict):
            fields = []
            for name, spec in raw["properties"].items():
                row = field_from_item(name, spec, default_required=False)
                if name in required_names:
                    row["required"] = True
                fields.append(row)
            return fields, warnings
        if "fields" in raw:
            return normalize_contract(raw["fields"])
        return [field_from_item(str(name), spec) for name, spec in raw.items()], warnings
    if isinstance(raw, list):
        fields = []
        for item in raw:
            if isinstance(item, str):
                fields.append(field_from_item(item, ""))
            elif isinstance(item, dict):
                name = item.get("name") or item.get("key") or item.get("field") or item.get("id")
                if name:
                    fields.append(field_from_item(str(name), item))
                else:
                    warnings.append("contract_list_item_without_name")
            else:
                warnings.append("unsupported_contract_list_item")
        return fields, warnings
    warnings.append("unsupported_output_contract_shape")
    return [], warnings


def placeholder(field):
    kind = field.get("type")
    if kind in ("array", "list"):
        return []
    if kind in ("object", "dict", "map"):
        return {}
    if kind in ("number", "integer", "boolean"):
        return None
    return ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", help="case.json 路径")
    parser.add_argument("--output-dir")
    parser.add_argument("--init", action="store_true", help="创建最小 result.json/methods.md/ledger；不覆盖已有文件")
    args = parser.parse_args()

    try:
        case = load_json(args.case)
    except Exception as exc:
        print(json.dumps({"error": "case_read_failed", "detail": str(exc)}, ensure_ascii=False))
        return 2

    raw = None
    for key in ("output_contract", "outputContract", "output-contract"):
        if key in case:
            raw = case[key]
            break
    fields, warnings = normalize_contract(raw)
    case_id = case.get("case_id") or case.get("caseId") or case.get("id")
    summary = {
        "case_id": case_id,
        "output_contract_fields": fields,
        "materials": case.get("materials") or case.get("material_paths") or case.get("inputs") or [],
        "warnings": warnings,
    }

    if not case_id:
        summary["warnings"].append("missing_case_id")
    if args.init:
        if not args.output_dir:
            summary["error"] = "--init requires --output-dir"
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 2
        out = os.path.abspath(args.output_dir)
        os.makedirs(out, exist_ok=True)
        result = {
            "case_id": case_id,
            "status": "partial",
            "deliverable": {"path": os.path.join(out, "methods.md"), "format": "markdown"},
            "element_coverage": [{"element": e, "status": "missing", "reason": "尚未完成材料抽取"} for e in ELEMENTS],
            "fact_source_map": [],
            "change_record": [],
            "confirmations": [],
            "gaps": [],
            "uncertainty": "初始化骨架；材料抽取与正文撰写尚未完成。",
        }
        for field in fields:
            result.setdefault(field["name"], placeholder(field))
        created, existing = [], []
        payloads = {
            "result.json": json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            "methods.md": "# 方法与实验\n\n【待确认：尚未完成材料抽取与正文撰写】\n",
            "evidence-ledger.json": "[]\n",
        }
        for name, content in payloads.items():
            path = os.path.join(out, name)
            if os.path.exists(path):
                existing.append(path)
                continue
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            created.append(path)
        summary["initialized"] = {"output_dir": out, "created": created, "existing_not_overwritten": existing}

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if warnings and args.init else 0


if __name__ == "__main__":
    sys.exit(main())
