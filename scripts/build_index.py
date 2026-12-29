#!/usr/bin/env python3
"""重建 data/index.json、STATS.md 与 README 自动展示段：条数、sha256、覆盖缺口、最近新增、优化变化。"""
import json, hashlib, re
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
EXPECTED=["yue","nan","hak","wuu","zhuji","sichuan","hsn","gan","cjy","dongbei","hmn","gumiao","zh","ja","ko","ru","uk","el","ar","he","th","hi","fa","mr","bg","sr","mk","be","vi","id","ms","tl","fr","de","es","pt","it","nl","sv","tr","pl","cs","da","fi","ro","hu"]
def scan(folder,prefix):
 out=[]
 for p in sorted(folder.glob("*.json")):
  if p.name=="index.json": continue
  raw=p.read_bytes(); d=json.loads(raw)
  out.append({"lang":d["lang"],"name":d.get("name",d["lang"]),"count":len(d.get("entries",[])),"file":f"{prefix}{p.name}","sha256":hashlib.sha256(raw).hexdigest()[:16],"bytes":len(raw)})
 return out
def norm(r): return " ".join(r) if isinstance(r,list) else str(r)

def esc(v): return str(v if v is not None else "").replace("|","\\|").replace("\n"," ")
def load_meta(name):
 try: return json.loads((ROOT/"data"/"meta"/name).read_text(encoding="utf-8"))
 except Exception: return {}
def readme_section(index,words,chars):
 st=index["stats"]; recent=load_meta("recent.json").get("entries",[])[:20]
 ch=load_meta("changes.json"); summ=ch.get("summary",{})
 pruned=ch.get("pruned",[])[:20]; resolved=ch.get("resolved",[])[:20]
 L=["<!-- lexicon-auto:start -->\n","## 词库一览（自动更新）\n\n",
 f"更新：{index['generated']} · 词表 {st['word_langs']} 种语言 {st['word_entries']} 条 · 单字表 {st['char_langs']} 种语言 {st['char_entries']} 字 · 覆盖 {st['covered_langs']}/{st['expected_langs']} 种注音语言 · [最新抓包日志](logs/fetch/latest.md) · [全部日志](logs/fetch/README.md) · [Actions](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n\n",
 "### 🆕 最近新增\n\n"]
 if recent:
  L+=["| 日期 | 语言 | 词 | 读音 | 来源 |\n| --- | --- | --- | --- | --- |\n"]
  L+=[f"| {esc(e.get('date',''))} | {esc(e.get('name') or e.get('lang',''))} | {esc(e.get('text',''))} | {esc(norm(e.get('roman','')))} | {esc(e.get('source',''))} |\n" for e in recent]
 else: L+=["暂无新增记录。\n"]
 L+=["\n### ✨ 优化变化\n\n",
 f"- 质量评分：{summ.get('entries_scored','-')} 条，均分 {summ.get('avg_score','-')}\n",
 f"- 淘汰低质：{summ.get('pruned_low_quality',len(pruned))} 条 · 冲突择优：{summ.get('conflicts_resolved_high_freq',len(resolved))} 处 · 词表/单字表冲突：{st['word_char_conflicts']} 处（以词表读音为准）\n"]
 for title,items in [("淘汰",pruned),("择优",resolved)]:
  if items:
   L+=[f"\n{title}明细（最近 {len(items)} 条）：\n\n| 语言 | 词 | 保留/结果 | 淘汰/备选 |\n| --- | --- | --- | --- |\n"]
   for e in items:
    keep=e.get("keep") or e.get("kept") or e.get("roman") or e.get("winner") or ""
    drop=e.get("drop") or e.get("dropped") or e.get("removed") or e.get("loser") or ""
    L+=[f"| {esc(e.get('name') or e.get('lang',''))} | {esc(e.get('text',''))} | {esc(norm(keep))} | {esc(norm(drop))} |\n"]
 if not pruned and not resolved: L+=["- 本次无淘汰/择优明细。\n"]
 # merged language counts
 cmap={x["lang"]:x for x in chars}; langs={}
 for x in words: langs[x["lang"]]={"name":x["name"],"word":x["count"],"char":cmap.get(x["lang"],{}).get("count",0),"file":x["file"]}
 for x in chars:
  if x["lang"] not in langs: langs[x["lang"]]={"name":x["name"],"word":0,"char":x["count"],"file":x["file"]}
 L+=["\n### 🌐 各语言条数\n\n| 语言 | 代码 | 词表 | 单字表 | 文件 |\n| --- | --- | ---: | ---: | --- |\n"]
 L+=[f"| {esc(v['name'])} | `{k}` | {v['word']} | {v['char']} | [{v['file']}]({v['file']}) |\n" for k,v in sorted(langs.items(),key=lambda kv:-(kv[1]["word"]+kv[1]["char"]))]
 if st["missing_langs"]: L+=[f"\n缺口语言（暂无种子，靠抓包/大模型补读/贡献积累）：{'、'.join(st['missing_langs'])}\n"]
 L+=["\n<!-- lexicon-auto:end -->\n"]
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
 f"- 词表：{st['word_langs']} 种语言 · {st['word_entries']} 条\n- 单字表：{st['char_langs']} 种语言 · {st['char_entries']} 字\n- 覆盖：{st['covered_langs']}/{st['expected_langs']} 种注音语言，缺口 {len(st['missing_langs'])} 种（{'、'.join(st['missing_langs']) or '无'}）\n- 词表/单字表冲突：{st['word_char_conflicts']} 处（以词表为准，逐步核对）\n\n## 词表\n\n| 语言 | 代码 | 条数 | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {x['count']} | [{x['file']}]({x['file']}) |\n" for x in sorted(words,key=lambda x:-x['count'])]
 lines+=["\n## 单字表\n\n| 语言 | 代码 | 字数 | 文件 |\n| --- | --- | ---: | --- |\n"]
 lines+=[f"| {x['name']} | `{x['lang']}` | {x['count']} | [{x['file']}]({x['file']}) |\n" for x in sorted(chars,key=lambda x:-x['count'])]
 (ROOT/"STATS.md").write_text("".join(lines),encoding="utf-8")
 update_readme(index,words,chars)
 print(json.dumps(index["stats"],ensure_ascii=False))
if __name__=="__main__": main()
