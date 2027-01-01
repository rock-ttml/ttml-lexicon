#!/usr/bin/env python3
"""重建 data/index.json、STATS.md 与 README 自动展示段：条数、sha256、覆盖缺口、最近新增、优化变化。"""
import json, hashlib, re
from datetime import date, datetime, timezone, timedelta
def today_cst(): return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
# 旧吴语分表已并入吴语：数据文件保留后台兼容，README/STATS 展示只列吴语一项。
# 展示条数必须去重：五张分表（吴语/苏州/上海/绍兴/越白）按词形/字形合并去重，
# 不能五表相加（同一字在各分表重复出现，相加会虚高，如单字表 29,548 实为去重 9,668 字）。
HIDDEN_ALIAS={"suzhou":"wuu","shanghai":"wuu","shaoxing":"wuu","yuebai":"wuu"}
def disp_lang(lang): return HIDDEN_ALIAS.get(lang,lang)
def disp_name(lang,name=None): return "吴语" if disp_lang(lang)=="wuu" else (name or lang)
def entry_name(e):
 n=disp_name(e.get("lang",""),e.get("name") or e.get("lang",""))
 return "\u2060".join(n)  # WORD JOINER 防 GitHub App 语言列逐字竖排
def aggregate(tables):
 out={}
 for x in tables:
  k=disp_lang(x["lang"])
  if k not in out: out[k]={**x,"lang":k,"name":disp_name(x["lang"],x["name"]),"count":0,"raw_count":0,"_texts":set()}
  out[k]["raw_count"]+=x["count"]
  try: entries=json.loads((ROOT/x["file"]).read_text(encoding="utf-8")).get("entries",[])
  except Exception: entries=None
  if entries is None: out[k]["_texts"].update((x["lang"],i) for i in range(x["count"]))
  else: out[k]["_texts"].update(e["text"] for e in entries)
  if x["lang"]==k: out[k].update({"name":x["name"],"file":x["file"]})
 for v in out.values():
  texts=v.pop("_texts"); v["count"]=len(texts)
  v["multi_count"]=sum(1 for t in texts if isinstance(t,str) and len(t)>1)
  v["single_count"]=v["count"]-v["multi_count"]
 return list(out.values())
EXPECTED=["yue","nan","hak","wuu","manjiang","sichuan","hsn","gan","cjy","dongbei","hmn","gumiao","zh","ja","ko","ru","uk","el","ar","he","th","hi","fa","mr","bg","sr","mk","be","vi","id","ms","tl","fr","de","es","pt","it","nl","sv","tr","pl","cs","da","fi","ro","hu"]
def scan(folder,prefix):
 out=[]
 for p in sorted(folder.glob("*.json")):
  if p.name=="index.json": continue
  raw=p.read_bytes(); d=json.loads(raw)
  out.append({"lang":d["lang"],"name":d.get("name",d["lang"]),"count":len(d.get("entries",[])),"file":f"{prefix}{p.name}","sha256":hashlib.sha256(raw).hexdigest()[:16],"bytes":len(raw)})
 return out
def norm(r): return " ".join(r) if isinstance(r,list) else str(r)
ZH_TEXT_LANGS={"zh","yue","nan","hak","wuu","suzhou","shanghai","shaoxing","yuebai","manjiang","sichuan","hsn","gan","cjy","dongbei","hmn","gumiao"}
def trans_of(e):
 # 翻译列:只显示真释义 translation/gloss/meaning,没有显示 —,绝不回退原文冒充翻译
 t=str(e.get("translation") or e.get("gloss") or e.get("meaning") or "").strip()
 return t if t and t!=str(e.get("text","")).strip() and re.search(r"[\u4e00-\u9fff]",t) else "—"

def fmt(n):
 try: return f"{int(n):,}"
 except Exception: return str(n)
def esc(v): return str(v if v is not None else "").replace("|","\\|").replace("\n"," ")
def load_meta(name):
 try: return json.loads((ROOT/"data"/"meta"/name).read_text(encoding="utf-8"))
 except Exception: return {}
def readme_section(index,words,chars):
 st=index["stats"]; _seen=set(); recent=[]
 for e in sorted(load_meta("recent.json").get("entries",[]),key=lambda x:x.get("date",""),reverse=True):
  k=(disp_lang(e.get("lang","")),e.get("text",""),norm(e.get("roman","")))
  if k in _seen: continue
  _seen.add(k); recent.append(e)
  if len(recent)>=10: break
 ch=load_meta("changes.json"); summ=ch.get("summary",{})
 _bk=(load_meta("conflicts.json") or {}).get("by_kind",{})
 _sus=sum(v for k,v in _bk.items() if "疑似" in k); _legit=sum(v for k,v in _bk.items() if "疑似" not in k)
 _kind_note=f"（合法异读 {_legit} · 疑似普通话混入待核 {_sus}）" if _bk else ""
 pruned=ch.get("pruned",[])[:10]; resolved=ch.get("resolved",[])[:10]
 L=["<!-- lexicon-auto:start -->\n","## 词库一览\n\n",
 f"**{fmt(st.get('word_entries_dedup',st['word_entries']))}** 条词表（去重） · **{fmt(st.get('char_entries_dedup',st['char_entries']))}** 字单字表（去重） · 覆盖 **{st['covered_langs']}/{st['expected_langs']}** 种语言 · 更新 {index['generated']}\n\n",
 "### 最近新增\n\n"]
 if recent:
  dates=sorted({e.get("date","") for e in recent if e.get("date")})
  def short_src(x):
   for k,v in [("char-table","单字转入"),("wiktionary","维基词典"),("cc-canto","CC-Canto"),("cc-cedict","CC-CEDICT"),("musicbrainz","MusicBrainz"),("dialect","方言词表"),("seed","种子"),("tool-","工具内置")]:
    if x.startswith(k): return v
   return x
  srcs=sorted({short_src(e.get("source","")) for e in recent if e.get("source")})
  L+=[f"{'、'.join(dates)} · 来源 {'、'.join(srcs)}\n\n","| 原文 | 翻译 | 音译 | 语言 |\n| --- | --- | --- | --- |\n"]
  L+=[f"| {esc(e.get('text',''))} | {esc(trans_of(e))} | {esc(norm(e.get('roman','')))} | {esc(entry_name(e))} |\n" for e in recent]
 else: L+=["暂无新增记录。\n"]
 L+=["\n### 优化变化\n\n",
 f"均分 {summ.get('avg_score','-')} · 淘汰 {summ.get('pruned_low_quality',len(pruned))} · 择优 {summ.get('conflicts_resolved_high_freq',len(resolved))} · 同字异读 {st['word_char_conflicts']} 处{_kind_note}（[明细](data/meta/conflicts.json)）\n"]
 for title,items in [("淘汰",pruned),("择优",resolved)]:
  if items:
   L+=[f"\n{title}：\n\n| 词 | 保留 | 淘汰 | 语言 |\n| --- | --- | --- | --- |\n"]
   for e in items:
    keep=e.get("keep") or e.get("kept") or e.get("roman") or e.get("winner") or ""
    drop=e.get("drop") or e.get("dropped") or e.get("removed") or e.get("loser") or ""
    L+=[f"| {esc(e.get('text',''))} | {esc(norm(keep))} | {esc(norm(drop))} | {esc(entry_name(e))} |\n"]
 cmap={x["lang"]:x for x in aggregate(chars)}; langs={}
 for x in aggregate(words): langs[x["lang"]]={"name":x["name"],"word":x["count"],"word_multi":x["multi_count"],"word_single":x["single_count"],"char":cmap.get(x["lang"],{}).get("count",0),"file":x["file"]}
 for x in aggregate(chars):
  if x["lang"] not in langs: langs[x["lang"]]={"name":x["name"],"word":0,"word_multi":0,"word_single":0,"char":x["count"],"file":x["file"]}
 shown={k:v for k,v in langs.items() if v["word"] or v["char"]}; pending=[v["name"] for k,v in sorted(langs.items()) if not v["word"] and not v["char"]]
 def word_cell(k,v):
  # 吴语词表与单字表分开标：词表里多字词与单字条目也分开，避免把单字条目当成词
  if k=="wuu": return f"{fmt(v['word'])} 条（多字词 {fmt(v['word_multi'])} · 单字条目 {fmt(v['word_single'])}）"
  return fmt(v["word"])
 def char_cell(k,v): return f"{fmt(v['char'])} 字" if k=="wuu" else fmt(v["char"])
 L+=[f"\n<details>\n<summary><b>各语言条数（{len(shown)} 种，点开看）</b></summary>\n\n","| 语言 | 词表（条） | 单字表（字） |\n| --- | ---: | ---: |\n"]
 L+=[f"| [{esc(v['name'])}]({v['file']}) | {word_cell(k,v)} | {char_cell(k,v)} |\n" for k,v in sorted(shown.items(),key=lambda kv:-(kv[1]["word"]+kv[1]["char"]))]
 if "wuu" in shown: L+=["\n吴语：词表与单字表分开计，均为吴语/苏州/上海/绍兴/越白五张分表合并后按词形/字形去重，不再五表相加；同一字在各分表的不同读音保留在后台数据。\n"]
 if pending: L+=[f"\n已建表待积累：{'、'.join(pending)}（歌词库出现或抓包到即自动填充）\n"]
 if st["missing_langs"]: L+=[f"\n缺口语言：{'、'.join(st['missing_langs'])}（靠每日抓包、大模型补读与贡献积累）\n"]
 L+=["\n</details>\n\n<!-- lexicon-auto:end -->\n"]
 return "".join(L)
def update_readme(index,words,chars):
 p=ROOT/"README.md"; s=p.read_text(encoding="utf-8"); sec=readme_section(index,words,chars)
 if "<!-- lexicon-auto:start -->" in s:
  s=re.sub(r"<!-- lexicon-auto:start -->.*?<!-- lexicon-auto:end -->\n?",sec,s,flags=re.S)
 else:
  # drop old Pages callout, insert before structure
  s=re.sub(r"> ## 👀 \[打开词库展示页.*?\n>\n> 点进去即可看：.*?\n\n","",s,flags=re.S)
  s=s.replace("## 结构",sec+"\n## 结构",1) if "## 结构" in s else s+"\n"+sec
 p.write_text(s,encoding="utf-8")

def main():
 words=scan(ROOT/"data","data/"); chars=scan(ROOT/"data"/"char","data/char/")
 contrib=sorted((ROOT/"contrib").glob("*.json")) if (ROOT/"contrib").exists() else []
 have={x["lang"] for x in words}|{x["lang"] for x in chars}
 # conflicts: same lang+text, word vs char roman differ (normalized)
 wmap={}
 for x in words:
  d=json.loads((ROOT/x["file"]).read_text(encoding="utf-8"))
  for e in d["entries"]: wmap[(x["lang"],e["text"])]=norm(e["roman"])
 conflicts=0
 for x in chars:
  d=json.loads((ROOT/x["file"]).read_text(encoding="utf-8"))
  for e in d["entries"]:
   w=wmap.get((x["lang"],e["text"]))
   if w and w!=norm(e["roman"]): conflicts+=1
 agg_words=aggregate(words); agg_chars=aggregate(chars)
 # 翻译释义真实条数:带 gloss 的词条数 + 普通话表达式条数(工具条数显示用真实拉取数)
 gloss_entries=0
 for x in words:
  d=json.loads((ROOT/x["file"]).read_text(encoding="utf-8"))
  gloss_entries+=sum(1 for e in d.get("entries",[]) if str(e.get("gloss") or e.get("translation") or "").strip())
 # hourly-cumulative-20270101:气泡=今日累计真实新增(当前总数-昨日末总数),每小时快照存data/meta/hourly.json,不取整不封顶,不用today_added示例值
 recent_count=0
 try:
  import datetime as _dt
  _now=_dt.datetime.now(_dt.timezone(_dt.timedelta(hours=8))); _today=_now.strftime("%Y-%m-%d")
  _total=sum(x["count"] for x in agg_words)
  _hp=ROOT/"data"/"meta"/"hourly.json"
  _h=json.loads(_hp.read_text(encoding="utf-8")) if _hp.exists() else {"snapshots":[]}
  _snaps=_h.get("snapshots") or []
  _base=None
  for _sn in reversed(_snaps):
   if _sn.get("date")<_today: _base=int(_sn.get("total") or 0); break
  if _base is None and _h.get("baseline_date") and _h.get("baseline_date")<_today: _base=int(_h.get("baseline_total") or 0)
  if not _snaps or _snaps[-1].get("date")!=_today or _snaps[-1].get("hour")!=_now.hour:
   _snaps.append({"date":_today,"hour":_now.hour,"total":_total})
  else: _snaps[-1]["total"]=_total
  _h["snapshots"]=_snaps[-24*14:]
  if _base is not None:
   _h["baseline_date"]=max([_sn["date"] for _sn in _snaps if _sn.get("date")<_today],default=_h.get("baseline_date"))
   _h["baseline_total"]=_base; recent_count=max(0,_total-_base)
  # hourly-single-source-20270101:hourly/index/recent.today_added 同一份 recent_count 原子落盘
  # (先写 hourly 与 recent,最后写 index;页面气泡与最近新增底注只认 index.stats.recent_count)
  _tmp=_hp.with_suffix(".json.tmp"); _tmp.write_text(json.dumps(_h,ensure_ascii=False,indent=1)+"\n",encoding="utf-8"); _tmp.replace(_hp)
  _rp=ROOT/"data"/"meta"/"recent.json"
  _rec=json.loads(_rp.read_text(encoding="utf-8")) if _rp.exists() else {"entries":[]}
  _rec["updated"]=_today; _rec["today_added"]=recent_count
  _rt=_rp.with_suffix(".json.tmp"); _rt.write_text(json.dumps(_rec,ensure_ascii=False,indent=1)+"\n",encoding="utf-8"); _rt.replace(_rp)
 except Exception: recent_count=0
 try: expr_entries=len(json.loads((ROOT/"data"/"expressions"/"zh.json").read_text(encoding="utf-8")).get("entries",[]))
 except Exception: expr_entries=0
 wuu_word=next((x for x in agg_words if x["lang"]=="wuu"),{})
 wuu_char=next((x for x in agg_chars if x["lang"]=="wuu"),{})
 # word_entries/char_entries 保留各文件条数之和（后台口径）；展示一律用 *_dedup 去重口径
 _gen_at=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="minutes")
 index={"generated":today_cst(),"generated_at":_gen_at,"tool":"https://rock-ttml.github.io/ttml-editor/",
  "stats":{"word_langs":len(words),"word_entries":sum(x["count"] for x in words),"word_entries_dedup":sum(x["count"] for x in agg_words),"char_langs":len(chars),"char_entries":sum(x["count"] for x in chars),"char_entries_dedup":sum(x["count"] for x in agg_chars),
   "wuu_display":{"word":wuu_word.get("count",0),"word_multi":wuu_word.get("multi_count",0),"word_single":wuu_word.get("single_count",0),"word_raw_sum":wuu_word.get("raw_count",0),"char":wuu_char.get("count",0),"char_raw_sum":wuu_char.get("raw_count",0)},
   "gloss_entries":gloss_entries,"recent_count":recent_count,"expression_entries":expr_entries,"contrib_files":len(contrib),"expected_langs":len(EXPECTED),"covered_langs":len([l for l in EXPECTED if l in have]),"missing_langs":[l for l in EXPECTED if l not in have],"word_char_conflicts":conflicts},
  "word_tables":words,"char_tables":chars}
 # 数据没变时保留旧 generated_at:同步链一天跑多次,更新时间不能每次重建就跳
 try:
  _old=json.loads((ROOT/"data"/"index.json").read_text(encoding="utf-8"))
  if _old.get("generated")==index["generated"] and _old.get("stats")==index["stats"] and _old.get("word_tables")==index["word_tables"] and _old.get("char_tables")==index["char_tables"] and str(_old.get("generated_at") or "")[:13]==_gen_at[:13]:
   index["generated_at"]=_old["generated_at"]
 except Exception: pass
 _ip=ROOT/"data"/"index.json"; _it=_ip.with_suffix(".json.tmp"); _it.write_text(json.dumps(index,ensure_ascii=False,indent=1)+"\n",encoding="utf-8"); _it.replace(_ip)
 st=index["stats"]; wd=st["wuu_display"]
 lines=["# 词库统计\n\n",f"更新：{index['generated']} · [← 返回 README](README.md) · [最新抓包日志](logs/fetch/latest.md) · [Actions](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n",
 f"- 词表：{len([x for x in agg_words if x['count']])} 种语言 · {fmt(st['word_entries_dedup'])} 条（去重）\n- 单字表：{len(agg_chars)} 种语言 · {fmt(st['char_entries_dedup'])} 字（去重）\n- 吴语：词表 {fmt(wd['word'])} 条（多字词 {fmt(wd['word_multi'])} · 单字条目 {fmt(wd['word_single'])}）、单字表 {fmt(wd['char'])} 字，五张分表合并去重（五表相加为 {fmt(wd['word_raw_sum'])} / {fmt(wd['char_raw_sum'])}，重复计数不作展示）\n- 覆盖：{st['covered_langs']}/{st['expected_langs']} 种注音语言，缺口 {len(st['missing_langs'])} 种（{'、'.join(st['missing_langs']) or '无'}）\n- 词表/单字表冲突：{st['word_char_conflicts']} 处（以词表为准，逐步核对）\n\n## 词表\n\n| 语言 | 代码 | 条数（去重） | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} 条（多字词 {fmt(x['multi_count'])} · 单字条目 {fmt(x['single_count'])}） | [{x['file']}]({x['file']}) |\n" if x["lang"]=="wuu" else f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} | [{x['file']}]({x['file']}) |\n" for x in sorted([x for x in agg_words if x['count']],key=lambda x:-x['count'])]
 _pend=[x['name'] for x in agg_words if not x['count']]
 if _pend: lines+=[f"\n已建表待积累：{'、'.join(_pend)}\n"]
 lines+=["\n## 单字表\n\n| 语言 | 代码 | 字数（去重） | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} 字 | [{x['file']}]({x['file']}) |\n" if x["lang"]=="wuu" else f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} | [{x['file']}]({x['file']}) |\n" for x in sorted(agg_chars,key=lambda x:-x['count'])]
 (ROOT/"STATS.md").write_text("".join(lines),encoding="utf-8")
 update_readme(index,words,chars)
 print(json.dumps(index["stats"],ensure_ascii=False))
if __name__=="__main__": main()
