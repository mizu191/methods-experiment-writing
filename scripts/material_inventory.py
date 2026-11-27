#!/usr/bin/env python3
"""材料清点（stdlib only）: 扫描材料目录，输出结构化清单与缺失提示。

用法:
    python material_inventory.py <dir_or_file> [<dir_or_file> ...] [--expected f1,f2,...]

输出 (JSON, 写到 stdout):
    {"materials": [{"path","size_bytes","ext","kind"}], "missing": [...], "summary": {...}}
kind 分类: code / config / log / data / paper / other
无第三方依赖；材料缺失时仍输出 partial 结果而非崩溃。
"""
import os, sys, json, argparse
from collections import Counter

EXT_KIND = {
    ".py": "code", ".sh": "code", ".ipynb": "code", ".c": "code", ".cpp": "code",
    ".yaml": "config", ".yml": "config", ".json": "config", ".toml": "config",
    ".cfg": "config", ".ini": "config",
    ".log": "log", ".txt": "log", ".out": "log",
    ".csv": "data", ".tsv": "data", ".npy": "data", ".npz": "data",
    ".pdf": "paper", ".tex": "paper", ".md": "paper", ".docx": "paper",
}


def classify(path):
    ext = os.path.splitext(path)[1].lower()
    return EXT_KIND.get(ext, "other")


def walk(root):
    out = []
    if os.path.isfile(root):
        st = os.stat(root)
        out.append({"path": root, "size_bytes": st.st_size,
                    "ext": os.path.splitext(root)[1].lower(), "kind": classify(root)})
    elif os.path.isdir(root):
        for dirpath, _dirs, files in os.walk(root):
            for f in sorted(files):
                p = os.path.join(dirpath, f)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                out.append({"path": p, "size_bytes": st.st_size,
                            "ext": os.path.splitext(f)[1].lower(), "kind": classify(f)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--expected", default="")
    args = ap.parse_args()

    materials = []
    for p in args.paths:
        if os.path.exists(p):
            materials.extend(walk(p))
        else:
            materials.append({"path": p, "size_bytes": None, "ext": None,
                              "kind": "missing"})

    expected = [e.strip() for e in args.expected.split(",") if e.strip()]
    present_paths = {m["path"] for m in materials}
    missing = [e for e in expected if not any(e in pp for pp in present_paths)]

    kinds = Counter(m["kind"] for m in materials if m.get("kind") != "missing")
    result = {
        "materials": materials,
        "missing": missing,
        "summary": {
            "total_files": sum(1 for m in materials if m.get("kind") != "missing"),
            "missing_paths": sum(1 for m in materials if m.get("kind") == "missing"),
            "kinds": dict(kinds),
            "total_bytes": sum(m.get("size_bytes") or 0 for m in materials),
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
