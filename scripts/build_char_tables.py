#!/usr/bin/env python3
"""为每个词表语言补齐单字表（data/char/<lang>.json），清零单字表 0。

来源（只增不覆盖已有单字读音）：
- 词表中的单字条目（汉字/假名/韩文音节/单字母词）直接转入；
- 字母表转写：拉丁字母去音符、西里尔/阿拉伯/希伯来/天城文/泰文字母
  标准转写表（与俄语/希腊语内置字母表同口径，字母本身即读音单位）；
- 普通话 zh：CC-CEDICT 单字拼音（CC BY-SA 4.0，常用字优先，封顶 6000）。
每日 optimize_pages 运行前自动调用，词表新增语言/单字随之进单字表。
"""
import io, json, re, sys, unicodedata, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_sources import UA, deaccent  # noqa: E402

CYR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяіїєґўђѓєѕјљњћќџ",
    "a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh shch '' y ' e yu ya i yi ye g u dj gj ye dz j lj nj tj kj dzh".split()))
# 上表按字母顺序对齐不便维护，改显式映射
CYR = {"а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","ё":"yo","ж":"zh","з":"z","и":"i","й":"y",
"к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","х":"kh",
"ц":"ts","ч":"ch","ш":"sh","щ":"shch","ъ":"'","ы":"y","ь":"'","э":"e","ю":"yu","я":"ya",
"і":"i","ї":"yi","є":"ye","ґ":"g","ў":"u","ђ":"dj","ѓ":"gj","ѕ":"dz","ј":"j","љ":"lj","њ":"nj",
"ћ":"tj","ќ":"kj","џ":"dzh","һ":"h","ә":"a","ғ":"gh","қ":"q","ң":"ng","ө":"o","ү":"u","ұ":"u","ҙ":"z","җ":"zh","ң":"ng"}
ARA = {"ا":"a","ب":"b","ت":"t","ث":"th","ج":"j","ح":"h","خ":"kh","د":"d","ذ":"dh","ر":"r","ز":"z",
"س":"s","ش":"sh","ص":"s","ض":"d","ط":"t","ظ":"z","ع":"'","غ":"gh","ف":"f","ق":"q","ك":"k","ل":"l",
"م":"m","ن":"n","ه":"h","و":"w","ي":"y","ة":"a","ى":"a","آ":"a","أ":"a","إ":"i","ؤ":"w","ئ":"y",
"پ":"p","چ":"ch","ژ":"zh","گ":"g","ک":"k","ی":"y","ھ":"h","ے":"e","ں":"n","ٹ":"t","ڈ":"d","ڑ":"r"}
HEB = {"א":"a","ב":"b","ג":"g","ד":"d","ה":"h","ו":"v","ז":"z","ח":"kh","ט":"t","י":"y","כ":"k",
"ך":"kh","ל":"l","מ":"m","ם":"m","נ":"n","ן":"n","ס":"s","ע":"'","פ":"p","ף":"f","צ":"ts","ץ":"ts",
"ק":"q","ר":"r","ש":"sh","ת":"t"}
DEV = {"अ":"a","आ":"aa","इ":"i","ई":"ee","उ":"u","ऊ":"oo","ऋ":"ri","ए":"e","ऐ":"ai","ओ":"o","औ":"au",
"क":"ka","ख":"kha","ग":"ga","घ":"gha","ङ":"nga","च":"cha","छ":"chha","ज":"ja","झ":"jha","ञ":"nya",
"ट":"ta","ठ":"tha","ड":"da","ढ":"dha","ण":"na","त":"ta","थ":"tha","द":"da","ध":"dha","न":"na",
"प":"pa","फ":"pha","ब":"ba","भ":"bha","म":"ma","य":"ya","र":"ra","ल":"la","व":"va","श":"sha",
"ष":"sha","स":"sa","ह":"ha","ळ":"la","क्ष":"ksha","ज्ञ":"gya"}
THA = {"ก":"k","ข":"kh","ค":"kh","ฆ":"kh","ง":"ng","จ":"ch","ฉ":"ch","ช":"ch","ซ":"s","ฌ":"ch",
"ญ":"y","ฎ":"d","ฏ":"t","ฐ":"th","ฑ":"th","ฒ":"th","ณ":"n","ด":"d","ต":"t","ถ":"th","ท":"th",
"ธ":"th","น":"n","บ":"b","ป":"p","ผ":"ph","ฝ":"f","พ":"ph","ฟ":"f","ภ":"ph","ม":"m","ย":"y",
"ร":"r","ล":"l","ว":"w","ศ":"s","ษ":"s","ส":"s","ห":"h","ฬ":"l","อ":"o","ฮ":"h",
"ะ":"a","ั":"a","า":"aa","ำ":"am","ิ":"i","ี":"ee","ึ":"ue","ื":"ue","ุ":"u","ู":"oo",
"เ":"e","แ":"ae","โ":"o","ใ":"ai","ไ":"ai","ฤ":"rue","ฦ":"lue"}
MAPS = [CYR, ARA, HEB, DEV, THA]

def letter_roman(ch):
    for m in MAPS:
        if ch in m: return m[ch]
    if re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-ſƀ-ɏ'’-]", ch):
        r = deaccent(ch)
        return r if re.fullmatch(r"[a-z'’-]+", r) else ""
    return ""

def zh_singles(limit=6000):
    from expand_daily import pinyin_marks
    url = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.zip"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    txt = z.read(z.namelist()[0]).decode("utf-8", "ignore")
    pool = {}
    for line in txt.splitlines():
        m = re.match(r"^(\S) (\S) \[([^\]]+)\]", line)
        if not m: continue
        roman = pinyin_marks(m.group(3).lower().split())
        if not roman: continue
        for ch in {m.group(1), m.group(2)}:
            pool.setdefault(ch, roman)
    def common(ch):
        try: ch.encode("gb2312"); return 0
        except Exception: return 1
    return [(c, pool[c]) for c in sorted(pool, key=lambda c: (common(c), c))][:limit]

def main():
    total_new = 0
    for wp in sorted((ROOT / "data").glob("*.json")):
        if wp.name == "index.json": continue
        w = json.loads(wp.read_text(encoding="utf-8"))
        lang, name = w["lang"], w.get("name", w["lang"])
        cp = ROOT / "data" / "char" / f"{lang}.json"
        char = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else \
            {"lang": lang, "name": name, "count": 0,
             "source": "词表单字条目转入 + 字母表标准转写（build_char_tables.py 每日自动补齐）",
             "entries": []}
        _before=len(char["entries"]); seen=set(); char["entries"]=[e for e in char["entries"] if not (e["text"].lower() in seen or seen.add(e["text"].lower()))]; _deduped=len(char["entries"])!=_before
        have = {e["text"].lower() for e in char["entries"]}
        added = []
        def add(text, roman):
            if text and roman and text.lower() not in have:
                char["entries"].append({"text": text, "roman": [roman]})
                have.add(text.lower()); added.append(text)
        for e in w["entries"]:
            if len(e["text"]) == 1:
                add(e["text"], e["roman"])
        # 字母表：词表中实际出现的字母逐个转写（拉丁/西里尔/阿拉伯/希伯来/天城/泰文）
        letters = sorted({c for e in w["entries"] for c in e["text"] if c.isalpha()})
        for ch in letters:
            add(ch, letter_roman(ch.lower()) or letter_roman(ch))
        if lang == "zh" and len(char["entries"]) < 1000:
            try:
                for ch, roman in zh_singles():
                    add(ch, roman)
                char["source"] = "CC-CEDICT 单字拼音（CC BY-SA 4.0）+ 词表单字转入"
            except Exception as ex:
                print(f"zh 单字抓取跳过：{ex}")
        if added or _deduped or not cp.exists():
            char["count"] = len(char["entries"])
            cp.parent.mkdir(parents=True, exist_ok=True)
            cp.write_text(json.dumps(char, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            total_new += len(added)
            print(f"{lang} {name}: 单字表 +{len(added)} -> {char['count']}")
    print(f"单字表合计新增 {total_new}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
