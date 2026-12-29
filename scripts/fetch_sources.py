#!/usr/bin/env python3
"""每日抓取公开免费词库源增量合并。
源:维基词典 kaikki.org 结构化提取(CC BY-SA 4.0,来源逐条标注)。
礼貌抓取:先查 robots.txt、明确 UA、每语言只 Range 取一小段(默认4MB)、
请求间隔>=2秒、每天轮转12种语言(缺口优先,薄表<500补抓,含工具46种+扩展语言共150余种,均已核 kaikki 有表)、每语言最多新增150条,不整包下载。
冲突不覆盖已有读音。"""
import argparse, json, os, re, time, unicodedata, urllib.parse, urllib.request, urllib.robotparser
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
UA="ttml-lexicon-bot/1.0 (+https://github.com/rock-ttml/ttml-lexicon)"
# lang -> (kaikki 语言名, 中文名)
LANGS={"en":("English","英语"),"hmn":("White Hmong","苗语"),"zh":("Chinese","普通话"),"uk":("Ukrainian","乌克兰语"),"ar":("Arabic","阿拉伯语"),
"he":("Hebrew","希伯来语"),"hi":("Hindi","印地语"),"fa":("Persian","波斯语"),
"mr":("Marathi","马拉地语"),"bg":("Bulgarian","保加利亚语"),"sr":("Serbo-Croatian","塞尔维亚语"),
"mk":("Macedonian","马其顿语"),"be":("Belarusian","白俄罗斯语"),"id":("Indonesian","印尼语"),
"ms":("Malay","马来语"),"tl":("Tagalog","他加禄语"),"fr":("French","法语"),"de":("German","德语"),
"es":("Spanish","西班牙语"),"pt":("Portuguese","葡萄牙语"),"it":("Italian","意大利语"),
"nl":("Dutch","荷兰语"),"sv":("Swedish","瑞典语"),"tr":("Turkish","土耳其语"),
"pl":("Polish","波兰语"),"cs":("Czech","捷克语"),"da":("Danish","丹麦语"),
"fi":("Finnish","芬兰语"),"ro":("Romanian","罗马尼亚语"),"hu":("Hungarian","匈牙利语"),
"el":("Greek","希腊语"),"ja":("Japanese","日语"),"ko":("Korean","韩语"),"ru":("Russian","俄语"),
"th":("Thai","泰语"),"vi":("Vietnamese","越南语"),"yue":("Cantonese","粤语"),"hak":("Hakka","客家话"),
"bn":("Bengali","孟加拉语"),"ur":("Urdu","乌尔都语"),"mn":("Mongolian","蒙古语"),"ka":("Georgian","格鲁吉亚语"),
"hy":("Armenian","亚美尼亚语"),"az":("Azerbaijani","阿塞拜疆语"),"kk":("Kazakh","哈萨克语"),"uz":("Uzbek","乌兹别克语"),
"ta":("Tamil","泰米尔语"),"te":("Telugu","泰卢固语"),"kn":("Kannada","卡纳达语"),"ml":("Malayalam","马拉雅拉姆语"),
"pa":("Punjabi","旁遮普语"),"gu":("Gujarati","古吉拉特语"),"ne":("Nepali","尼泊尔语"),"si":("Sinhala","僧伽罗语"),
"km":("Khmer","高棉语"),"lo":("Lao","老挝语"),"my":("Burmese","缅甸语"),"am":("Amharic","阿姆哈拉语"),
"sw":("Swahili","斯瓦希里语"),"ha":("Hausa","豪萨语"),"yo":("Yoruba","约鲁巴语"),"ig":("Igbo","伊博语"),
"zu":("Zulu","祖鲁语"),"ga":("Irish","爱尔兰语"),"cy":("Welsh","威尔士语"),"eu":("Basque","巴斯克语"),
"ca":("Catalan","加泰罗尼亚语"),"gl":("Galician","加利西亚语"),"lt":("Lithuanian","立陶宛语"),"lv":("Latvian","拉脱维亚语"),
"et":("Estonian","爱沙尼亚语"),"sl":("Slovene","斯洛文尼亚语"),"sk":("Slovak","斯洛伐克语"),"hr":("Croatian","克罗地亚语"),
"sq":("Albanian","阿尔巴尼亚语"),"mt":("Maltese","马耳他语"),"is":("Icelandic","冰岛语"),"no":("Norwegian","挪威语"),
"ky":("Kyrgyz","吉尔吉斯语"),"tg":("Tajik","塔吉克语"),"ps":("Pashto","普什图语"),
"so":("Somali","索马里语"),"ti":("Tigrinya","提格里尼亚语"),"om":("Oromo","奥罗莫语"),"ln":("Lingala","林加拉语"),
"sn":("Shona","绍纳语"),"xh":("Xhosa","科萨语"),"mg":("Malagasy","马达加斯加语"),"wo":("Wolof","沃洛夫语"),
"bm":("Bambara","班巴拉语"),"ee":("Ewe","埃维语"),"ff":("Fula","富拉语"),"ak":("Akan","阿坎语"),
"ny":("Chichewa","齐切瓦语"),"tum":("Tumbuka","通布卡语"),"ss":("Swazi","斯威士语"),"ki":("Kikuyu","基库尤语"),
"aa":("Afar","阿法尔语"),"st":("Sotho","塞索托语"),"bo":("Tibetan","藏语"),"as":("Assamese","阿萨姆语"),
"or":("Odia","奥里亚语"),"sa":("Sanskrit","梵语"),"pi":("Pali","巴利语"),"jv":("Javanese","爪哇语"),
"su":("Sundanese","巽他语"),"ceb":("Cebuano","宿务语"),"ilo":("Ilocano","伊洛卡诺语"),"hil":("Hiligaynon","希利盖农语"),
"pam":("Kapampangan","邦板牙语"),"nan":("Hokkien","闽南语"),"br":("Breton","布列塔尼语"),"kw":("Cornish","康沃尔语"),
"gv":("Manx","马恩语"),"fo":("Faroese","法罗语"),"lb":("Luxembourgish","卢森堡语"),"oc":("Occitan","奥克语"),
"an":("Aragonese","阿拉贡语"),"ast":("Asturian","阿斯图里亚斯语"),"li":("Limburgish","林堡语"),"af":("Afrikaans","南非荷兰语"),
"yi":("Yiddish","意第绪语"),"lad":("Ladino","拉迪诺语"),"rom":("Romani","罗姆语"),"krl":("Karelian","卡累利阿语"),
"udm":("Udmurt","乌德穆尔特语"),"cv":("Chuvash","楚瓦什语"),"tt":("Tatar","鞑靼语"),"ba":("Bashkir","巴什基尔语"),
"sah":("Yakut","雅库特语"),"ce":("Chechen","车臣语"),"av":("Avar","阿瓦尔语"),"os":("Ossetian","奥塞梯语"),
"ab":("Abkhaz","阿布哈兹语"),"inh":("Ingush","印古什语"),"csb":("Kashubian","卡舒比语"),"szl":("Silesian","西里西亚语"),
"arc":("Aramaic","阿拉姆语"),"cop":("Coptic","科普特语"),"la":("Latin","拉丁语"),"tk":("Turkmen","土库曼语"),
"ug":("Uyghur","维吾尔语"),"bal":("Baluchi","俾路支语"),"sd":("Sindhi","信德语"),"haw":("Hawaiian","夏威夷语"),
"sm":("Samoan","萨摩亚语"),"to":("Tongan","汤加语"),"fj":("Fijian","斐济语"),"mi":("Māori","毛利语"),
"qu":("Quechua","克丘亚语"),"iu":("Inuktitut","因纽特语"),"chr":("Cherokee","切罗基语"),"nv":("Navajo","纳瓦霍语"),
"oj":("Ojibwe","奥吉布瓦语"),"kl":("Greenlandic","格陵兰语"),"pap":("Papiamentu","帕皮阿门托语"),
"eo":("Esperanto","世界语"),"ia":("Interlingua","国际语"),"io":("Ido","伊多语")}
def deaccent(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c)).lower().strip()
def robots_ok(url):
    rp=urllib.robotparser.RobotFileParser()
    rp.set_url("https://kaikki.org/robots.txt")
    try: rp.read()
    except Exception: return False
    return rp.can_fetch(UA,url)
# 口语化选词权重(2026-12-29定版):各语言国家日常口语高频词/歌词常用词/
# 口语表达俚语优先(维基词典 colloquial/slang/informal 标记),生僻书面词与
# 纯语法变形形式(属格/复数等 form-of)降权且占比压到增量10%以内。
FORM_OF=re.compile(r"^(genitive|dative|accusative|nominative|locative|instrumental|vocative|ablative|inessive|elative|illative|adessive|allative|partitive|essive|translative|comitative|abessive|ergative|absolutive|prepositional|singular|plural|first-person|second-person|third-person|past|present|future|alternative form|alternative spelling|diminutive|augmentative|comparative|superlative|feminine|masculine|neuter|definite|indefinite|obsolete form|archaic form|misspelling|da-infinitive|infinitive) .* of ",re.I)
def colloquial_score(e,gloss):
    score=0; tags=set()
    for se in e.get("senses") or []:
        tags.update(t.lower() for t in (se.get("tags") or []))
        for g in se.get("glosses") or []:
            gl=str(g).lower()
            if any(w in gl for w in ("colloquial","slang","informal","spoken")): score+=3
    if tags & {"colloquial","slang","informal","spoken","vernacular"}: score+=4
    if tags & {"archaic","obsolete","rare","literary","formal","dated"}: score-=3
    if FORM_OF.match(str(gloss or "")): score-=6
    if gloss and len(gloss)<=40: score+=1  # 短释义多为日常词
    return score
def fetch_lang(lang,limit,chunk):
    name,zh=LANGS[lang]
    q=urllib.parse.quote(name); f=urllib.parse.quote(name.replace(" ","").replace("-","")); url=f"https://kaikki.org/dictionary/{q}/kaikki.org-dictionary-{f}.jsonl"
    if not robots_ok(url):
        print(f"{lang} robots 不允许,跳过")
        return {"lang":lang,"name":zh,"added":0,"url":url,"note":"robots 不允许，跳过","samples":[]}
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=30) as r:
        size=int(r.headers.get("Content-Length") or 0)
    offset=(date.today().toordinal()*chunk)%max(size-chunk,1) if size>chunk else 0
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Range":f"bytes={offset}-{offset+chunk-1}"})
    with urllib.request.urlopen(req,timeout=60) as r:
        raw=r.read().decode("utf-8","ignore")
    path=ROOT/"data"/f"{lang}.json"
    d=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"lang":lang,"name":zh,"count":0,"entries":[]}
    seen={e["text"] for e in d["entries"]}; added=0; samples=[]; added_entries=[]; cand=[]
    for line in raw.splitlines()[1:]:  # 首行可能被 Range 截断
        try: e=json.loads(line)
        except Exception: continue
        word=str(e.get("word") or "").strip()
        if not word or word in seen or len(word)>24 or " " in word: continue
        if not re.search(r"[^\W\d_]",word,re.UNICODE) or any(c.isdigit() for c in word): continue  # 纯标点/带数字伪词条不入
        if lang=="yue" and len(word)==1 and not ("\u4e00"<=word<="\u9fff"): continue  # 生僻扩展区单字不入词表
        roman=""
        # 粤语 forms 标 Jyutping/Yale 而非 romanization,且粤拼带声调数字:
        # 只认 Jyutping(Yale 拼写体系不同,混入会错),其余语言认 romanization
        want=["Jyutping"] if lang=="yue" else ["romanization","transliteration"]
        for f in e.get("forms") or []:
            tg=f.get("tags") or []
            if any(w in tg for w in want):
                roman=deaccent(str(f.get("form") or "")); break
        if not roman and lang!="yue":
            for so in e.get("sounds") or []:
                if so.get("roman"):
                    roman=deaccent(str(so["roman"])); break
        if not roman and re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ'’-]+",word):
            roman=deaccent(word)  # 拉丁文字语言:去音符即转写
        roman=roman.replace("’","'").strip("-")
        gloss=""
        for se in e.get("senses") or []:
            for g in se.get("glosses") or []:
                g=str(g).strip()
                if g: gloss=g[:120]; break
            if gloss: break
        if not roman or not re.fullmatch(r"[a-z'-]+|[a-z]+[1-6]( [a-z]+[1-6])*",roman): continue
        entry={"text":word,"roman":roman,"source":"wiktionary-kaikki-cc-by-sa"}
        if gloss: entry["gloss"]=gloss
        cand.append((colloquial_score(e,gloss),entry))
    cand.sort(key=lambda x:-x[0])
    form_cap=max(1,limit//10); form_n=0; colloq=0
    for score,entry in cand:
        if added>=limit: break
        if FORM_OF.match(str(entry.get("gloss") or "")):
            if form_n>=form_cap: continue
            form_n+=1
        if score>=3: colloq+=1
        d["entries"].append(entry); seen.add(entry["text"]); added+=1; added_entries.append(entry)
        if len(samples)<20: samples.append(f"{entry['text']} = {entry['roman']}")
    if added:
        d["count"]=len(d["entries"])
        path.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(f"{lang} {zh}: 新增 {added} 条 (offset {offset}) 口语优先 {colloq} 变形形式 {form_n}")
    return {"lang":lang,"name":zh,"added":added,"url":url,"offset":offset,"size":size,"note":"","samples":samples,"entries":added_entries}
def write_log(results,total):
    """每天一份抓包日志按日期归档: logs/fetch/YYYY-MM-DD.md(北京时间),
    同日多次运行追加小节;latest.md 指向最近一次;README.md 为归档索引。
    点开即可看:抓了哪些语言、新增多少、样例、失败原因、Actions 运行链接。"""
    now=datetime.now(timezone(timedelta(hours=8)))
    day=now.strftime("%Y-%m-%d"); stamp=now.strftime("%m-%d %H:%M")
    run_id=os.environ.get("GITHUB_RUN_ID","")
    run_link=f" · [Actions](https://github.com/rock-ttml/ttml-lexicon/actions/runs/{run_id})" if run_id else ""
    lines=[f"## {stamp} · 新增 {total} 条{run_link}\n\n",
           "| 语言 | 新增 |\n| --- | ---: |\n"]
    for r in results:
        lines.append(f"| {r['name']} | {r['added']} |\n")
    for r in results:
        if r.get("samples"):
            lines.append(f"\n{r['name']}样例：{'、'.join(r['samples'][:8])}\n")
    lines.append("\n")
    section="".join(lines)
    logdir=ROOT/"logs"/"fetch"; logdir.mkdir(parents=True,exist_ok=True)
    dayfile=logdir/f"{day}.md"
    if dayfile.exists():
        dayfile.write_text(dayfile.read_text(encoding="utf-8").rstrip()+"\n\n"+section,encoding="utf-8")
    else:
        dayfile.write_text(f"# 抓包日志 {day}\n\n[← 全部抓包日志](README.md) · [最新一次](latest.md) · [巡查日志](../self-check/latest.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n"+section,encoding="utf-8")
    (logdir/"latest.md").write_text(f"# 最新抓包日志（{day}）\n\n[← 全部抓包日志](README.md) · [当日归档]({day}.md) · [巡查日志](../self-check/latest.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n"+section,encoding="utf-8")
    days=sorted([f.stem for f in logdir.glob("????-??-??.md")],reverse=True)
    idx=["# 抓包日志\n\n每天 08:30 自动生成，按日期归档。\n\n",
         "- [最新一次抓包](latest.md)\n",
         "- [Actions 运行页（词库同步工作流）](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n## 按日期归档\n\n"]
    idx += [f"- [{d}]({d}.md)\n" for d in days]
    (logdir/"README.md").write_text("".join(idx),encoding="utf-8")
    summary=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f: f.write("# 抓包日志\n\n"+section)
    print(f"抓包日志已写 logs/fetch/{day}.md")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--lang"); ap.add_argument("--limit",type=int,default=150)
    ap.add_argument("--chunk",type=int,default=4_000_000); a=ap.parse_args()
    if a.lang: langs=[a.lang]
    else:
        idx=json.loads((ROOT/"data"/"index.json").read_text(encoding="utf-8"))
        missing=[l for l in idx["stats"]["missing_langs"] if l in LANGS]
        thin=[x["lang"] for x in sorted(idx.get("word_tables",[]),key=lambda x:x["count"]) if x["lang"] in LANGS and x["count"]<500]
        extra=[l for l in LANGS if l not in missing and l not in thin]
        prio=[]
        try: prio=[l for l in json.loads((ROOT/"data"/"meta"/"fetch-priority.json").read_text(encoding="utf-8")).get("priority",[]) if l in LANGS]
        except Exception: pass
        pool=prio+[l for l in missing+thin+extra if l not in prio] or list(LANGS)
        per_day=12; start=(date.today().toordinal()*per_day)%len(pool)
        langs=[pool[(start+i)%len(pool)] for i in range(min(per_day,len(pool)))]
        # 粤语抓包优先:词表未满 12000 条前每天必抓(歌词高频语言,此前因粤拼格式一直抓不到)
        counts={x["lang"]:x["count"] for x in idx.get("word_tables",[])}
        if counts.get("yue",0)<12000 and "yue" not in langs:
            langs=["yue"]+langs[:per_day-1]
    total=0; results=[]
    for i,lang in enumerate(langs):
        if i: time.sleep(2)
        try:
            r=fetch_lang(lang,a.limit,a.chunk); total+=r["added"]; results.append(r)
        except Exception as ex:
            print(f"{lang} 抓取失败跳过: {ex}")
            results.append({"lang":lang,"name":LANGS.get(lang,("",lang))[1],"added":0,"note":f"抓取失败跳过：{ex}","samples":[]})
    print(f"合计新增 {total} 条")
    # 最近新增供展示页: data/meta/recent.json(保留最近500条,新在前)
    try:
        rp=ROOT/"data"/"meta"/"recent.json"; rp.parent.mkdir(parents=True,exist_ok=True)
        old=json.loads(rp.read_text(encoding="utf-8")).get("entries",[]) if rp.exists() else []
        day=datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
        new=[{"date":day,"lang":r["lang"],"name":r["name"],"text":e["text"],"roman":e["roman"],"gloss":e.get("gloss",""),"source":e["source"],"type":"新增"} for r in results for e in r.get("entries",[])]
        keys={(x["lang"],x["text"]) for x in new}
        merged=(new+[x for x in old if (x.get("lang"),x.get("text")) not in keys])[:500]
        rp.write_text(json.dumps({"updated":day,"entries":merged},ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    except Exception as ex: print(f"recent.json 写入跳过: {ex}")
    write_log(results,total)
if __name__=="__main__": main()
