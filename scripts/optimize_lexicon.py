#!/usr/bin/env python3
"""词库全面优化：质量清理、规范化、去重、冲突登记（幂等，可每日复跑）。

做四件事，只动能确证的问题，不编造读音、不静默覆盖分歧：
1. 规范化：text/roman 做 NFC、去首尾空白、合并连续空格、roman 全小写、
   弯引号归一为直引号；roman 首尾连字符在原文没有时去掉（如阿语 al- -> al，
   但 -iste/-kun 这类词缀条目原文带连字符，保留）。
2. 清垃圾：text 无任何字母（纯标点/符号）、text 带数字后缀的伪词条
   （如日语「今2」，歌词里永远匹配不到）、roman 无字母——直接删除并计数。
3. 去重：同表内按 NFKC+大小写+去空格归一化判重，保留来源优先级高的一条
   （人工/种子/工具 > 方言词 > CC 词典 > 维基词典 > 单字转入 > AI/贡献），
   被去掉的逐条记进 data/meta/conflicts.json 的 dedup 明细。
4. 冲突登记：词表与单字表同字不同读音不删任何一方——方言多为口语读
   （词表）vs 文读（单字表）、粤语多为多音字，两边都可能是对的；
   工具取词表优先、单字表兜底。全部登记分类计数+样例，供人工核对，
   不再只报一个总数。

由 self_upgrade.py 与 optimize_pages.py 在每日工作流中自动调用，
也可单独跑：python3 scripts/optimize_lexicon.py [--check]
--check 只报告不写文件。
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 来源优先级：数字越大越优先保留
def source_rank(src):
    s = str(src or "")
    if s in ("manual", "seed") or s.startswith("tool-"):
        return 60
    if s == "dialect-words":
        return 50
    if s.startswith("cc-") or s.startswith("musicbrainz"):
        return 40
    if s.startswith("wiktionary"):
        return 30
    if s.startswith("char-table"):
        return 20
    if s in ("ai", "contrib", "ai-seed"):
        return 10
    return 25 if s else 0

LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
DIGIT_SUFFIX = re.compile(r"\d+$")

def clean_text(t):
    t = unicodedata.normalize("NFC", str(t or ""))
    return re.sub(r"\s+", " ", t).strip()

def clean_roman(v, text):
    v = unicodedata.normalize("NFC", str(v or ""))
    v = v.replace("’", "'").replace("ʼ", "'").replace("‘", "'")
    v = re.sub(r"\s+", " ", v).strip().lower()
    # roman 首尾连字符：原文不是词缀条目时是抓取残留，去掉
    if not text.startswith("-"):
        v = v.lstrip("-")
    if not text.endswith("-"):
        v = v.rstrip("-")
    return v.strip()

def junk_reason(text, roman_str):
    if not text or not LETTER.search(text):
        return "text无字母(纯标点/符号)"
    if DIGIT_SUFFIX.search(text) and LETTER.search(DIGIT_SUFFIX.sub("", text)):
        return "text带数字后缀伪词条"
    if not roman_str or (not LETTER.search(roman_str) and roman_str != "'"):
        # ъ/ь/ע/ع 等字母音译就是 '(喉塞/软音符),合法不算垃圾
        return "roman无字母"
    return None

def norm_key(text):
    # 用 lower 不用 casefold:希腊语词尾 ς 与 σ 是不同字形,casefold 会误判重复
    return "".join(unicodedata.normalize("NFKC", text).split()).lower()

def optimize_file(path, check, report):
    d = json.loads(path.read_text(encoding="utf-8"))
    entries = d.get("entries", [])
    kept = {}   # norm_key -> entry
    order = []
    changed = False
    for e in entries:
        e = dict(e)
        text = clean_text(e.get("text", ""))
        roman = e.get("roman", "")
        if isinstance(roman, list):
            roman = [clean_roman(r, text) for r in roman]
            roman = [r for r in roman if r]
            roman_str = " ".join(roman)
        else:
            roman = clean_roman(roman, text)
            roman_str = roman
        for gf in ("gloss", "translation", "meaning"):
            if gf in e:
                gv = clean_text(e[gf])[:160]
                if gv != e[gf]: e[gf] = gv; changed = True
                if not gv: del e[gf]
        if text != e.get("text") or roman != e.get("roman"):
            changed = True
            report["normalized"] += 1
        e["text"], e["roman"] = text, roman
        reason = junk_reason(text, roman_str)
        if reason:
            changed = True
            report["junk_removed"] += 1
            if len(report["junk_samples"]) < 50:
                report["junk_samples"].append(
                    {"file": str(path.relative_to(ROOT)), "text": text,
                     "roman": roman_str, "reason": reason})
            continue
        k = norm_key(text)
        if k in kept:
            changed = True
            old = kept[k]
            # 保留来源优先级高者；同级保留先到者（已有读音不被后到覆盖）
            if source_rank(e.get("source")) > source_rank(old.get("source")):
                keep, drop = e, old
                kept[k] = e
                order[order.index(old)] = e
            else:
                keep, drop = old, e
            report["dedup_removed"] += 1
            if len(report["dedup_samples"]) < 100:
                report["dedup_samples"].append(
                    {"file": str(path.relative_to(ROOT)), "text": keep["text"],
                     "kept_roman": keep["roman"] if isinstance(keep["roman"], str) else " ".join(keep["roman"]),
                     "kept_source": keep.get("source", ""),
                     "dropped_text": drop["text"],
                     "dropped_roman": drop["roman"] if isinstance(drop["roman"], str) else " ".join(drop["roman"]),
                     "dropped_source": drop.get("source", "")})
            continue
        kept[k] = e
        order.append(e)
    if changed and not check:
        d["entries"] = order
        d["count"] = len(order)
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return changed

DIALECTS = {"yue", "nan", "hak", "wuu", "suzhou", "shanghai", "shaoxing",
            "yuebai", "manjiang", "sichuan", "hsn", "gan", "cjy", "dongbei"}

def conflict_registry():
    """词表 vs 单字表同字异读：分类登记，不删数据。"""
    def norm(r):
        return " ".join(r) if isinstance(r, list) else str(r)
    wmap = {}
    for p in sorted((ROOT / "data").glob("*.json")):
        if p.name == "index.json":
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for e in d["entries"]:
            wmap[(d["lang"], e["text"])] = (norm(e["roman"]), e.get("source", ""))
    by_lang = {}
    by_kind = {}
    samples = []
    total = 0
    # 普通话单字读音(去声调),用于识别方言词表混入普通话拼音
    import unicodedata
    def strip_tone(x):
        x = unicodedata.normalize("NFD", x)
        return "".join(c for c in x if not unicodedata.combining(c)).replace("ü", "u").lower()
    zh_map = {}
    zp = ROOT / "data" / "char" / "zh.json"
    if zp.exists():
        for e in json.loads(zp.read_text(encoding="utf-8"))["entries"]:
            zh_map[e["text"]] = strip_tone(norm(e["roman"]))
    for p in sorted((ROOT / "data" / "char").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for e in d["entries"]:
            w = wmap.get((d["lang"], e["text"]))
            if w and w[0] != norm(e["roman"]):
                total += 1
                by_lang[d["lang"]] = by_lang.get(d["lang"], 0) + 1
                if d["lang"] == "yue":
                    kind = "合法多音(粤语,按词取词表)"
                elif zh_map.get(e["text"]) and strip_tone(w[0]) == zh_map[e["text"]]:
                    kind = "疑似普通话读音混入方言词表(单字表优先,待核)"
                elif d["lang"] in DIALECTS:
                    kind = "文白/口语异读(两读皆可,词表优先)"
                else:
                    kind = "同字异读(词表优先)"
                by_kind[kind] = by_kind.get(kind, 0) + 1
                if len(samples) < 200:
                    samples.append({"lang": d["lang"], "text": e["text"],
                                    "word_roman": w[0], "word_source": w[1],
                                    "char_roman": norm(e["roman"]), "kind": kind})
    return total, by_lang, samples, by_kind

def main(check=False):
    report = {"normalized": 0, "junk_removed": 0, "junk_samples": [],
              "dedup_removed": 0, "dedup_samples": [], "files_changed": 0}
    files = [p for p in sorted((ROOT / "data").glob("*.json")) if p.name != "index.json"]
    files += sorted((ROOT / "data" / "char").glob("*.json"))
    for p in files:
        if optimize_file(p, check, report):
            report["files_changed"] += 1
    # 表达式：归一化去重
    for p in sorted((ROOT / "data" / "expressions").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        seen, out, changed = {}, [], False
        for e in d.get("entries", []):
            t = clean_text(e.get("text", ""))
            if t != e.get("text"):
                e = dict(e); e["text"] = t; changed = True; report["normalized"] += 1
            k = norm_key(t)
            if k in seen:
                changed = True; report["dedup_removed"] += 1; continue
            seen[k] = e; out.append(e)
        if changed:
            report["files_changed"] += 1
            if not check:
                d["entries"] = out; d["count"] = len(out)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    total, by_lang, samples, by_kind = conflict_registry()
    report["word_char_conflicts"] = total
    report["conflicts_by_lang"] = by_lang
    report["conflicts_by_kind"] = by_kind
    if not check:
        meta = ROOT / "data" / "meta"; meta.mkdir(exist_ok=True)
        day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
        (meta / "conflicts.json").write_text(json.dumps({
            "updated": day,
            "note": "词表/单字表同字异读登记:不删数据,工具取词表读音优先、单字表兜底;"
                    "方言多为口语读vs文读、粤语多为多音字,两边都可能是对的,供人工核对。",
            "word_char_conflicts": total, "by_lang": by_lang, "by_kind": by_kind, "samples": samples,
            "dedup_removed": report["dedup_removed"], "dedup_samples": report["dedup_samples"],
            "junk_removed": report["junk_removed"], "junk_samples": report["junk_samples"],
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if not k.endswith("samples")},
                     ensure_ascii=False))
    return report

if __name__ == "__main__":
    main(check="--check" in sys.argv)
