#!/usr/bin/env python3
"""扩充粤语词库（合规源，只增不覆盖，冲突保留已有读音）。

源（均为 CC BY-SA 3.0，逐条 source 标注）：
- CC-Canto 粤语词典（© Pleco Software，cccanto.org）：粤语专用词条+粤拼
- CC-CEDICT 粤语读音（© Pleco Software，cccanto.org）：通用词粤拼读音
工具只拉词表（word_tables）不拉单字表，故单字读音同时转入词表条目，
并同步补全 data/char/yue.json 单字表。
选词：2字词优先（粤语口语字/双源命中加权），其次单字、3字、4字；
繁简两种写法都收（与现有词表口径一致）。词表新增上限默认 9000 条，
避免工具端 localStorage 过大；单字表不限量。
粤拼存带声调数字（与现有 yue 词表一致，工具输出时按设置去数字）。
"""
import argparse, hashlib, io, json, re, urllib.request, zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "ttml-lexicon-bot/1.0 (+https://github.com/rock-ttml/ttml-lexicon)"
SOURCES = [
    ("https://www.cccanto.org/cccanto-170202.zip", "cc-canto-cc-by-sa-3.0"),
    ("https://www.cccanto.org/cccedict-canto-readings-150923.zip", "cc-cedict-canto-readings-cc-by-sa-3.0"),
]
LINE = re.compile(r"^(\S+) (\S+) \[[^\]]*\] \{([^}]*)\}")
HAN = re.compile(r"^[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+$")
JYUT = re.compile(r"^[a-z]+[1-6]( [a-z]+[1-6])*$")
# 粤语口语特征字：含这些字的词条对歌词注音价值最高，优先收
COLLOQUIAL = set("嘅咗喺唔冇佢哋啲乜嘢咁嗰嚟俾畀睇谂諗揾搵瞓訓食饮飲讲講话話边邊度吓㗎啫咋喎㖞咩边邊个個样樣嘢野嚿旧舊啱岩啖淡冧霖攰劏𠝹𠮩𠺢𠺪")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    z = zipfile.ZipFile(io.BytesIO(data))
    return z.read(z.namelist()[0]).decode("utf-8", "ignore")


def parse(txt, source, pool):
    for line in txt.splitlines():
        if not line or line.startswith("#"):
            continue
        m = LINE.match(line)
        if not m:
            continue
        trad, simp, jyut = m.group(1), m.group(2), m.group(3).strip().lower()
        if not JYUT.match(jyut):
            continue
        for text in {trad, simp}:
            if not (1 <= len(text) <= 4) or not HAN.match(text):
                continue
            if len(jyut.split()) != len(text):
                continue
            cur = pool.get(text)
            if cur is None:
                pool[text] = {"roman": jyut, "source": source, "hits": 1}
            else:
                cur["hits"] += 1  # 双源/繁简重复命中=更常用


def score(text, info):
    n = len(text)
    s = {2: 400, 1: 300, 3: 200, 4: 100}[n]
    if info["source"].startswith("cc-canto"):
        s += 50  # 粤语专用词典优先于通用读音表
    s += min(info["hits"], 4) * 10
    if any(c in COLLOQUIAL for c in text):
        s += 60
    # 同分用哈希打散，避免按拼音字母序偏科
    return (s, hashlib.md5(text.encode()).hexdigest())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=9000, help="词表新增上限")
    a = ap.parse_args()
    pool = {}
    for url, source in SOURCES:
        parse(fetch(url), source, pool)
    print(f"候选池 {len(pool)} 条")

    word_path = ROOT / "data" / "yue.json"
    word = json.loads(word_path.read_text(encoding="utf-8"))
    have = {e["text"] for e in word["entries"]}
    cand = [(t, i) for t, i in pool.items() if t not in have]
    cand.sort(key=lambda x: score(x[0], x[1]), reverse=True)
    # 配额保证单字转词条(工具只拉词表,单字不进词表就用不上)+3/4字词
    quota = {1: 3000, 2: 4500, 3: 1200, 4: 300}
    scale = a.limit / sum(quota.values())
    quota = {k: int(v * scale) for k, v in quota.items()}
    chosen, used = [], {k: 0 for k in quota}
    for t, i in cand:
        if used[len(t)] < quota[len(t)]:
            chosen.append((t, i))
            used[len(t)] += 1
    if len(chosen) < a.limit:  # 配额未满的用其余候选补齐
        picked = {t for t, _ in chosen}
        for t, i in cand:
            if len(chosen) >= a.limit:
                break
            if t not in picked:
                chosen.append((t, i))
    for text, info in chosen:
        word["entries"].append({"text": text, "roman": info["roman"], "source": info["source"]})
    word["count"] = len(word["entries"])
    word_path.write_text(json.dumps(word, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    by_len = {}
    for t, _ in chosen:
        by_len[len(t)] = by_len.get(len(t), 0) + 1
    print(f"词表新增 {len(chosen)} 条（按字数 {by_len}），现 {word['count']} 条")

    char_path = ROOT / "data" / "char" / "yue.json"
    char = json.loads(char_path.read_text(encoding="utf-8"))
    have_c = {e["text"] for e in char["entries"]}
    added_c = 0
    for text, info in sorted(pool.items()):
        if len(text) == 1 and text not in have_c:
            char["entries"].append({"text": text, "roman": [info["roman"]]})
            have_c.add(text)
            added_c += 1
    char["count"] = len(char["entries"])
    char["source"] = "工具内置粤拼单字表 + CC-Canto/CC-CEDICT粤语读音(CC BY-SA 3.0)"
    char_path.write_text(json.dumps(char, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"单字表新增 {added_c} 字，现 {char['count']} 字")

    # 最近新增展示：取口语词样例 20 条置顶
    rp = ROOT / "data" / "meta" / "recent.json"
    try:
        old = json.loads(rp.read_text(encoding="utf-8")).get("entries", [])
    except Exception:
        old = []
    day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
    samples = [(t, i) for t, i in chosen if len(t) >= 2][:20]
    new = [{"date": day, "lang": "yue", "name": "粤语", "text": t, "roman": i["roman"],
            "source": i["source"], "type": "新增"} for t, i in samples]
    keys = {(x["lang"], x["text"]) for x in new}
    merged = (new + [x for x in old if (x.get("lang"), x.get("text")) not in keys])[:500]
    rp.write_text(json.dumps({"updated": day, "entries": merged}, ensure_ascii=False, indent=1) + "\n",
                  encoding="utf-8")
    print("样例:", "、".join(f"{t}={i['roman']}" for t, i in samples[:8]))


if __name__ == "__main__":
    main()
