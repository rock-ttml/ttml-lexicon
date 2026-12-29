#!/usr/bin/env python3
"""重建 data/index.json、STATS.md 与 README 自动展示段：条数、sha256、覆盖缺口、最近新增、优化变化。"""
import json, hashlib, re
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
# 旧吴语分表已并入吴语：数据文件保留后台兼容，README/STATS 展示只列吴语一项（条数合并）
HIDDEN_ALIAS={"suzhou":"wuu","shanghai":"wuu","shaoxing":"wuu","yuebai":"wuu"}
def disp_lang(lang): return HIDDEN_ALIAS.get(lang,lang)
def disp_name(lang,name=None): return "吴语" if disp_lang(lang)=="wuu" else (name or lang)
def entry_name(e): return disp_name(e.get("lang",""),e.get("name") or e.get("lang",""))
def aggregate(tables):
 out={}
 for x in tables:
  k=disp_lang(x["lang"])
  if k not in out: out[k]={**x,"lang":k,"name":disp_name(x["lang"],x["name"]),"count":0}
  out[k]["count"]+=x["count"]
  if x["lang"]==k: out[k].update({"name":x["name"],"file":x["file"]})
 return list(out.values())
EXPECTED=["yue","nan","hak","wuu","zhuji","sichuan","hsn","gan","cjy","dongbei","hmn","gumiao","zh","ja","ko","ru","uk","el","ar","he","th","hi","fa","mr","bg","sr","mk","be","vi","id","ms","tl","fr","de","es","pt","it","nl","sv","tr","pl","cs","da","fi","ro","hu"]
def scan(folder,prefix):
 out=[]
 for p in sorted(folder.glob("*.json")):
  if p.name=="index.json": continue
  raw=p.read_bytes(); d=json.loads(raw)
  out.append({"lang":d["lang"],"name":d.get("name",d["lang"]),"count":len(d.get("entries",[])),"file":f"{prefix}{p.name}","sha256":hashlib.sha256(raw).hexdigest()[:16],"bytes":len(raw)})
 return out
def norm(r): return " ".join(r) if isinstance(r,list) else str(r)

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
 pruned=ch.get("pruned",[])[:10]; resolved=ch.get("resolved",[])[:10]
 L=["<!-- lexicon-auto:start -->\n","## 词库一览\n\n",
 f"**{fmt(st['word_entries'])}** 条词表 · **{fmt(st['char_entries'])}** 字单字表 · 覆盖 **{st['covered_langs']}/{st['expected_langs']}** 种语言 · 更新 {index['generated']}\n\n",
 "### 🆕 最近新增\n\n"]
 if recent:
  dates=sorted({e.get("date","") for e in recent if e.get("date")})
  srcs=sorted({e.get("source","") for e in recent if e.get("source")})
  L+=[f"{'、'.join(dates)} · 来源 {'、'.join(srcs)}\n\n","| 词 | 读音 | 语言 |\n| --- | --- | --- |\n"]
  L+=[f"| {esc(e.get('text',''))} | {esc(norm(e.get('roman','')))} | {esc(entry_name(e))} |\n" for e in recent]
 else: L+=["暂无新增记录。\n"]
 L+=["\n### ✨ 优化变化\n\n",
 f"质量评分 {summ.get('entries_scored','-')} 条（均分 {summ.get('avg_score','-')}）· 淘汰低质 {summ.get('pruned_low_quality',len(pruned))} 条 · 冲突择优 {summ.get('conflicts_resolved_high_freq',len(resolved))} 处 · 词表/单字表冲突 {st['word_char_conflicts']} 处（以词表为准）\n"]
 for title,items in [("淘汰",pruned),("择优",resolved)]:
  if items:
   L+=[f"\n{title}：\n\n| 词 | 保留 | 淘汰 | 语言 |\n| --- | --- | --- | --- |\n"]
   for e in items:
    keep=e.get("keep") or e.get("kept") or e.get("roman") or e.get("winner") or ""
    drop=e.get("drop") or e.get("dropped") or e.get("removed") or e.get("loser") or ""
    L+=[f"| {esc(e.get('text',''))} | {esc(norm(keep))} | {esc(norm(drop))} | {esc(entry_name(e))} |\n"]
 cmap={x["lang"]:x for x in aggregate(chars)}; langs={}
 for x in aggregate(words): langs[x["lang"]]={"name":x["name"],"word":x["count"],"char":cmap.get(x["lang"],{}).get("count",0),"file":x["file"]}
 for x in aggregate(chars):
  if x["lang"] not in langs: langs[x["lang"]]={"name":x["name"],"word":0,"char":x["count"],"file":x["file"]}
 shown={k:v for k,v in langs.items() if v["word"] or v["char"]}; pending=[v["name"] for k,v in sorted(langs.items()) if not v["word"] and not v["char"]]
 L+=[f"\n<details>\n<summary><b>🌐 各语言条数（{len(shown)} 种，点开看）</b></summary>\n\n","| 语言 | 词表 | 单字表 |\n| --- | ---: | ---: |\n"]
 L+=[f"| [{esc(v['name'])}]({v['file']}) | {fmt(v['word'])} | {fmt(v['char'])} |\n" for k,v in sorted(shown.items(),key=lambda kv:-(kv[1]["word"]+kv[1]["char"]))]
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
 index={"generated":date.today().isoformat(),"tool":"https://rock-ttml.github.io/ttml-editor/",
  "stats":{"word_langs":len(words),"word_entries":sum(x["count"] for x in words),"char_langs":len(chars),"char_entries":sum(x["count"] for x in chars),"contrib_files":len(contrib),"expected_langs":len(EXPECTED),"covered_langs":len([l for l in EXPECTED if l in have]),"missing_langs":[l for l in EXPECTED if l not in have],"word_char_conflicts":conflicts},
  "word_tables":words,"char_tables":chars}
 (ROOT/"data"/"index.json").write_text(json.dumps(index,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
 st=index["stats"]
 lines=["# 词库统计\n\n",f"更新：{index['generated']} · [← 返回 README](README.md) · [最新抓包日志](logs/fetch/latest.md) · [Actions](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n",
 f"- 词表：{len([x for x in aggregate(words) if x['count']])} 种语言 · {fmt(st['word_entries'])} 条\n- 单字表：{len(aggregate(chars))} 种语言 · {fmt(st['char_entries'])} 字\n- 覆盖：{st['covered_langs']}/{st['expected_langs']} 种注音语言，缺口 {len(st['missing_langs'])} 种（{'、'.join(st['missing_langs']) or '无'}）\n- 词表/单字表冲突：{st['word_char_conflicts']} 处（以词表为准，逐步核对）\n\n## 词表\n\n| 语言 | 代码 | 条数 | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} | [{x['file']}]({x['file']}) |\n" for x in sorted([x for x in aggregate(words) if x['count']],key=lambda x:-x['count'])]
 _pend=[x['name'] for x in aggregate(words) if not x['count']]
 if _pend: lines+=[f"\n已建表待积累：{'、'.join(_pend)}\n"]
 lines+=["\n## 单字表\n\n| 语言 | 代码 | 字数 | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {fmt(x['count'])} | [{x['file']}]({x['file']}) |\n" for x in sorted(aggregate(chars),key=lambda x:-x['count'])]
 (ROOT/"STATS.md").write_text("".join(lines),encoding="utf-8")
 update_readme(index,words,chars)
 print(json.dumps(index["stats"],ensure_ascii=False))
if __name__=="__main__": main()
