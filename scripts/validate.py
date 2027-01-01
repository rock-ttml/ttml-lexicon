#!/usr/bin/env python3
"""校验词库结构：data/*.json、data/char/*.json、contrib/*.json。
规则：JSON 可解析；词表 entries 每条 text/roman/source 非空、text 不重复、
roman 全小写（粤拼声调数字除外仍为小写字母+数字）；contrib 为导出格式。
退出码非 0 表示有错误，CI 与本地共用。"""
import json
import re
import unicodedata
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
    if "char" in path.parts and not str(d.get("source", "")).strip():
        errors.append(f"{path.relative_to(ROOT)}: 单字表缺文件级 source")
    if d.get("count") != len(entries):
        errors.append(f"{path.relative_to(ROOT)}: count={d.get('count')} 与 entries {len(entries)} 不一致")
    seen = set()
    seen_norm = {}
    for e in entries:
        text = str(e.get("text", "")).strip()
        roman = e.get("roman")
        if not text:
            errors.append(f"{path.relative_to(ROOT)}: 空 text")
            continue
        if text != unicodedata.normalize("NFC", text):
            errors.append(f"{path.relative_to(ROOT)}: {text} 非 NFC")
        if not re.search(r"[^\W\d_]", text, re.UNICODE):
            errors.append(f"{path.relative_to(ROOT)}: 垃圾词条 text 无字母 {text!r}")
        if re.search(r"\d$", text) and re.search(r"[^\W\d_]", re.sub(r"\d+$", "", text), re.UNICODE):
            errors.append(f"{path.relative_to(ROOT)}: 伪词条 text 带数字后缀 {text}")
        if text in seen:
            errors.append(f"{path.relative_to(ROOT)}: 重复词条 {text}")
        seen.add(text)
        nk = "".join(text.split()).lower()
        if nk in seen_norm and seen_norm[nk] != text:
            errors.append(f"{path.relative_to(ROOT)}: 归一化重复 {text} / {seen_norm[nk]}")
        seen_norm[nk] = text
        for gf in ("gloss", "translation", "meaning"):
            if gf in e and (not isinstance(e[gf], str) or not e[gf].strip()):
                errors.append(f"{path.relative_to(ROOT)}: {text} {gf} 为空/非字符串")
        if "char" not in path.parts and not str(e.get("source", "")).strip():
            errors.append(f"{path.relative_to(ROOT)}: {text} 缺 source")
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
            if (v.startswith("-") and not text.startswith("-")) or (v.endswith("-") and not text.endswith("-")):
                errors.append(f"{path.relative_to(ROOT)}: {text} roman 首尾连字符残留 {v}")
            if "’" in v or "ʼ" in v:
                errors.append(f"{path.relative_to(ROOT)}: {text} roman 弯引号未归一 {v}")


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
    for p in sorted((ROOT / "data" / "expressions").glob("*.json")):
        d=json.loads(p.read_text(encoding="utf-8"))
        if d.get("count")!=len(d.get("entries",[])): errors.append(f"{p.name}: count不一致")
        seen_expr=set()
        for e in d.get("entries",[]):
            if not e.get("text") or not e.get("kind") or not e.get("source"): errors.append(f"{p.name}: 表达式缺字段 {e}")
            k="".join(str(e.get("text","")).split()).casefold()
            if k in seen_expr: errors.append(f"{p.name}: 表达式重复 {e.get('text')}")
            seen_expr.add(k)
    contrib = ROOT / "contrib"
    if contrib.exists():
        for p in sorted(contrib.glob("*.json")):
            check_contrib(p)
    # index 一致性: count/sha256/覆盖缺口
    idxp = ROOT / "data" / "index.json"
    if idxp.exists():
        import hashlib
        idx = json.loads(idxp.read_text(encoding="utf-8"))
        for t in idx.get("word_tables", []) + idx.get("char_tables", []):
            fp = ROOT / t["file"]
            if not fp.exists():
                errors.append(f"index 指向不存在文件 {t['file']}"); continue
            if t.get("sha256") and hashlib.sha256(fp.read_bytes()).hexdigest()[:16] != t["sha256"]:
                errors.append(f"{t['file']}: sha256 与 index 不一致, 请跑 build_index.py")
            d = json.loads(fp.read_text(encoding="utf-8"))
            if t.get("count") != len(d.get("entries", [])):
                errors.append(f"{t['file']}: count 与 index 不一致")
    # badge-live-20261230 气泡实际数值一致性硬拦:两网页同源main,数据口径必须唯一
    try:
        idx = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
        rec = json.loads((ROOT / "data" / "meta" / "recent.json").read_text(encoding="utf-8"))
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        tmpl = (ROOT / "scripts" / "optimize_pages.py").read_text(encoding="utf-8")
        rc = idx.get("stats", {}).get("recent_count")
        # hourly-cumulative:今日累计=总数-昨日末总数(hourly.json基线),真实值不封顶
        _h = json.loads((ROOT / "data" / "meta" / "hourly.json").read_text(encoding="utf-8"))
        _total = idx.get("stats", {}).get("word_entries_dedup") or 0
        expect = max(0, _total - int(_h.get("baseline_total") or _total))
        if rc != expect:
            errors.append(f"recent_count={rc} 与小时累计口径 {expect} 不一致(总数={_total} 基线={_h.get('baseline_total')})")
        if not str(idx.get("generated_at", "")).startswith(str(idx.get("generated", ""))):
            errors.append(f"generated_at={idx.get('generated_at')} 与 generated={idx.get('generated')} 日期不一致")
        for name, text in (("index.html", page), ("scripts/optimize_pages.py", tmpl)):
            if "fmt(rec.entries.length)+' 条'" in text and "today_added??rec.entries.length" not in text:
                errors.append(f"{name}: 气泡仍用recent列表长度(500上限)冒充今日新增")
        if "badge-live-20261230" not in page or "badge-live-20261230" not in tmpl:
            errors.append("badge-live-20261230 标记缺失:页面/模板气泡单一数据源规则被回退")
        if "setInterval(poll,30000)" not in page:
            errors.append("index.html: 气泡30秒轮询实时更新缺失")
        # hourly-single-source-20270101 防回退:底注/气泡单一数据源 + 每小时工作流 + 入口文案
        if rec.get("today_added") != rc:
            errors.append(f"recent.today_added={rec.get('today_added')} 与 index.recent_count={rc} 不一致(单一数据源原子更新被回退)")
        for name, text in (("index.html", page), ("scripts/optimize_pages.py", tmpl)):
            if "today_added??" in text and "hourly-single-source-20270101" not in text:
                errors.append(f"{name}: 今日新增仍走 recent.today_added 第二数据源")
            if "hourly-single-source-20270101" not in text:
                errors.append(f"{name}: hourly-single-source-20270101 标记缺失(气泡/底注同口径被回退)")
        if "免" + "V" + "PN" in page:
            errors.append("index.html: 入口文案旧说法残留,应为大陆直连/大陆镜像")
        _hw = ROOT / ".github" / "workflows" / "hourly.yml"
        if not _hw.exists() or "cron:" not in _hw.read_text(encoding="utf-8"):
            errors.append(".github/workflows/hourly.yml 缺失或无 cron:每小时累计更新被回退")
    except Exception as e:
        errors.append(f"badge口径校验失败: {e}")
    if errors:
        print("\n".join(errors))
        print(f"校验失败：{len(errors)} 处")
        return 1
    print("词库结构校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
