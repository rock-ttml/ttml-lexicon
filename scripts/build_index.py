#!/usr/bin/env python3
"""重建 data/index.json：条数、sha256、覆盖缺口、词表/单字表冲突统计。"""
import json, hashlib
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
 print(json.dumps(index["stats"],ensure_ascii=False))
if __name__=="__main__": main()
