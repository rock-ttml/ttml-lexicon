#!/usr/bin/env python3
"""翻译列简体中文化：英文 gloss -> 简体中文，英文原文存 gloss_en 可追溯。

定版（2026-12-29 用户）：国际语言（及所有语言）翻译列必须是简体中文，
不能显示英文释义。每日工作流在 backfill_gloss（self_upgrade 内）之后、
页面优化之前运行本脚本增量处理：
- 已有中文 gloss 不动；
- 非中文 gloss 先查缓存 data/meta/gloss-zh-cache.json（英文->简体中文），
  命中直接套用；未命中用 argostranslate 离线 en->zh 模型翻译（免费、
  无需付费 key），每轮限量 --limit 条防工作流超时，剩余下轮续翻；
- 翻译结果必须含汉字且经繁转简（zhconv，如可用）才写入 gloss，
  原英文存 gloss_en；翻不出中文的 gloss 清空（展示显示「—」，
  绝不拿英文或原文冒充翻译），英文仍存 gloss_en 待下轮重试。
"""
import argparse, json, re, sys
from datetime import date, datetime, timezone, timedelta
def today_cst(): return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "meta" / "gloss-zh-cache.json"
CJK = re.compile(r"[\u4e00-\u9fff]")

try:
    import zhconv
    def t2s(s):
        return zhconv.convert(s, "zh-cn")
except Exception:
    def t2s(s):
        return s


def load(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def is_zh(s):
    return bool(CJK.search(str(s or "")))


def make_translator():
    """argostranslate en->zh 离线模型；装不上返回 None（只套缓存）。"""
    try:
        import argostranslate.package
        import argostranslate.translate
        langs = argostranslate.translate.get_installed_languages()
        en = next((l for l in langs if l.code == "en"), None)
        zh = next((l for l in langs if l.code == "zh"), None)
        if en is None or zh is None:
            argostranslate.package.update_package_index()
            pkgs = argostranslate.package.get_available_packages()
            pkg = next((p for p in pkgs if p.from_code == "en" and p.to_code == "zh"), None)
            if pkg is None:
                print("argostranslate 无 en->zh 包，只套缓存")
                return None
            argostranslate.package.install_from_path(pkg.download())
            langs = argostranslate.translate.get_installed_languages()
            en = next(l for l in langs if l.code == "en")
            zh = next(l for l in langs if l.code == "zh")
        return en.get_translation(zh)
    except Exception as e:
        print(f"argostranslate 不可用，只套缓存: {e}")
        return None


# ---- 翻译样式自优化：模板句式 + 风格统一 + 低质复检（每日工作流自动跑）----
CASE_ZH = {"genitive":"属格","dative":"与格","accusative":"宾格","nominative":"主格",
 "locative":"方位格","instrumental":"工具格","vocative":"呼格","ablative":"夺格",
 "inessive":"内格","elative":"出格","illative":"入格","adessive":"外格","allative":"向格",
 "partitive":"部分格","essive":"样格","translative":"变格","comitative":"伴随格",
 "abessive":"缺格","ergative":"作格","absolutive":"通格","prepositional":"介词格"}
NUM_ZH = {"singular":"单数","plural":"复数"}
TEMPLATES = [
 (re.compile(r"^(genitive|dative|accusative|nominative|locative|instrumental|vocative|ablative|inessive|elative|illative|adessive|allative|partitive|essive|translative|comitative|abessive|ergative|absolutive|prepositional) (singular|plural) of (.+)$", re.I),
  lambda m: f"{m.group(3)} 的{CASE_ZH[m.group(1).lower()]}{NUM_ZH[m.group(2).lower()]}形式"),
 (re.compile(r"^(singular|plural) of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{NUM_ZH[m.group(1).lower()]}"),
 (re.compile(r"^(first|second|third)-person (singular|plural)(?: (present|past|future))?(?: tense)?(?: indicative| subjunctive| imperative)? of (.+)$", re.I),
  lambda m: f"{m.group(4)} 的{'第一' if m.group(1).lower()=='first' else '第二' if m.group(1).lower()=='second' else '第三'}人称{NUM_ZH[m.group(2).lower()]}形式"),
 (re.compile(r"^(past|present|future) (tense|participle) of (.+)$", re.I),
  lambda m: f"{m.group(3)} 的{'过去' if m.group(1).lower()=='past' else '现在' if m.group(1).lower()=='present' else '将来'}{'时' if m.group(2).lower()=='tense' else '分词'}"),
 (re.compile(r"^(?:da-)?infinitive of (.+)$", re.I), lambda m: f"{m.group(1)} 的不定式"),
 (re.compile(r"^alternative (form|spelling) of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{'异体' if m.group(1).lower()=='form' else '另一种拼写'}"),
 (re.compile(r"^(diminutive|augmentative) of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{'指小形式' if m.group(1).lower()=='diminutive' else '指大形式'}"),
 (re.compile(r"^(comparative|superlative)(?: form)? of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{'比较级' if m.group(1).lower()=='comparative' else '最高级'}"),
 (re.compile(r"^(feminine|masculine|neuter)(?: form)? of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{'阴性' if m.group(1).lower()=='feminine' else '阳性' if m.group(1).lower()=='masculine' else '中性'}形式"),
 (re.compile(r"^(definite|indefinite)(?: form)? of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的{'定指' if m.group(1).lower()=='definite' else '不定指'}形式"),
 (re.compile(r"^(initialism|abbreviation|acronym) of (.+)$", re.I),
  lambda m: f"{m.group(2)} 的缩写"),
 (re.compile(r"^a female given name.*$", re.I), lambda m: "女性名字"),
 (re.compile(r"^a male given name.*$", re.I), lambda m: "男性名字"),
 (re.compile(r"^a (?:female|male) surname.*$", re.I), lambda m: "姓氏"),
 (re.compile(r"^a surname.*$", re.I), lambda m: "姓氏"),
 (re.compile(r"^(?:obsolete|archaic) form of (.+)$", re.I), lambda m: f"{m.group(1)} 的旧形式"),
 (re.compile(r"^misspelling of (.+)$", re.I), lambda m: f"{m.group(1)} 的误拼"),
]
def template_zh(en):
    en = str(en or "").strip().rstrip(".")
    for pat, fn in TEMPLATES:
        m = pat.match(en)
        if m:
            return style_zh(fn(m))
    return ""

# 翻译样式总纲(2026-12-29):歌词化、口语化、精英化——像歌词能唱的中文,
# 简洁有画面感顺口;日常口语词优先不用生硬书面/机翻腔;用词讲究唯美准确
# 不粗糙不堆砌。词典释义短而准,情感意象类往歌词感靠;模板语法说明保持
# 清楚简洁不硬套歌词腔。普通话表达式词库(唯美现代诗等)作口语化用词
# 参考:表达式里已有的说法优先沿用,保证全库口语化一致。
STIFF = [("进行", ""), ("被称之为", "叫"), ("被称作", "叫"), ("称之为", "叫"),
         ("指的是", "指"), ("所指的", ""), ("一种类型的", "一种"), ("类型的", "的"),
         ("的性质", ""), ("的动作", ""), ("的状态", ""), ("地进行", "地"),
         ("非常地", "很"), ("极其地", "极"), ("人们", "人"), ("之物", "的东西"),
         ("之时", "时"), ("之处", "处"), ("之中", "中"), ("之上", "上"),
         ("之下", "下"), ("之于", "对"), ("亦", "也"), ("乃", "是"),
         ("等离子体", ""), ("的智商", ""), ("初创主义", "缩写")]
def lyric_polish(zh):
    s = str(zh or "")
    for a, b in STIFF:
        if a in s:
            s = s.replace(a, b)
    return s.strip(" ，、；")

def style_zh(zh):
    """词典式短释义风格统一+歌词化口语化精英化：标点/分隔符/空白/重复段/去机翻腔。"""
    s = lyric_polish(t2s(str(zh or "").strip()))
    s = s.replace(";", "；").replace(",", "，")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([；，、：])\s*", r"\1", s)
    s = s.strip(" 。.；;，,、")
    # 去重复段（机翻常见：展览、展览、展览）
    parts = re.split(r"([；、，])", s)
    seen = set(); out = []
    for i in range(0, len(parts), 2):
        seg = parts[i].strip()
        sep = parts[i+1] if i + 1 < len(parts) else ""
        if seg and seg not in seen:
            seen.add(seg); out.append(seg + sep)
    s = "".join(out).strip("；、，")
    # 整串重复（沟通沟通 / 组织组织）
    if len(s) >= 4 and len(s) % 2 == 0 and s[:len(s)//2] == s[len(s)//2:]:
        s = s[:len(s)//2]
    return s

def low_quality(zh, en=""):
    zh = str(zh or "").strip()
    if not zh or not is_zh(zh):
        return True
    if len(zh) > 80:
        return True
    latin = len(re.findall(r"[A-Za-z]", zh))
    if latin > 12 and latin > len(zh) * 0.5:
        return True
    if re.search(r"([\u4e00-\u9fff]{1,3})\1\1\1", zh):
        return True
    if t2s(zh) != zh:
        return True
    if any(a in zh for a, _ in STIFF[:12]):  # 机翻腔/生硬书面腔
        return True
    return False

def coverage(files):
    rows = []
    for p, d in files:
        es = d.get("entries", [])
        if not es:
            continue
        zh = sum(1 for e in es if is_zh(e.get("gloss")))
        en = sum(1 for e in es if str(e.get("gloss") or "").strip() and not is_zh(e.get("gloss")))
        rows.append((d.get("lang"), d.get("name", d.get("lang")), len(es), zh, en, len(es) - zh - en))
    return rows

def write_log(stats, rows):
    day = today_cst()
    low = sorted(rows, key=lambda r: (r[3] / r[2] if r[2] else 1))[:8]
    sec = (f"\n## {day} · 翻译进化：新翻 {stats['translated']} · 模板 {stats['templated']} · "
           f"样式优化 {stats['styled']} · 低质重翻 {stats['retranslated']} · 套用 {stats['applied']}\n\n"
           f"翻译覆盖最低：{'、'.join(f'{r[1]} {r[3]}/{r[2]}' for r in low)}\n")
    logdir = ROOT / "logs" / "fetch"
    logdir.mkdir(parents=True, exist_ok=True)
    for name in (f"{day}.md", "latest.md"):
        p = logdir / name
        if p.exists():
            txt = p.read_text(encoding="utf-8")
            if "翻译进化：" not in txt.split("## ")[-1]:
                p.write_text(txt.rstrip() + "\n" + sec, encoding="utf-8")
    print(sec.strip())

def collect():
    """返回 (文件列表, 待翻英文去重列表)。"""
    files = []
    todo = []
    seen = set()
    for p in sorted((ROOT / "data").glob("*.json")):
        if p.name == "index.json":
            continue
        d = load(p, {})
        files.append((p, d))
        for e in d.get("entries", []):
            g = str(e.get("gloss") or "").strip()
            if not g:
                g = str(e.get("gloss_en") or "").strip()
            if g and not is_zh(g) and g not in seen:
                seen.add(g)
                todo.append(g)
    return files, todo


def apply(files, cache):
    """把缓存里的中文套到条目：gloss=中文，gloss_en=原英文。返回改动条数。"""
    changed = 0
    for p, d in files:
        n = 0
        for e in d.get("entries", []):
            g = str(e.get("gloss") or "").strip() or str(e.get("gloss_en") or "").strip()
            if not g or is_zh(g):
                continue
            zh = cache.get(g)
            if zh and is_zh(zh):
                e["gloss_en"] = g
                e["gloss"] = t2s(zh)
                n += 1
            elif zh == "":
                # 已确认翻不出：清空 gloss 展示「—」，英文留 gloss_en 待重试
                e["gloss_en"] = g
                e.pop("gloss", None)  # 空 gloss 删字段，validate 不收空字符串
                n += 1
        if n:
            d["count"] = len(d.get("entries", []))
            save(p, d)
            changed += n
    # meta 展示条目同步中文 gloss
    lookup = {}
    for p, d in files:
        for e in d.get("entries", []):
            if is_zh(e.get("gloss")):
                lookup[(d.get("lang"), e.get("text"))] = e["gloss"]
    for name in ("recent.json", "changes.json"):
        p = ROOT / "data" / "meta" / name
        if not p.exists():
            continue
        d = load(p, {})
        n = 0
        for key in ("entries", "pruned", "resolved"):
            for e in d.get(key) or []:
                g = str(e.get("gloss") or "").strip()
                zh = lookup.get((e.get("lang"), e.get("text")))
                if zh and g != zh:
                    if g and not is_zh(g):
                        e["gloss_en"] = g
                    e["gloss"] = zh
                    n += 1
                elif g and not is_zh(g) and cache.get(g) and is_zh(cache[g]):
                    e["gloss_en"] = g
                    e["gloss"] = t2s(cache[g])
                    n += 1
        if n:
            save(p, d)
            changed += n
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=3000, help="每轮最多新翻条数")
    ap.add_argument("--cache-only", action="store_true", help="只套缓存不翻译")
    a = ap.parse_args()
    cache = load(CACHE, {})
    files, todo = collect()
    stats = {"translated": 0, "templated": 0, "styled": 0, "retranslated": 0, "applied": 0}
    # 1) 模板句式优先（覆盖缓存里的机翻版，术语全库一致靠缓存）
    for g in todo:
        tz = template_zh(g)
        if tz and cache.get(g) != tz:
            cache[g] = tz; stats["templated"] += 1
    # 2) 缓存样式统一
    for g, zh in list(cache.items()):
        if zh:
            sz = style_zh(zh)
            if sz != zh:
                cache[g] = sz; stats["styled"] += 1
    new = [g for g in todo if g not in cache]
    print(f"非中文 gloss 去重 {len(todo)}，缓存已有 {len(todo) - len(new)}，待新翻 {len(new)}")
    # 3) 增量翻译 + 低质复检重翻（限量防超时）
    tr = None
    if not a.cache_only:
        need = new[:a.limit]
        lowq = [g for g, zh in cache.items() if g in set(todo) and low_quality(zh, g) and not template_zh(g)]
        if need or lowq:
            tr = make_translator()
        if tr is not None:
            for g in need:
                try:
                    zh = style_zh(str(tr.translate(g) or ""))
                except Exception:
                    zh = ""
                cache[g] = zh if is_zh(zh) else ""
                stats["translated"] += 1
            for g in lowq[:max(0, a.limit // 3)]:
                try:
                    zh = style_zh(str(tr.translate(g) or ""))
                except Exception:
                    zh = ""
                if is_zh(zh) and not low_quality(zh, g):
                    cache[g] = zh; stats["retranslated"] += 1
    save(CACHE, cache)
    print(f"本轮新翻 {stats['translated']} 模板 {stats['templated']} 样式 {stats['styled']} "
          f"低质重翻 {stats['retranslated']}，缓存共 {len(cache)}")
    stats["applied"] = apply(files, cache)
    files2, todo2 = collect()
    rows = coverage(files2)
    print(f"套用改动 {stats['applied']} 条；剩余非中文 gloss 去重 {len(todo2)}")
    for r in sorted(rows, key=lambda r: (r[3] / r[2] if r[2] else 1))[:10]:
        print(f"覆盖低 {r[1]}({r[0]}): 中文 {r[3]}/{r[2]} 英文 {r[4]} 空 {r[5]}")
    try:
        write_log(stats, rows)
    except Exception as e:
        print(f"进化日志写入跳过: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
