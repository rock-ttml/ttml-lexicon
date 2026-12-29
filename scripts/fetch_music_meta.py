#!/usr/bin/env python3
"""从公开音乐元数据补词条(合规版,不抓歌词)。

只用 MusicBrainz 核心数据(CC0):艺人名 name / sort-name / aliases。
不取歌词、录音、封面、标签(tags)、评分、注释(后三者是 CC BY-NC-SA 补充数据)。
不抓网易云/QQ音乐/Spotify/Apple Music 等音乐软件:其歌词为版权内容,
平台条款也禁止抓取与建库存储(见 docs/MUSIC-SOURCES.md)。

礼貌抓取:明确 UA、<=1 请求/秒、503 退避重试、每语言上限、冲突不覆盖。
只收:原文非拉丁文字 + 有拉丁别名/排序名作读音的艺人名(专有名词),
按国家映射语言;汉字区(中/粤读音体系不一)跳过,避免错注。
"""
import argparse, json, re, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
UA = "ttml-lexicon/1.0 (https://github.com/rock-ttml/ttml-lexicon)"
# 国家 -> (词库语言, 语言名, 原文文字系统正则)
COUNTRIES = {
    "JP": ("ja", "日语", r"[぀-ヿ一-鿿]"),
    "KR": ("ko", "韩语", r"[가-힣]"),
    "TH": ("th", "泰语", r"[฀-๿]"),
    "RU": ("ru", "俄语", r"[Ѐ-ӿ]"),
    "UA": ("uk", "乌克兰语", r"[Ѐ-ӿ]"),
    "GR": ("el", "希腊语", r"[Ͱ-Ͽ]"),
    "IL": ("he", "希伯来语", r"[֐-׿]"),
    "IN": ("hi", "印地语", r"[ऀ-ॿ]"),
    "VN": ("vi", "越南语", r"[À-ỹ]"),
}
def deaccent(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c)).lower().strip()
def api(path, params):
    url = "https://musicbrainz.org/ws/2/" + path + "?" + urllib.parse.urlencode(params)
    for wait in (0, 2, 5, 10):
        if wait: time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code != 503: raise
    raise RuntimeError("MusicBrainz 503(限流/繁忙),稍后再跑")
def roman_of(artist):
    # 优先英文别名,其次任一纯拉丁别名,最后 sort-name
    cands = []
    for a in artist.get("aliases") or []:
        n = str(a.get("name") or "").strip()
        if n: cands.append((0 if a.get("locale") == "en" else 1, n))
    if artist.get("sort-name"): cands.append((2, str(artist["sort-name"]).strip()))
    for _, n in sorted(cands):
        if "," in n:  # sort-name 常为 "姓, 名",还原顺序
            parts = [p.strip() for p in n.split(",") if p.strip()]
            if len(parts) == 2: n = parts[1] + " " + parts[0]
        r = deaccent(n)
        if re.fullmatch(r"[a-z][a-z'’ .-]*", r) and len(r) >= 2:
            return re.sub(r"\s+", " ", r)
    return ""
def fetch_country(cc, limit, offset, dry):
    lang, zh, script = COUNTRIES[cc]
    data = api("artist/", {"query": f"country:{cc}", "fmt": "json",
                           "limit": 100, "offset": offset})
    path = ROOT / "data" / f"{lang}.json"
    d = json.loads(path.read_text(encoding="utf-8")) if path.exists() else \
        {"lang": lang, "name": zh, "count": 0, "entries": []}
    seen = {e["text"] for e in d["entries"]}; added = []
    for a in data.get("artists") or []:
        if len(added) >= limit: break
        name = str(a.get("name") or "").strip()
        if not name or name in seen or len(name) > 24: continue
        if not re.search(script, name): continue          # 只补非拉丁原文
        if re.search(r"[A-Za-z]", name): continue          # 混排跳过,防错注
        roman = roman_of(a)
        if not roman: continue
        # 别名质量闸:缩写/法定名等明显对不上的不收
        if len(roman.replace(" ", "")) <= 4 and len(name) > 8: continue
        if len(roman.split()) > len(name.split()) + 2: continue
        entry = {"text": name, "roman": roman, "source": "musicbrainz-cc0"}
        d["entries"].append(entry); seen.add(name); added.append(entry)
    if added and not dry:
        d["count"] = len(d["entries"])
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{cc} {zh}({lang}): {'拟新增' if dry else '新增'} {len(added)} 条")
    for e in added[:10]: print(f"  {e['text']} = {e['roman']}")
    return len(added)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", choices=sorted(COUNTRIES))
    ap.add_argument("--limit", type=int, default=50, help="每国最多新增")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    countries = [a.country] if a.country else list(COUNTRIES)
    total = 0
    for i, cc in enumerate(countries):
        if i: time.sleep(1.1)  # MusicBrainz 上限平均 1 请求/秒
        try: total += fetch_country(cc, a.limit, a.offset, a.dry_run)
        except Exception as ex: print(f"{cc} 跳过: {ex}")
    print(f"合计{'拟' if a.dry_run else ''}新增 {total} 条(仅艺人名元数据,无歌词)")
if __name__ == "__main__": main()
