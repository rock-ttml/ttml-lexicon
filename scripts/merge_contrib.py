#!/usr/bin/env python3
"""贡献进化闭环：把 contrib/*.json（工具一键贡献自动同步/手动 PR）并入正式词表 data/<lang>.json。

规则：只增不覆盖——已有词条读音不同记冲突（data/meta/contrib-conflicts.json）保留原读音，
靠自我升级/人工核对择优；无效条目（空、含中文标点、超长）跳过；roman 统一全小写。
并入后工具下次拉取 word_tables 即可用到；新增同步写 data/meta/recent.json 供展示。
幂等：重复运行新增 0。"""
import json, re
from datetime import datetime, timezone, timedelta
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def load(p, default):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return default

def main():
    added_all, conflicts = [], []
    for cp in sorted((ROOT / "contrib").glob("*.json")):
        d = load(cp, {})
        langs = d.get("langs", d) if isinstance(d, dict) else {}
        if not isinstance(langs, dict): continue
        for lang, table in sorted(langs.items()):
            if not isinstance(table, dict) or not re.fullmatch(r"[a-z][a-z0-9-]*", str(lang)): continue
            fp = ROOT / "data" / f"{lang}.json"
            doc = load(fp, {"lang": lang, "name": lang, "count": 0, "entries": []})
            entries = doc.get("entries", [])
            have = {e.get("text"): e.get("roman") for e in entries}
            new = []
            for text, roman in sorted(table.items()):
                text = str(text).strip(); roman = str(roman).strip().lower()
                if not text or not roman or len(text) > 24: continue
                if re.search(r"[，。！？、；：\u3400-\u9fff]", roman): continue
                if text in have:
                    if have[text] != roman:
                        conflicts.append({"lang": lang, "text": text, "keep": have[text],
                                          "contrib": roman, "from": cp.name})
                    continue
                e = {"text": text, "roman": roman, "source": f"contrib:{cp.stem}"}
                entries.append(e); have[text] = roman; new.append(e)
            if new:
                doc["entries"] = entries; doc["count"] = len(entries)
                fp.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
                added_all += [{"date": day, "lang": lang, "name": doc.get("name", lang),
                               "text": e["text"], "roman": e["roman"],
                               "source": e["source"], "type": "贡献新增"} for e in new]
    if added_all:
        rp = ROOT / "data" / "meta" / "recent.json"
        recent = load(rp, {"entries": []})
        recent["entries"] = (added_all + recent.get("entries", []))[:500]
        recent["updated"] = added_all[0]["date"]
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(recent, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if conflicts:
        kp = ROOT / "data" / "meta" / "contrib-conflicts.json"
        kp.parent.mkdir(parents=True, exist_ok=True)
        kp.write_text(json.dumps({"conflicts": conflicts}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"贡献并入：新增 {len(added_all)} 条 · 冲突保留原读音 {len(conflicts)} 处")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
