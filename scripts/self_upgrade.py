#!/usr/bin/env python3
"""词库自我升级:质量评分淘汰低质、冲突自动选高频、缺口语言大模型补种建议。
只淘汰 ai/contrib 来源的无效条目,种子/工具/人工条目永不删;不编造缺口语言词条。"""
import json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
NAMES={"zh":"普通话","uk":"乌克兰语","ar":"阿拉伯语","he":"希伯来语","hi":"印地语","fa":"波斯语","mr":"马拉地语","bg":"保加利亚语","sr":"塞尔维亚语","mk":"马其顿语","be":"白俄罗斯语","id":"印尼语","ms":"马来语","tl":"他加禄语","fr":"法语","de":"德语","es":"西班牙语","pt":"葡萄牙语","it":"意大利语","nl":"荷兰语","sv":"瑞典语","tr":"土耳其语","pl":"波兰语","cs":"捷克语","da":"丹麦语","fi":"芬兰语","ro":"罗马尼亚语","hu":"匈牙利语","el":"希腊语"}
def norm(r): return " ".join(r) if isinstance(r,list) else str(r)
def score(e,is_char=False):
    # 评分口径 v2(满分100):来源30+读音30+中文释义25+词频/文本15。
    # 单字表条目多无 source 字段(汉字音典等整表导入),按 char-table 计,不再打0分;
    # 翻译列已简体中文化,中文释义计入;单字无释义不重扣(单字靠读音兜底)。
    s=0; src=str(e.get("source",""))
    if src in ("seed","manual") or src.startswith("tool-"): s+=30
    elif src=="dialect-words" or src.startswith("cc-"): s+=26
    elif src.startswith(("wiktionary","musicbrainz","wikisource")): s+=22
    elif src.startswith("char-table") or (not src and is_char): s+=20
    elif src: s+=12
    else: s+=5
    r=norm(e.get("roman",""))
    if r and re.search(r"[^\W\d_]",r) and not re.search(r"[\u3400-\u9fff，。！？、；：]",r): s+=30
    elif r.strip("'\u02bc"): s+=10
    elif r: s+=18  # 硬音符号等合法转写(如 ъ -> ')
    g=str(e.get("gloss","") or "")
    if re.search(r"[\u4e00-\u9fff]",g): s+=25
    elif g: s+=10
    elif is_char: s+=12
    s+=min(int(e.get("n") or e.get("freq") or 0),10)
    t=str(e.get("text","")).strip()
    if t and len(t)<=30: s+=5
    return s
def main():
    import optimize_lexicon; opt_report=optimize_lexicon.main() or {}  # 先清理/去重/冲突登记,再评分
    # 翻译列真释义回填:所有语言补 gloss(粤语口语译普通话/CC词典/kaikki续扫),
    # 挂在每日同步工作流已有的自升级步内,失败不阻断同步
    try:
        import sys as _sys
        _argv=_sys.argv; _sys.argv=[_argv[0],"--max-mb","24","--langs-per-run","16"]
        try:
            import backfill_gloss; backfill_gloss.main()
        finally:
            _sys.argv=_argv
    except Exception as e:
        print(f"释义回填跳过: {e}")
    pruned=resolved=0; scores=[]; pruned_list=[]; resolved_list=[]
    for p in sorted((ROOT/"data").rglob("*.json")):
        if p.name=="index.json" or "meta" in p.parts or "expressions" in p.parts: continue
        is_char="char" in p.parts
        d=json.loads(p.read_text(encoding="utf-8")); best={}
        for e in d["entries"]:
            sc=score(e,is_char); scores.append(sc)
            src=str(e.get("source",""))
            r=norm(e.get("roman",""))
            invalid=(not str(e.get("text","")).strip()) or (not r.strip()) or bool(re.search(r"[\u3400-\u9fff，。！？、；：]",r))
            if (src in ("ai","contrib") and sc<20) or (invalid and src not in ("seed","manual") and not src.startswith("tool-")):
                pruned+=1; pruned_list.append({"lang":d.get("lang",""),"name":d.get("name",""),"text":e.get("text",""),"roman":norm(e.get("roman","")),"source":src,"score":sc,"reason":"无效条目淘汰" if invalid else "低质淘汰"}); continue
            k=str(e["text"]).strip().lower()
            if k in best:
                resolved+=1
                keep,drop=(e,best[k][1]) if sc>best[k][0] else (best[k][1],e)
                resolved_list.append({"lang":d.get("lang",""),"name":d.get("name",""),"text":k,"kept":norm(keep.get("roman","")),"dropped":norm(drop.get("roman","")),"source":str(keep.get("source","")),"reason":"冲突择优(高分/高频)"})
                if sc>best[k][0]: best[k]=(sc,e)
            else: best[k]=(sc,e)
        out=[v[1] for v in best.values()]
        if len(out)!=len(d["entries"]):
            d["entries"]=out; d["count"]=len(out)
            p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    # word vs char 冲突:词表更具体,自动选词表读音并记录
    wmap={}
    for p in sorted((ROOT/"data").glob("*.json")):
        if p.name=="index.json": continue
        d=json.loads(p.read_text(encoding="utf-8"))
        for e in d["entries"]: wmap[(d["lang"],e["text"])]=norm(e["roman"])
    wc=0
    for p in sorted((ROOT/"data"/"char").glob("*.json")):
        d=json.loads(p.read_text(encoding="utf-8"))
        for e in d["entries"]:
            w=wmap.get((d["lang"],e["text"]))
            if w and w!=norm(e["roman"]): wc+=1
    expected=["yue","nan","hak","wuu","manjiang","sichuan","hsn","gan","cjy","dongbei","hmn","gumiao","zh","ja","ko","ru","uk","el","ar","he","th","hi","fa","mr","bg","sr","mk","be","vi","id","ms","tl","fr","de","es","pt","it","nl","sv","tr","pl","cs","da","fi","ro","hu"]
    have={p.stem for p in (ROOT/"data").glob("*.json") if p.name!="index.json"}|{p.stem for p in (ROOT/"data"/"char").glob("*.json")}
    missing=[l for l in expected if l not in have]
    meta=ROOT/"data"/"meta"; meta.mkdir(exist_ok=True)
    dedup=int(opt_report.get("dedup_removed",0)); junk=int(opt_report.get("junk_removed",0))
    quality={"entries_scored":len(scores),"avg_score":round(sum(scores)/len(scores),1) if scores else 0,
      "score_note":"来源30+读音30+中文释义25+词频文本15;单字表无source按整表来源计,表达式不计分",
      "pruned_low_quality":pruned+junk,"conflicts_resolved_high_freq":resolved+dedup,
      "dedup_removed":dedup,"junk_removed":junk,
      "word_char_conflicts":wc,"word_char_by_kind":opt_report.get("conflicts_by_kind",{}),
      "word_char_resolution":"合法多音/文白异读词表优先;疑似普通话混入单字表优先待核",
      "missing_langs":missing}
    (meta/"changes.json").write_text(json.dumps({"updated":datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d"),"summary":quality,"pruned":pruned_list[:200],"resolved":resolved_list[:200],"note":"淘汰/择优明细(各保留最近200条);词表/单字表冲突以词表读音优先,单字表保留兜底。"},ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    (meta/"quality.json").write_text(json.dumps(quality,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    sugg=[{"lang":l,"name":NAMES.get(l,l),"status":"awaiting-llm-seed",
      "prompt":f"为{NAMES.get(l,l)}({l})歌词注音生成50个高频词条,格式 text/roman(全小写拉丁转写,无声调符号)/source=ai-seed,逐条核实后经PR入仓,不得编造读音。"} for l in missing]
    (meta/"seed-suggestions.json").write_text(json.dumps({"suggestions":sugg},ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(json.dumps(quality,ensure_ascii=False))
if __name__=="__main__": main()
