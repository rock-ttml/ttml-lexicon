#!/usr/bin/env python3
"""歌词库新增什么语言，词库就新增什么语言，并继续进化。

每日/每次同步先扫描歌词库 metadata/lyrics-index.jsonl 的 languages +
roman_languages（原文与注音语言，不含翻译目标语言）：
- 词库还没有该语言词表 -> 自动建 data/<code>.json 空表（只建表不编词条）
- 写 data/meta/lyrics-langs.json：各语言歌数、首次/最近出现、新语言
- 写 data/meta/fetch-priority.json：歌词库语言中缺表/薄表(<500)优先抓包，
  fetch_sources.py 读取后排在轮转最前；无公开源的方言靠贡献/AI 补读进化
- 后续进化走既有环：每日抓包 -> 贡献并入 -> 自我升级 -> 重建索引
网络失败不阻断同步（跳过并说明）。幂等：无新语言不改词表。
"""
import json, re, urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INDEX_URL = "https://raw.githubusercontent.com/rock-ttml/ttml-lyrics/main/metadata/lyrics-index.jsonl"
UA = "ttml-lexicon-bot/1.0 (+https://github.com/rock-ttml/ttml-lexicon)"
# 中文名 -> 词库代码（与歌词库 pr_labels / 工具注音表口径一致；蛮讲话沿用 manjiang 表）
NAME2CODE = {
 "汉语":"zh","普通话":"zh","粤语":"yue","日语":"ja","韩语":"ko","英语":"en","俄语":"ru",
 "乌克兰语":"uk","白俄罗斯语":"be","保加利亚语":"bg","塞尔维亚语":"sr","马其顿语":"mk",
 "法语":"fr","德语":"de","西班牙语":"es","葡萄牙语":"pt","意大利语":"it","荷兰语":"nl",
 "瑞典语":"sv","丹麦语":"da","挪威语":"no","芬兰语":"fi","波兰语":"pl","捷克语":"cs",
 "斯洛伐克语":"sk","匈牙利语":"hu","罗马尼亚语":"ro","希腊语":"el","土耳其语":"tr",
 "越南语":"vi","泰语":"th","印尼语":"id","马来语":"ms","菲律宾语":"tl","他加禄语":"tl",
 "阿拉伯语":"ar","波斯语":"fa","乌尔都语":"ur","希伯来语":"he","印地语":"hi","孟加拉语":"bn",
 "泰米尔语":"ta","泰卢固语":"te","卡纳达语":"kn","马拉雅拉姆语":"ml","古吉拉特语":"gu",
 "旁遮普语":"pa","马拉地语":"mr","尼泊尔语":"ne","僧伽罗语":"si","缅甸语":"my",
 "高棉语":"km","老挝语":"lo","格鲁吉亚语":"ka","亚美尼亚语":"hy","阿姆哈拉语":"am",
 "藏语":"bo","蒙古语":"mn","维吾尔语":"ug","哈萨克语":"kk","吉尔吉斯语":"ky","塔吉克语":"tg",
 "乌兹别克语":"uz","阿塞拜疆语":"az","斯瓦希里语":"sw","吴语":"wuu","闽南语":"nan",
 "客家话":"hak","苗语":"hmn","古苗语":"gumiao","蛮讲话":"manjiang","赣语":"gan","湘语":"hsn",
 "晋语":"cjy","四川话":"sichuan","东北话":"dongbei","文言文":"lzh","拉丁语":"la",
 "匈牙利语":"hu","冰岛语":"is","爱尔兰语":"ga","威尔士语":"cy","巴斯克语":"eu",
 "加泰罗尼亚语":"ca","立陶宛语":"lt","拉脱维亚语":"lv","爱沙尼亚语":"et","斯洛文尼亚语":"sl",
 "克罗地亚语":"hr","阿尔巴尼亚语":"sq","马耳他语":"mt","普什图语":"ps","库尔德语":"ku",
}
CODE2NAME = {}
for n, c in NAME2CODE.items(): CODE2NAME.setdefault(c, n)
CODE2NAME.update({"zh":"普通话","manjiang":"蛮讲话（温州泰顺）","en":"英语"})

def load(p, default):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return default

def main():
    try:
        req = urllib.request.Request(INDEX_URL, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    except Exception as ex:
        print(f"歌词库语言扫描跳过（拉取索引失败）：{ex}"); return 0
    songs, roman_songs, total = Counter(), Counter(), 0
    for line in raw.splitlines():
        line = line.strip()
        if not line: continue
        try: d = json.loads(line)
        except Exception: continue
        total += 1
        for n in d.get("languages") or []:
            if NAME2CODE.get(str(n).strip()): songs[NAME2CODE[str(n).strip()]] += 1
        for n in d.get("roman_languages") or []:
            if NAME2CODE.get(str(n).strip()): roman_songs[NAME2CODE[str(n).strip()]] += 1
    codes = sorted(set(songs) | set(roman_songs))
    day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
    meta_p = ROOT / "data" / "meta" / "lyrics-langs.json"
    old = load(meta_p, {}).get("langs", {})
    created, langs, priority = [], {}, []
    for code in codes:
        fp = ROOT / "data" / f"{code}.json"
        if not fp.exists() and re.fullmatch(r"[a-z][a-z0-9-]*", code):
            fp.write_text(json.dumps({"lang": code, "name": CODE2NAME.get(code, code),
                                      "count": 0, "entries": []},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            created.append(code)
        doc = load(fp, {"entries": []})
        count = len(doc.get("entries", []))
        langs[code] = {"name": CODE2NAME.get(code, code), "songs": songs.get(code, 0),
                       "roman_songs": roman_songs.get(code, 0), "entries": count,
                       "first_seen": old.get(code, {}).get("first_seen", day),
                       "last_seen": day}
        if count < 500: priority.append(code)
    # 抓包优先：新语言/空表最前，其余按歌数多优先
    priority.sort(key=lambda c: (langs[c]["entries"] > 0, -langs[c]["songs"]))
    meta_p.parent.mkdir(parents=True, exist_ok=True)
    meta_p.write_text(json.dumps({"updated": day, "lyrics_total": total,
                                  "source": INDEX_URL, "langs": langs,
                                  "new_langs": created},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data" / "meta" / "fetch-priority.json").write_text(
        json.dumps({"updated": day, "priority": priority,
                    "note": "歌词库语言缺表/薄表优先抓包；无公开源靠贡献/AI补读进化"},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"歌词库 {total} 首 · 语言 {len(codes)} 种（{'、'.join(codes)}）· "
          f"新建词表 {len(created)}（{'、'.join(created) or '无'}）· 抓包优先 {'、'.join(priority) or '无'}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
