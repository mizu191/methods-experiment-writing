#!/usr/bin/env python3
"""配置/日志参数抽取与冲突检测（stdlib only）。

从 yaml/json/toml/ini 与 Python 脚本中抽取 "参数=值" 并记录来源(文件:行号)，
检测同名参数在不同文件中的取值冲突。不执行代码，只做文本级抽取。

用法:
    python extract_parameters.py <file> [<file> ...]

输出 (JSON):
    {"parameters": [{"name","value","source","raw"}], "conflicts": [{"name","entries":[...]}]}
"""
import os, sys, re, json, argparse

# 匹配 yaml/toml/ini/json 风格: key: value 或 key = value
KV_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_.\-]*)\s*[:=]\s*"
    r"(['\"]?[^#,\n]+?['\"]?)\s*(?:#.*)?$"
)
# 匹配 argparse 风格: --flag value / --flag=value
FLAG_RE = re.compile(r"--([A-Za-z0-9_\-]+)\s*(?:=|\s+)\s*([^\s,\]]+)")


def parse_file(path):
    out = []
    if not os.path.isfile(path):
        return out
    try:
        lines = open(path, "r", encoding="utf-8", errors="replace").read().splitlines()
    except OSError as e:
        return out
    for i, line in enumerate(lines, 1):
        line = line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = KV_RE.match(line)
        if m:
            name, value = m.group(1), m.group(2).strip().strip("'\"")
            # 跳过明显是嵌套对象头或列表头
            if value in ("", "{", "[", "}", "]"):
                continue
            out.append({"name": name, "value": value,
                        "source": f"{path}:{i}", "raw": line.strip()[:120]})
            continue
        for fm in FLAG_RE.finditer(line):
            out.append({"name": fm.group(1), "value": fm.group(2),
                        "source": f"{path}:{i}", "raw": line.strip()[:120]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()

    params = []
    for f in args.files:
        params.extend(parse_file(f))

    # 冲突检测: 同名参数、值不同
    by_name = {}
    for p in params:
        by_name.setdefault(p["name"], []).append(p)
    conflicts = []
    for name, entries in by_name.items():
        vals = {e["value"] for e in entries}
        if len(vals) > 1:
            conflicts.append({"name": name, "entries": entries})

    print(json.dumps({"parameters": params, "conflicts": conflicts},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
