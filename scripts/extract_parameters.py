#!/usr/bin/env python3
"""配置/代码/日志参数候选抽取与作用域感知分组（stdlib only）。

脚本只做文本/结构抽取，不执行实验代码。输出的是候选值；模型必须依据材料确认
scope、执行链和有效值，不能把 candidate_groups 直接当成最终事实。
"""
import argparse
import json
import os
import re
import sys

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None

ALIASES = {
    "lr": "learning_rate", "learning-rate": "learning_rate",
    "batch": "batch_size", "batch-size": "batch_size",
    "epoch": "epochs", "num_epochs": "epochs", "num-epochs": "epochs",
    "random_seed": "seed", "random-seed": "seed",
}
PRIORITY = {"default": 0, "paper": 1, "code": 1, "data_doc": 1,
            "config": 2, "cli": 3, "runtime_log": 4}
KV = re.compile(r"([A-Za-z_][A-Za-z0-9_.\-]*)\s*[:=]\s*([^\s,;#]+)")
FLAG = re.compile(r"(?<![A-Za-z0-9_])(--[A-Za-z][A-Za-z0-9_\-]*)(?:\s+|=)([^\s,;]+)")
ARG_START = re.compile(r"add_argument\s*\(\s*(['\"])(--?[A-Za-z0-9_\-]+)\1(.*?)\)", re.S)


def scalar(text):
    text = text.strip().rstrip(",")
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        text = text[1:-1]
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    if text.lower() in ("null", "none", "~"):
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text


def norm(name):
    leaf = name.split(".")[-1].lower().replace("_", "-")
    return ALIASES.get(leaf, ALIASES.get(leaf.replace("-", "_"), leaf.replace("-", "_")))


STAGE_ALIASES = {"training": "train", "train": "train", "evaluation": "eval", "eval": "eval",
                 "validation": "val", "val": "val", "test": "test"}


def scope_for(key, path):
    """保留嵌套作用域；对象路径优先于含混的文件名。"""
    parts = key.split(".") if key else []
    context = parts[:-1]
    name = os.path.basename(path).lower()
    if context and context[0].lower() in STAGE_ALIASES:
        base = STAGE_ALIASES[context[0].lower()]
        rest = context[1:]
        return ".".join([base] + rest) if rest else base
    for token, normalized in STAGE_ALIASES.items():
        if token in name:
            return ".".join([normalized] + context) if context else normalized
    return ".".join(context) if context else "main"


class Extractor:
    def __init__(self, max_candidates=300, max_lines=200000):
        self.candidates = []
        self.errors = []
        self.truncated_files = []
        self.max_candidates = max(0, max_candidates)
        self.max_lines = max_lines
        self.total_candidates = 0

    def add(self, name, value, path, origin, line=None, quote="", key=None):
        if not name or isinstance(value, (dict, list)):
            return
        self.total_candidates += 1
        if len(self.candidates) >= self.max_candidates:
            return
        key = key or name
        scope = scope_for(key, path)
        stage = scope.split(".")[0] if scope.split(".")[0] in set(STAGE_ALIASES.values()) else "unspecified"
        self.candidates.append({
            "id": f"P{self.total_candidates:04d}",
            "name": name,
            "normalized_name": norm(key),
            "key": key,
            "value": value,
            "scope": scope,
            "run": "unresolved",
            "stage": stage,
            "origin": origin,
            "source": f"{path}:{line}" if line else path,
            "line": line,
            "quote": (quote or f"{name}={value}")[:160],
        })

    def flatten(self, value, path, origin, prefix=""):
        if isinstance(value, dict):
            for key, child in value.items():
                self.flatten(child, path, origin, f"{prefix}.{key}" if prefix else str(key))
        elif isinstance(value, list):
            for index, child in enumerate(value[:50]):
                self.flatten(child, path, origin, f"{prefix}[{index}]")
        else:
            name = prefix.split(".")[-1].split("[")[0]
            self.add(name, value, path, origin, quote=f"{prefix}: {value}", key=prefix)

    def parse_yaml(self, text, path):
        stack = []
        for lineno, raw in enumerate(text.splitlines(), 1):
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            match = re.match(r"^(\s*)([A-Za-z_][A-Za-z0-9_.\-]*)\s*:\s*(.*?)\s*(?:#.*)?$", raw)
            if not match:
                continue
            indent, key, value = len(match.group(1).expandtabs(2)), match.group(2), match.group(3)
            while stack and stack[-1][0] >= indent:
                stack.pop()
            full = ".".join([item[1] for item in stack] + [key])
            if value in ("", "|", ">", "{}", "[]"):
                stack.append((indent, key))
                continue
            self.add(key, scalar(value), path, "config", lineno, raw.strip(), full)

    def parse_python(self, text, path):
        for match in ARG_START.finditer(text):
            flag, tail = match.group(2), match.group(3)
            default = re.search(r"\bdefault\s*=\s*([^,\n\)]+)", tail)
            if default:
                line = text.count("\n", 0, match.start()) + 1
                self.add(flag.lstrip("-"), scalar(default.group(1)), path, "default", line,
                         f"{flag} default={default.group(1).strip()}")
        for lineno, raw in enumerate(text.splitlines(), 1):
            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^#]+)$", raw.strip())
            if match and match.group(1).isupper():
                self.add(match.group(1), scalar(match.group(2)), path, "code", lineno, raw.strip())

    def parse_generic(self, lines, path, origin):
        for lineno, raw in enumerate(lines, 1):
            if lineno > self.max_lines:
                self.truncated_files.append({"path": path, "reason": f"max_lines={self.max_lines}"})
                break
            for match in KV.finditer(raw):
                self.add(match.group(1), scalar(match.group(2)), path, origin, lineno, raw.strip())
            if origin in ("cli", "runtime_log"):
                for match in FLAG.finditer(raw):
                    flag = match.group(1).lstrip("-")
                    scoped_key = flag
                    lowered = raw.lower()
                    for token in ("train", "eval", "val", "test"):
                        if re.search(rf"(?:^|[^a-z]){token}(?:[^a-z]|$)", lowered):
                            scoped_key = f"{token}.{flag}"
                            break
                    self.add(flag, scalar(match.group(2)), path,
                             "cli" if origin == "cli" else origin, lineno, raw.strip(), scoped_key)
            epoch = re.search(r"\bepoch\s+(\d+)\s*/\s*(\d+)", raw, re.I)
            if epoch:
                self.add("epochs", int(epoch.group(2)), path, origin, lineno, raw.strip(), "epochs")

    def parse_file(self, path):
        if not os.path.isfile(path):
            self.errors.append({"path": path, "error": "not_a_file"})
            return
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == ".json":
                with open(path, "r", encoding="utf-8") as handle:
                    self.flatten(json.load(handle), path, "config")
                return
            if ext == ".toml" and tomllib is not None:
                with open(path, "rb") as handle:
                    self.flatten(tomllib.load(handle), path, "config")
                return
            if ext in (".yaml", ".yml", ".py"):
                text = open(path, "r", encoding="utf-8", errors="replace").read()
            else:
                origin = "runtime_log" if ext in (".log", ".out", ".txt") else "config"
                if ext in (".sh", ".bash"):
                    origin = "cli"
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    self.parse_generic(handle, path, origin)
                return
        except Exception as exc:
            self.errors.append({"path": path, "error": str(exc)})
            return
        if ext in (".yaml", ".yml"):
            self.parse_yaml(text, path)
        elif ext == ".py":
            self.parse_python(text, path)


def group_candidates(candidates):
    groups = {}
    for row in candidates:
        key = (row["normalized_name"], row["scope"])
        groups.setdefault(key, []).append(row)
    out = []
    for (name, scope), rows in sorted(groups.items()):
        best_priority = max(PRIORITY.get(row["origin"], 1) for row in rows)
        winners = [row for row in rows if PRIORITY.get(row["origin"], 1) == best_priority]
        values = {json.dumps(row["value"], ensure_ascii=False, sort_keys=True) for row in winners}
        local_values = {}
        for row in winners:
            source_file = row["source"].rsplit(":", 1)[0] if row.get("line") else row["source"]
            local_key = (source_file, row.get("run"), row.get("stage"))
            local_values.setdefault(local_key, set()).add(json.dumps(row["value"], ensure_ascii=False, sort_keys=True))
        same_source_conflict = any(len(items) > 1 for items in local_values.values())
        out.append({
            "name": name,
            "scope": scope,
            "candidate_count": len(rows),
            "effective_candidate": winners[0] if len(values) == 1 else None,
            "same_scope_conflict": same_source_conflict,
            "candidate_disagreement": len(values) > 1 and not same_source_conflict,
            "run_alignment_required": len(local_values) > 1 and len(values) > 1,
            "candidates": rows,
            "note": "跨文件分歧须先对齐 run/stage/覆盖链；只有同一来源内无法解释的同级分歧才自动标冲突。",
        })
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    parser.add_argument("--max", type=int, default=300, help="候选记录输出上限")
    args = parser.parse_args()
    extractor = Extractor(max_candidates=args.max)
    for path in args.files:
        extractor.parse_file(path)
    groups = group_candidates(extractor.candidates)
    truncated = max(0, extractor.total_candidates - len(extractor.candidates))
    result = {
        "candidate_count": extractor.total_candidates,
        "candidates_emitted": len(extractor.candidates),
        "candidates_truncated": truncated,
        "candidate_groups": groups,
        "conflicts": [g for g in groups if g["same_scope_conflict"]],
        "candidate_disagreements": [g for g in groups if g["candidate_disagreement"]],
        "truncated_files": extractor.truncated_files,
        "errors": extractor.errors,
        "warning": "输出为候选值，不是最终有效值；跨文件分歧须先对齐 run/stage 与执行链。",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if extractor.errors and not extractor.candidates else 0


if __name__ == "__main__":
    sys.exit(main())
