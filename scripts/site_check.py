#!/usr/bin/env python3
"""每日 23:59 站点自检优化修复日志(北京时间)。

查:页面链接/模板一致/数据完整/性能标记。能自动修的(模板不一致)
跑 optimize_pages --pages-only 修复后复检。无论有没有问题都写日志:
logs/site-check/latest.md + 按日归档 + data/meta/site-check.json(about 页展示)。
"""
import json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BJ = timezone(timedelta(hours=8))
now = datetime.now(BJ)
stamp = now.strftime("%Y-%m-%d %H:%M")
day = now.strftime("%Y-%m-%d")

issues, fixed, notes = [], [], []

def read(p):
    p = ROOT / p
    return p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""

index, about = read("index.html"), read("about.html")
if not index: issues.append("index.html 缺失")
if not about: issues.append("about.html 缺失")

# 模板一致:about 必须等于 optimize_pages 模板
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import optimize_pages as op
    if about != op.ABOUT_HTML:
        issues.append("about.html 与模板不一致")
except Exception as e:
    issues.append(f"模板导入失败: {e}")

# 性能/定版标记
for name, html, marks in [
    ("index", index, ["smooth-anim-20261230", "overflow-x:clip", "prefers-reduced-motion", "backdrop-filter"]),
    ("about", about, ["about-template-20261230", "no-longpress-20261230", "hide-scrollbar-20261230", "site-check-log"]),
]:
    for m in marks:
        if m not in html: issues.append(f"{name} 缺标记 {m}")

# 内部链接存在
for html_name, html in [("index", index), ("about", about)]:
    for href in re.findall(r'href="([^"#]+)"', html):
        if href.startswith(("http", "mailto:", "data:")): continue
        target = href.split("?")[0].rstrip("/") or "index.html"
        if target == ".": target = "index.html"
        if not (ROOT / target).exists():
            issues.append(f"{html_name} 内部链接失效: {href}")
    for src in re.findall(r'src="([^"]+)"', html):
        if src.startswith(("http", "data:")): continue
        if not (ROOT / src.split("?")[0]).exists():
            issues.append(f"{html_name} 资源缺失: {src}")

# 数据完整
try:
    idx = json.loads(read("data/index.json"))
    st = idx.get("stats", {})
    if not st.get("word_entries_dedup"): issues.append("index.json 词条统计为空")
    notes.append(f"词表 {st.get('word_entries_dedup','?')} 条 · {st.get('word_langs','?')} 种语言 · 数据日期 {idx.get('generated','?')}")
except Exception as e:
    issues.append(f"data/index.json 读取失败: {e}")
for f in ["data/meta/recent.json", "data/meta/changes.json"]:
    try: json.loads(read(f))
    except Exception: issues.append(f"{f} 不是有效 JSON")

# 自动修复:模板类问题跑 optimize_pages --pages-only 后复检
if issues:
    r = subprocess.run([sys.executable, "scripts/optimize_pages.py", "--pages-only"],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode == 0:
        about2 = read("about.html")
        try:
            if about2 == op.ABOUT_HTML and "about.html 与模板不一致" in issues:
                fixed.append("about.html 已按模板自愈修复")
                issues.remove("about.html 与模板不一致")
        except Exception: pass
        index2 = read("index.html")
        for m in ["smooth-anim-20261230"]:
            if m in index2 and f"index 缺标记 {m}" in issues:
                fixed.append(f"index 标记 {m} 已自愈")
                issues.remove(f"index 缺标记 {m}")

conclusion = "未发现问题" if not issues and not fixed else (
    "发现问题已自动修复" if fixed and not issues else "发现问题待处理")
entry = {"time": stamp, "conclusion": conclusion, "issues": issues, "fixed": fixed, "notes": notes}

# 历史记录(保留最近 30 次)
meta_p = ROOT / "data/meta/site-check.json"
history = []
if meta_p.exists():
    try: history = json.loads(meta_p.read_text(encoding="utf-8")).get("history", [])
    except Exception: history = []
history = [h for h in history if h.get("time") != stamp]
history.insert(0, entry)
history = history[:30]
meta_p.parent.mkdir(parents=True, exist_ok=True)
meta_p.write_text(json.dumps({"updated": stamp, "latest": entry, "history": history},
                             ensure_ascii=False, indent=1), encoding="utf-8")

lines = [f"# 站点自检日志 · {stamp}（北京时间）", "",
         f"结论：**{conclusion}**", ""]
for n in notes: lines.append(f"- {n}")
if fixed: lines += ["", "## 已自动修复"] + [f"- {x}" for x in fixed]
if issues: lines += ["", "## 待处理"] + [f"- {x}" for x in issues]
if not issues and not fixed:
    lines += ["", "页面链接、模板一致、数据完整、性能标记全部正常，未发现问题。"]
lines += ["", "## 最近记录", ""]
for h in history[:14]:
    lines.append(f"- {h['time']} · {h['conclusion']}")
text = "\n".join(lines) + "\n"
log_dir = ROOT / "logs/site-check"
log_dir.mkdir(parents=True, exist_ok=True)
(log_dir / "latest.md").write_text(text, encoding="utf-8")
(log_dir / f"{day}.md").write_text(text, encoding="utf-8")
print(text)
