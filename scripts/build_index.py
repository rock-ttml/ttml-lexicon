#!/usr/bin/env python3
"""重建 data/index.json 统计索引：各语言条数、总条数、贡献文件数。"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def scan(folder, prefix):
    out = []
    for p in sorted(folder.glob("*.json")):
        if p.name == "index.json":
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append({"lang": d["lang"], "name": d.get("name", d["lang"]),
                    "count": len(d.get("entries", [])), "file": f"{prefix}{p.name}"})
    return out


def main():
    words = scan(ROOT / "data", "data/")
    chars = scan(ROOT / "data" / "char", "data/char/")
    contrib = sorted((ROOT / "contrib").glob("*.json")) if (ROOT / "contrib").exists() else []
    index = {
        "generated": date.today().isoformat(),
        "tool": "https://rock-ttml.github.io/ttml-editor/",
        "stats": {
            "word_langs": len(words),
            "word_entries": sum(x["count"] for x in words),
            "char_langs": len(chars),
            "char_entries": sum(x["count"] for x in chars),
            "contrib_files": len(contrib),
        },
        "word_tables": words,
        "char_tables": chars,
    }
    (ROOT / "data" / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(index["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()
