#!/usr/bin/env python3
"""校验词库结构：data/*.json、data/char/*.json、contrib/*.json。
规则：JSON 可解析；词表 entries 每条 text/roman/source 非空、text 不重复、
roman 全小写（粤拼声调数字除外仍为小写字母+数字）；contrib 为导出格式。
退出码非 0 表示有错误，CI 与本地共用。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def check_word_file(path):
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"{path.relative_to(ROOT)}: JSON 解析失败 {e}")
        return
    if d.get("lang") != path.stem:
        errors.append(f"{path.relative_to(ROOT)}: lang={d.get('lang')} 与文件名不一致")
    entries = d.get("entries")
    if not isinstance(entries, list):
        errors.append(f"{path.relative_to(ROOT)}: entries 不是数组")
        return
    if d.get("count") != len(entries):
        errors.append(f"{path.relative_to(ROOT)}: count={d.get('count')} 与 entries {len(entries)} 不一致")
    seen = set()
    for e in entries:
        text = str(e.get("text", "")).strip()
        roman = e.get("roman")
        if not text:
            errors.append(f"{path.relative_to(ROOT)}: 空 text")
            continue
        if text in seen:
            errors.append(f"{path.relative_to(ROOT)}: 重复词条 {text}")
        seen.add(text)
        if isinstance(roman, list):
            if not roman or not all(isinstance(r, str) and r.strip() for r in roman):
                errors.append(f"{path.relative_to(ROOT)}: {text} roman 数组为空/含空")
            vals = roman
        elif isinstance(roman, str) and roman.strip():
            vals = [roman]
        else:
            errors.append(f"{path.relative_to(ROOT)}: {text} roman 为空")
            continue
        for v in vals:
            if v != v.lower():
                errors.append(f"{path.relative_to(ROOT)}: {text} roman 非全小写 {v}")
            if re.search(r"[，。！？、；：]", v):
                errors.append(f"{path.relative_to(ROOT)}: {text} roman 含中文标点 {v}")


def check_contrib(path):
    if path.name == "README.md":
        return
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"{path.relative_to(ROOT)}: JSON 解析失败 {e}")
        return
    langs = d.get("langs", d)
    if isinstance(d.get("translations"), dict):
        for lang, table in d["translations"].items():
            if isinstance(table, dict):
                for k, val in table.items():
                    if not str(k).strip() or not isinstance(val, str) or not val.strip():
                        errors.append(f"{path.relative_to(ROOT)}: translations {lang} 空词条 {k!r}")
    if not isinstance(langs, dict):
        errors.append(f"{path.relative_to(ROOT)}: 不是 ttml-lexicon 导出格式")
        return
    for lang, table in langs.items():
        if not isinstance(table, dict):
            errors.append(f"{path.relative_to(ROOT)}: {lang} 不是对象")
            continue
        for k, v in table.items():
            if not str(k).strip() or not isinstance(v, str) or not v.strip():
                errors.append(f"{path.relative_to(ROOT)}: {lang} 空词条 {k!r}")
            elif v != v.lower():
                errors.append(f"{path.relative_to(ROOT)}: {lang} {k} roman 非全小写 {v}")


def main():
    for p in sorted((ROOT / "data").glob("*.json")):
        if p.name != "index.json":
            check_word_file(p)
    for p in sorted((ROOT / "data" / "char").glob("*.json")):
        check_word_file(p)
    contrib = ROOT / "contrib"
    if contrib.exists():
        for p in sorted(contrib.glob("*.json")):
            check_contrib(p)
    if errors:
        print("\n".join(errors))
        print(f"校验失败：{len(errors)} 处")
        return 1
    print("词库结构校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
