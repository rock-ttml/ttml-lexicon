#!/usr/bin/env python3
"""每日大批量合规扩充（像粤语一次扩 9000 条那样，每天轮转语言进行）。

与 fetch_sources.py 的分工：
- fetch_sources.py：广度抓包，每天 12 种语言 × 最多 150 条（kaikki 小段）。
- expand_daily.py：深度大扩，每天 3 种语言 × 最多 3000 条（合计 ≤9000），
  用各语言的批量合规源整表推进，单表封顶 12000 条（防工具端拉取过大）。

批量源（全部合规、逐条 source 标注、只增不覆盖、冲突保留已有读音）：
- 粤语 yue：scripts/expand_yue.py（CC-Canto + CC-CEDICT 粤语读音，CC BY-SA 3.0），
  候选池 19.6 万条，每天续扩直到封顶。
- 普通话 zh：CC-CEDICT（CC BY-SA 4.0，mdbg.net 分发），拼音转声调符号，
  繁简都收、2 字词优先。
- 方言/日语等有单字表的语言：单字表（汉字音典 MIT 等）转入词表条目
  （工具只拉词表，单字不进词表就用不上；与粤语单字转词条同理），
  常用字（GB2312 可编码）优先。
- 其余语言：维基词典 kaikki.org（CC BY-SA 4.0）大段顺序推进——
  每语言记住已读偏移（data/meta/expand-state.json），每天读 24MB 一段，
  不再随机跳段重复扫；查 robots、明确 UA、间隔 ≥2 秒、不整包下载。
  拉丁文字语言去音符即转写；专有名词/词缀等低价值词性跳过。
- 无公开批量源的语言（苗语/古苗语/蛮讲话等）跳过，靠贡献 + AI 补读进化。

轮转：歌词库语言优先，其次缺口语言、薄表（<500）、有单字表的方言、其余清单；
游标存 expand-state.json，每天推进，封顶/源耗尽的语言自动跳过。
新增样例进 data/meta/recent.json，日志追加 logs/fetch/当日.md。
"""
import argparse, io, json, re, subprocess, sys, time, unicodedata
import urllib.parse, urllib.request, zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_sources import LANGS, UA, deaccent, robots_ok, write_log, colloquial_score, FORM_OF  # noqa: E402

CAP = 12000            # 单表封顶（与粤语抓包优先口径一致，防工具端过大）
PER_LANG = 3000        # 每语言每天最多新增
DAILY_TOTAL = 9000     # 每天合计上限（像粤语一次 9000）
LANGS_PER_DAY = 6  # 所有语言自动学习进化：每日6种深扩+12种广度抓包
CHUNK = 24_000_000     # kaikki 每段 24MB（广度抓包是 4MB）
STATE = ROOT / "data" / "meta" / "expand-state.json"
# 拉丁文字为主、注音价值低的语言不占大扩名额（广度抓包仍覆盖）
SKIP_BULK = set()  # en/es 已建表,同样每日进化
NAMES = {k: v[1] for k, v in LANGS.items()}
NAMES.update({"wuu": "吴语", "manjiang": "蛮讲话（温州泰顺）", "sichuan": "四川话",
              "dongbei": "东北话", "gan": "赣语", "hsn": "湘语", "cjy": "晋语",
              "hmn": "苗语", "gumiao": "古苗语", "nan": "闽南语", "hak": "客家话"})


def load_json(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def word_path(lang):
    return ROOT / "data" / f"{lang}.json"


def load_word(lang):
    p = word_path(lang)
    if p.exists():
        return load_json(p, {"lang": lang, "name": NAMES.get(lang, lang), "count": 0, "entries": []})
    return {"lang": lang, "name": NAMES.get(lang, lang), "count": 0, "entries": []}


def save_word(lang, d):
    d["count"] = len(d["entries"])
    word_path(lang).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def add_entries(lang, cand, limit):
    """cand: [(text, roman, source[, gloss])] 已按价值排序；只增不覆盖。返回新增列表。"""
    d = load_word(lang)
    have = {e["text"] for e in d["entries"]}
    have_norm = {"".join(e["text"].split()).lower() for e in d["entries"]}
    room = min(limit, CAP - len(d["entries"]))
    added = []
    for item in cand:
        text, roman, source = item[0], item[1], item[2]
        gloss = str(item[3]).strip()[:120] if len(item) > 3 and item[3] else ""
        if len(added) >= room:
            break
        text, roman = text.strip(), roman.strip().lower().replace("’","'")
        if not re.search(r"[^\W\d_]",text,re.UNICODE) or re.search(r"\d$",text): continue  # 垃圾/伪词条不入
        if not text or not roman or text in have or "".join(text.split()).lower() in have_norm:
            continue
        entry = {"text": text, "roman": roman, "source": source}
        if gloss: entry["gloss"] = gloss
        d["entries"].append(entry)
        have.add(text); have_norm.add("".join(text.split()).lower())
        added.append(entry)
    if added:
        save_word(lang, d)
    return added


# ---------- 源 1：粤语续扩（复用 expand_yue.py） ----------
def expand_yue(limit):
    before = len(load_word("yue")["entries"])
    subprocess.run([sys.executable, str(ROOT / "scripts" / "expand_yue.py"),
                    "--limit", str(limit)], check=True)
    d = load_word("yue")
    return d["entries"][before:]


# ---------- 源 2：普通话 CC-CEDICT ----------
TONE = {"a": "āáǎà", "e": "ēéěè", "i": "īíǐì", "o": "ōóǒò", "u": "ūúǔù", "ü": "ǖǘǚǜ"}


def pinyin_marks(syllables):
    out = []
    for syl in syllables:
        m = re.fullmatch(r"([a-z:]+)([1-5])", syl)
        if not m:
            return ""
        body, tone = m.group(1).replace("u:", "ü").replace("v", "ü"), int(m.group(2))
        if tone == 5:
            out.append(body)
            continue
        # 声调标在 a/e 上，其次 ou 的 o，其余标最后一个元音
        idx = next((body.index(v) for v in "ae" if v in body), None)
        if idx is None and "ou" in body:
            idx = body.index("o")
        if idx is None:
            idx = max((i for i, c in enumerate(body) if c in "aeiouü"), default=-1)
        if idx < 0:
            return ""
        out.append(body[:idx] + TONE[body[idx]][tone - 1] + body[idx + 1:])
    return " ".join(out)


def expand_zh(limit):
    url = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.zip"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    txt = z.read(z.namelist()[0]).decode("utf-8", "ignore")
    line_re = re.compile(r"^(\S+) (\S+) \[([^\]]+)\]")
    han = re.compile(r"^[\u3400-\u4dbf\u4e00-\u9fff]+$")
    pool = {}
    for line in txt.splitlines():
        m = line_re.match(line)
        if not m:
            continue
        trad, simp, pin = m.group(1), m.group(2), m.group(3).lower().split()
        roman = pinyin_marks(pin)
        if not roman:
            continue
        for text in {trad, simp}:
            if 1 <= len(text) <= 4 and han.match(text) and len(pin) == len(text):
                pool.setdefault(text, roman)
    # 2 字词优先，其次单字、3 字、4 字（歌词高频）；常用字（GB2312）优先于生僻字
    def common(text):
        try:
            text.encode("gb2312")
            return 0
        except Exception:
            return 1
    cand = sorted(pool.items(),
                  key=lambda x: ({2: 0, 1: 1, 3: 2, 4: 3}[len(x[0])], common(x[0]), x[0]))
    return add_entries("zh", [(t, r, "cc-cedict-cc-by-sa-4.0") for t, r in cand], limit)


# ---------- 源 3：单字表转词条 ----------
def expand_char(lang, limit):
    p = ROOT / "data" / "char" / f"{lang}.json"
    if not p.exists():
        return []
    char = load_json(p, {"entries": []})
    src = f"char-table:{char.get('source', '单字表')}"[:80]

    def common_first(e):
        t = e["text"]
        try:
            t.encode("gb2312")
            common = 0
        except Exception:
            common = 1
        return (common, len(t), t)

    cand = []
    for e in sorted(char["entries"], key=common_first):
        roman = e.get("roman")
        roman = roman[0] if isinstance(roman, list) and roman else roman
        if isinstance(roman, str) and roman.strip():
            cand.append((e["text"], roman, src))
    return add_entries(lang, cand, limit)


# ---------- 源 4：kaikki 大段顺序推进 ----------
SKIP_POS = {"name", "character", "suffix", "prefix", "infix", "circumfix", "phrase"}


def expand_kaikki(lang, limit, state):
    name, zh = LANGS[lang]
    q = urllib.parse.quote(name)
    f = urllib.parse.quote(name.replace(" ", "").replace("-", ""))
    url = f"https://kaikki.org/dictionary/{q}/kaikki.org-dictionary-{f}.jsonl"
    if not robots_ok(url):
        print(f"{lang} robots 不允许，跳过")
        return [], "robots 不允许，跳过"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        size = int(r.headers.get("Content-Length") or 0)
    offset = int(state.get("offsets", {}).get(lang, 0))
    if size and offset >= size:
        return [], "源已读完"
    end = min(offset + CHUNK, size) - 1 if size else offset + CHUNK - 1
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": f"bytes={offset}-{end}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read().decode("utf-8", "ignore")
    state.setdefault("offsets", {})[lang] = end + 1
    cand = []
    for line in raw.splitlines()[1:]:  # 首行可能被 Range 截断
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("pos") in SKIP_POS:
            continue
        word = str(e.get("word") or "").strip()
        if not word or len(word) > 24 or " " in word or any(c.isdigit() for c in word):
            continue
        if lang == "yue" and len(word) == 1 and not ("\u4e00" <= word <= "\u9fff"):
            continue
        roman = ""
        want = ["Jyutping"] if lang == "yue" else ["romanization", "transliteration"]
        for f in e.get("forms") or []:
            if any(w in (f.get("tags") or []) for w in want):
                roman = deaccent(str(f.get("form") or ""))
                break
        if not roman and lang != "yue":
            for so in e.get("sounds") or []:
                if so.get("roman"):
                    roman = deaccent(str(so["roman"]))
                    break
        if not roman and re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ'’-]+", word):
            roman = deaccent(word)
        if not roman or not re.fullmatch(r"[a-z'’ -]+|[a-z]+[1-6]( [a-z]+[1-6])*", roman):
            continue
        gloss = ""
        for se in e.get("senses") or []:
            for g in se.get("glosses") or []:
                if str(g).strip(): gloss = str(g).strip()[:120]; break
            if gloss: break
        cand.append((colloquial_score(e, gloss), word, roman, "wiktionary-kaikki-cc-by-sa", gloss))
    cand.sort(key=lambda x: -x[0])
    form_cap = max(1, limit // 10); form_n = 0; ordered = []
    for score, word, roman, source, gloss in cand:
        if FORM_OF.match(gloss or ""):
            if form_n >= form_cap: continue
            form_n += 1
        ordered.append((word, roman, source, gloss))
    added = add_entries(lang, ordered, limit)
    note = f"kaikki 顺序段 {offset}-{end}（共 {size} 字节）"
    return added, note


def expand_lang(lang, limit, state):
    """按语言选批量源，填满 limit 或源耗尽。返回 (added, note)。"""
    added, notes = [], []
    if lang == "yue":
        added = expand_yue(limit)
        notes.append("CC-Canto/CC-CEDICT 粤语读音续扩")
        return added, "；".join(notes)
    if lang == "zh":
        added = expand_zh(limit)
        notes.append("CC-CEDICT 批量")
        return added, "；".join(notes)
    # 有单字表先转词条（方言/日语），不够再 kaikki 深抓补
    if (ROOT / "data" / "char" / f"{lang}.json").exists():
        got = expand_char(lang, limit)
        added += got
        if got:
            notes.append(f"单字表转词条 {len(got)}")
    if len(added) < limit and lang in LANGS:
        try:
            got, note = expand_kaikki(lang, limit - len(added), state)
            added += got
            notes.append(note)
        except Exception as ex:
            notes.append(f"kaikki 深抓失败跳过：{ex}")
    return added, "；".join(notes) or "无公开批量源，靠贡献/AI 补读"


def build_queue(state):
    idx = load_json(ROOT / "data" / "index.json", {"stats": {}, "word_tables": []})
    counts = {x["lang"]: x["count"] for x in idx.get("word_tables", [])}
    prio = load_json(ROOT / "data" / "meta" / "fetch-priority.json", {}).get("priority", [])
    missing = idx.get("stats", {}).get("missing_langs", [])
    thin = [x["lang"] for x in sorted(idx.get("word_tables", []), key=lambda x: x["count"])
            if x["count"] < 500]
    char_langs = sorted(p.stem for p in (ROOT / "data" / "char").glob("*.json"))
    queue = []
    for lang in prio + missing + thin + char_langs + list(LANGS):
        if lang in SKIP_BULK or lang in queue:
            continue
        if counts.get(lang, 0) >= CAP:
            continue
        if lang not in LANGS and lang not in char_langs and lang not in ("yue", "zh"):
            continue  # 无批量源（苗语等）不占名额
        # 旧吴语分表不单独大扩（已并入 wuu 展示，数据后台兼容）
        if lang in ("suzhou", "shanghai", "shaoxing", "yuebai"):
            continue
        queue.append(lang)
    return queue, counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", help="只扩指定语言（手动）")
    ap.add_argument("--limit", type=int, default=PER_LANG, help="每语言新增上限")
    ap.add_argument("--langs-per-day", type=int, default=LANGS_PER_DAY)
    ap.add_argument("--dry-run", action="store_true", help="只看今天轮到哪些语言")
    a = ap.parse_args()

    state = load_json(STATE, {"cursor": 0, "offsets": {}, "history": []})
    queue, counts = build_queue(state)
    if a.lang:
        langs = [a.lang]
    else:
        # 每天 1 个重点语言攻坚到封顶（歌词库/缺口/薄表顺序，像粤语先扩满），
        # 其余名额在全部语言里轮转，游标推进不重复
        focus = queue[0] if queue else None
        rest = [l for l in queue if l != focus]
        cursor = int(state.get("cursor", 0)) % max(len(rest), 1)
        rotate = [rest[(cursor + i) % len(rest)]
                  for i in range(min(max(a.langs_per_day - 1, 0), len(rest)))]
        state["cursor"] = cursor + len(rotate)
        langs = ([focus] if focus else []) + rotate
    print(f"大扩队列 {len(queue)} 种，今天轮到：{langs}")
    if a.dry_run:
        for lang in langs:
            print(f"  {lang} {NAMES.get(lang, lang)} 现 {counts.get(lang, 0)} 条，封顶 {CAP}")
        return

    day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
    results, total = [], 0
    for i, lang in enumerate(langs):
        if total >= DAILY_TOTAL:
            break
        if i:
            time.sleep(2)
        limit = min(a.limit, DAILY_TOTAL - total, CAP - len(load_word(lang)["entries"]))
        if limit <= 0:
            print(f"{lang} 已封顶，跳过")
            continue
        try:
            added, note = expand_lang(lang, limit, state)
        except Exception as ex:
            print(f"{lang} 大扩失败跳过：{ex}")
            added, note = [], f"大扩失败跳过：{ex}"
        total += len(added)
        now = len(load_word(lang)["entries"])
        print(f"{lang} {NAMES.get(lang, lang)}: 新增 {len(added)} 条，现 {now} 条（{note}）")
        results.append({"lang": lang, "name": NAMES.get(lang, lang), "added": len(added),
                        "note": f"每日大扩：{note}；现 {now} 条",
                        "samples": [f"{e['text']} = {e['roman']}" for e in added[:20]],
                        "entries": added})
    print(f"每日大扩合计新增 {total} 条")

    state["history"] = (state.get("history", []) +
                        [{"date": day, "langs": langs, "added": total}])[-60:]
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 最近新增展示（每语言取样例 20 条置顶，与 expand_yue 口径一致）
    try:
        rp = ROOT / "data" / "meta" / "recent.json"
        _old_doc = load_json(rp, {}); old = _old_doc.get("entries", [])
        new = [{"date": day, "lang": r["lang"], "name": r["name"], "text": e["text"],
                "roman": e["roman"], "source": e["source"], "type": "新增"}
               for r in results for e in r["entries"][:20]]
        keys = {(x["lang"], x["text"]) for x in new}
        merged = (new + [x for x in old if (x.get("lang"), x.get("text")) not in keys])[:500]
        rp.write_text(json.dumps({"updated": day, "today_added": (int(_old_doc.get("today_added",0)) if _old_doc.get("updated")==day else 0)+total, "entries": merged},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    except Exception as ex:
        print(f"recent.json 写入跳过：{ex}")
    if results:
        write_log(results, total)


if __name__ == "__main__":
    main()
