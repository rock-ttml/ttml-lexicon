#!/usr/bin/env python3
"""每日抓取公开免费词库源增量合并。
源:维基词典 kaikki.org 结构化提取(CC BY-SA 4.0,来源逐条标注)。
礼貌抓取:先查 robots.txt、明确 UA、每语言只 Range 取一小段(默认4MB)、
请求间隔>=2秒、每天轮转3种缺口语言、每语言最多新增100条,不整包下载。
冲突不覆盖已有读音。"""
import argparse, json, re, time, unicodedata, urllib.request, urllib.robotparser
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
UA="ttml-lexicon-bot/1.0 (+https://github.com/rock-ttml/ttml-lexicon)"
# lang -> (kaikki 语言名, 中文名)
LANGS={"zh":("Chinese","普通话"),"uk":("Ukrainian","乌克兰语"),"ar":("Arabic","阿拉伯语"),
"he":("Hebrew","希伯来语"),"hi":("Hindi","印地语"),"fa":("Persian","波斯语"),
"mr":("Marathi","马拉地语"),"bg":("Bulgarian","保加利亚语"),"sr":("Serbian","塞尔维亚语"),
"mk":("Macedonian","马其顿语"),"be":("Belarusian","白俄罗斯语"),"id":("Indonesian","印尼语"),
"ms":("Malay","马来语"),"tl":("Tagalog","他加禄语"),"fr":("French","法语"),"de":("German","德语"),
"es":("Spanish","西班牙语"),"pt":("Portuguese","葡萄牙语"),"it":("Italian","意大利语"),
"nl":("Dutch","荷兰语"),"sv":("Swedish","瑞典语"),"tr":("Turkish","土耳其语"),
"pl":("Polish","波兰语"),"cs":("Czech","捷克语"),"da":("Danish","丹麦语"),
"fi":("Finnish","芬兰语"),"ro":("Romanian","罗马尼亚语"),"hu":("Hungarian","匈牙利语")}
def deaccent(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c)).lower().strip()
def robots_ok(url):
    rp=urllib.robotparser.RobotFileParser()
    rp.set_url("https://kaikki.org/robots.txt")
    try: rp.read()
    except Exception: return False
    return rp.can_fetch(UA,url)
def fetch_lang(lang,limit,chunk):
    name,zh=LANGS[lang]
    url=f"https://kaikki.org/dictionary/{name}/kaikki.org-dictionary-{name}.jsonl"
    if not robots_ok(url):
        print(f"{lang} robots 不允许,跳过"); return 0
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=30) as r:
        size=int(r.headers.get("Content-Length") or 0)
    offset=(date.today().toordinal()*chunk)%max(size-chunk,1) if size>chunk else 0
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Range":f"bytes={offset}-{offset+chunk-1}"})
    with urllib.request.urlopen(req,timeout=60) as r:
        raw=r.read().decode("utf-8","ignore")
    path=ROOT/"data"/f"{lang}.json"
    d=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"lang":lang,"name":zh,"count":0,"entries":[]}
    seen={e["text"] for e in d["entries"]}; added=0
    for line in raw.splitlines()[1:]:  # 首行可能被 Range 截断
        if added>=limit: break
        try: e=json.loads(line)
        except Exception: continue
        word=str(e.get("word") or "").strip()
        if not word or word in seen or len(word)>24 or " " in word: continue
        roman=""
        for f in e.get("forms") or []:
            if "romanization" in (f.get("tags") or []):
                roman=deaccent(str(f.get("form") or "")); break
        if not roman and re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ'’-]+",word):
            roman=deaccent(word)  # 拉丁文字语言:去音符即转写
        if not roman or not re.fullmatch(r"[a-z'’-]+",roman): continue
        d["entries"].append({"text":word,"roman":roman,"source":"wiktionary-kaikki-cc-by-sa"})
        seen.add(word); added+=1
    if added:
        d["count"]=len(d["entries"])
        path.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(f"{lang} {zh}: 新增 {added} 条 (offset {offset})")
    return added
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--lang"); ap.add_argument("--limit",type=int,default=100)
    ap.add_argument("--chunk",type=int,default=4_000_000); a=ap.parse_args()
    if a.lang: langs=[a.lang]
    else:
        idx=json.loads((ROOT/"data"/"index.json").read_text(encoding="utf-8"))
        missing=[l for l in idx["stats"]["missing_langs"] if l in LANGS] or list(LANGS)
        start=date.today().toordinal()%len(missing)
        langs=[missing[(start+i)%len(missing)] for i in range(min(3,len(missing)))]
    total=0
    for i,lang in enumerate(langs):
        if i: time.sleep(2)
        try: total+=fetch_lang(lang,a.limit,a.chunk)
        except Exception as ex: print(f"{lang} 抓取失败跳过: {ex}")
    print(f"合计新增 {total} 条")
if __name__=="__main__": main()
