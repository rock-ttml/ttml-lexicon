#!/usr/bin/env python3
"""每日自检巡查：人话日志写 logs/self-check/latest.md（每天归档一份）。

查：翻译列简体中文覆盖（国际/方言分开、英文残留）、翻译样式问题、
四列表格与展示页自愈状态、数据完整性（索引一致/缓存一致）、
词汇增量与口语词占比、链接与展示页可达。
异常标严重程度并打印 ::warning:: 让工作流出警告；只有数据损坏级
（JSON 坏/索引条数对不上）才非零退出，其余不拖垮整链。
"""
import json, re, sys, urllib.request
from datetime import date, datetime, timezone, timedelta
def today_cst(): return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
CJK = re.compile(r"[\u4e00-\u9fff]")
DIALECTS = {"yue", "nan", "hak", "wuu", "suzhou", "shanghai", "shaoxing", "yuebai",
            "manjiang", "sichuan", "hsn", "gan", "cjy", "dongbei", "hmn", "gumiao", "zh"}


def load(p, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def main():
    day = today_cst()
    warns = []
    fatal = []
    tables = []
    for p in sorted((ROOT / "data").glob("*.json")):
        if p.name == "index.json":
            continue
        d = load(p)
        if d is None:
            fatal.append(f"{p.name} 不是合法 JSON")
            continue
        tables.append((p, d))

    def agg(sel):
        tot = zh = en = empty = 0
        for p, d in tables:
            if not sel(d.get("lang")):
                continue
            for e in d.get("entries", []):
                tot += 1
                g = str(e.get("gloss") or "").strip()
                if not g:
                    empty += 1
                elif CJK.search(g):
                    zh += 1
                else:
                    en += 1
        return tot, zh, en, empty

    intl = agg(lambda l: l not in DIALECTS)
    dial = agg(lambda l: l in DIALECTS)
    # 样式问题
    style = {"英文残留": 0, "过长": 0, "与原文重复": 0, "重复机翻腔": 0, "繁体残留": 0}
    try:
        import zhconv
        t2s = lambda s: zhconv.convert(s, "zh-cn")
    except Exception:
        t2s = lambda s: s
    for p, d in tables:
        for e in d.get("entries", []):
            g = str(e.get("gloss") or "").strip()
            if not g:
                continue
            if not CJK.search(g):
                style["英文残留"] += 1
            if len(g) > 80:
                style["过长"] += 1
            if g == str(e.get("text", "")).strip():
                style["与原文重复"] += 1
            if re.search(r"([\u4e00-\u9fff]{1,3})\1\1\1", g):
                style["重复机翻腔"] += 1
            if CJK.search(g) and t2s(g) != g:
                style["繁体残留"] += 1
    # 方言逐表
    dial_rows = []
    for p, d in tables:
        if d.get("lang") not in DIALECTS:
            continue
        es = d.get("entries", [])
        zh = sum(1 for e in es if CJK.search(str(e.get("gloss") or "")))
        en = sum(1 for e in es if str(e.get("gloss") or "").strip() and not CJK.search(str(e.get("gloss"))))
        dial_rows.append(f"{d.get('name', d.get('lang'))} 中文 {zh}/{len(es)}（{zh/len(es)*100:.0f}%）"
                         + (f"，英文残留 {en}" if en else "") + (f"，空 {len(es)-zh-en}" if len(es)-zh-en else ""))
    # 页面自愈状态
    html = (ROOT / "index.html").read_text(encoding="utf-8") if (ROOT / "index.html").exists() else ""
    page_checks = {
        "四列表头（原文|翻译|音译|语言）": "<th>原文</th><th>翻译</th><th>音译</th><th>语言</th>" in html,
        "语言列不断字（nowrap）": "td:last-child,th:last-child{white-space:nowrap" in html,
        "翻译列只显中文不回退英文": bool(re.search(r"transOf.*?\\u4e00-\\u9fff", html, re.S)),
    }
    # 数据完整性
    index = load(ROOT / "data" / "index.json", {})
    actual = sum(len(d.get("entries", [])) for p, d in tables)
    indexed = index.get("stats", {}).get("word_entries")
    cache = load(ROOT / "data" / "meta" / "gloss-zh-cache.json", {})
    cache_bad = sum(1 for v in cache.values() if v and not CJK.search(v))
    if indexed is not None and indexed != actual:
        fatal.append(f"索引词表条数 {indexed} 与实际 {actual} 对不上")
    # 词汇增量与口语占比（recent 最近新增）
    recent = load(ROOT / "data" / "meta" / "recent.json", {}).get("entries", [])
    form_of = 0
    try:
        from fetch_sources import FORM_OF
        form_of = sum(1 for e in recent if FORM_OF.match(str(e.get("gloss_en") or e.get("gloss") or "")))
    except Exception:
        pass
    # 链接可达（失败只警告，网络问题不算数据损坏）
    links = {}
    for name, url in [("展示页", "https://rock-ttml.github.io/ttml-lexicon/"),
                      ("仓库", "https://github.com/rock-ttml/ttml-lexicon")]:
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "ttml-lexicon-self-check"})
            with urllib.request.urlopen(req, timeout=15) as r:
                links[name] = f"{r.status} 可达"
        except Exception as e:
            links[name] = f"不可达（{e}）"
            warns.append(f"{name}链接不可达")

    if intl[2] or dial[2]:
        warns.append(f"英文释义残留 国际 {intl[2]} 方言 {dial[2]} 条")
    if style["繁体残留"]:
        warns.append(f"繁体残留 {style['繁体残留']} 条")
    for k, v in page_checks.items():
        if not v:
            warns.append(f"页面自愈缺失：{k}")

    def pct(zh, tot):
        return f"{zh/tot*100:.1f}%" if tot else "-"

    L = [f"# 每日巡查日志（{day}）\n",
         "[← 抓包日志](../fetch/latest.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)\n",
         f"今天把词库从头到尾查了一遍：翻译是不是简体中文、样式有没有毛病、"
         f"方言覆盖够不够、数据对不对得上、页面和链接能不能打开。"
         f"结论：{'有数据损坏级问题，必须处理' if fatal else '没有数据损坏' + ('，有 ' + str(len(warns)) + ' 项提醒' if warns else '，一切正常')}。\n",
         "## 翻译覆盖\n",
         f"国际语言共 {intl[0]:,} 条，简体中文释义 {intl[1]:,} 条（{pct(intl[1], intl[0])}），"
         f"英文残留 {intl[2]} 条，还没释义的 {intl[3]:,} 条（展示显示「—」，靠每日回填+翻译自动补）。",
         f"方言（含普通话）共 {dial[0]:,} 条，简体中文普通话释义 {dial[1]:,} 条（{pct(dial[1], dial[0])}），"
         f"英文残留 {dial[2]} 条，空 {dial[3]:,} 条。\n",
         "## 翻译样式\n",
         "样式问题计数：" + "、".join(f"{k} {v} 条" for k, v in style.items()) +
         "。低质译文每天由样式自优化限量重翻，术语靠缓存保证全库同一译法。\n",
         "## 方言\n",
         "；".join(dial_rows) + "。\n",
         "## 词汇增量与口语占比\n",
         f"最近新增记录 {len(recent)} 条，其中纯语法变形形式（属格/复数等）{form_of} 条"
         f"（{pct(form_of, len(recent))}，目标压在增量 10% 以内）；"
         f"抓包选词已按口语优先加权（日常口语/俚语标记优先，生僻书面与变形降权）。\n",
         "## 数据完整性\n",
         f"词表实际 {actual:,} 条，索引记录 {indexed} 条，{'一致' if indexed == actual else '不一致（严重）'}；"
         f"翻译缓存 {len(cache):,} 条，其中非中文缓存 {cache_bad} 条。"
         + ("数据损坏级问题：" + "；".join(fatal) if fatal else "没有发现数据损坏。") + "\n",
         "## 页面与链接\n",
         "；".join(f"{k}：{'正常' if v else '异常（提醒）'}" for k, v in page_checks.items()) + "。",
         "；".join(f"{k} {v}" for k, v in links.items()) + "。\n",
         "## 自动修了什么 / 还剩什么\n",
         "本轮巡查只检查不改数据；自动修复由每日链前面的抓包、释义回填、增量翻译、"
         "样式自优化和页面自愈完成。还剩的问题：" +
         ("；".join(warns) if warns else "无") +
         "。下一步工作流会自动处理：英文残留增量翻译、空释义回填、低质译文重翻、覆盖低的语言优先补。\n"]
    text = "\n".join(L)
    logdir = ROOT / "logs" / "self-check"
    logdir.mkdir(parents=True, exist_ok=True)
    (logdir / f"{day}.md").write_text(text, encoding="utf-8")
    (logdir / "latest.md").write_text(text, encoding="utf-8")
    print(text)
    for w in warns:
        print(f"::warning::自检提醒：{w}")
    for f in fatal:
        print(f"::error::自检数据损坏：{f}")
    return 1 if fatal else 0


if __name__ == "__main__":
    sys.exit(main())
