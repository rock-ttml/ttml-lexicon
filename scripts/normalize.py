#!/usr/bin/env python3
"""去重/规范化词表: trim、全小写、完全重复合并; 同词不同读音保留首条并报告冲突(不静默覆盖)。"""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def main():
 total_dup=total_conf=0
 for p in sorted((ROOT/"data").rglob("*.json")):
  if p.name=="index.json": continue
  d=json.loads(p.read_text(encoding="utf-8")); seen={}; out=[]
  for e in d["entries"]:
   e=dict(e); e["text"]=str(e["text"]).strip()
   if isinstance(e["roman"],str): e["roman"]=e["roman"].strip().lower()
   elif isinstance(e["roman"],list): e["roman"]=[str(r).strip().lower() for r in e["roman"]]
   if e["text"] in seen:
    if seen[e["text"]]==e["roman"]: total_dup+=1
    else: total_conf+=1; print(f"冲突保留首条 {p.relative_to(ROOT)} {e['text']}: {seen[e['text']]} vs {e['roman']}")
    continue
   seen[e["text"]]=e["roman"]; out.append(e)
  if len(out)!=len(d["entries"]):
   d["entries"]=out; d["count"]=len(out)
   p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
 print(f"完全重复合并 {total_dup}, 冲突保留首条 {total_conf}")
 return 0
if __name__=="__main__": sys.exit(main())
