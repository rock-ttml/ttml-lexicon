#!/usr/bin/env python3
"""词库页面每日自动优化：重建索引/统计/README 一览，并整理展示页。

每天同步工作流在抓包、贡献并入、自我升级之后运行本脚本：
1. build_index 重建 data/index.json、STATS.md、README「词库一览」
   （最近新增去重、空表只列「已建表待积累」、数字千分位、吴语旧表合并展示）。
2. README 排版整理：导航补齐词库网页/统计入口、压缩多余空行、去行尾空格。
3. index.html 展示页：更新 meta description 与生成标记（统计随数据走），
   数据请求 no-store 防缓存旧统计；页面本身实时读 data/*.json。
幂等：同一天数据不变时重复运行不产生新改动。--check 只报告不写文件。
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

def tidy_md(text):
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"

NAV_BUTTONS = [
    ("工具站", "https://rock-ttml.github.io/ttml-editor/", "nav-tool.svg", "#fa2d48"),
    ("歌词库", "https://github.com/rock-ttml/ttml-lyrics", "nav-lyrics.svg", "#7dd3fc"),
    ("词库网页", "https://rock-ttml.github.io/ttml-lexicon/", "nav-lexicon.svg", "#fa2d48"),
    ("统计", "STATS.md", "nav-stats.svg", "#a1a1aa"),
    ("抓包日志", "logs/fetch/latest.md", "nav-fetch-log.svg", "#facc15"),
    ("巡查日志", "logs/self-check/latest.md", "nav-self-check.svg", "#4ade80"),
    ("Actions", "https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml", "nav-actions.svg", "#a1a1aa"),
]
def nav_svg(label, color):
    # 小尺寸胶囊 SVG 标签按钮:深色毛玻璃风与词库页一致,文字不溢出
    w = 34 + len(label) * 15 if any("\u4e00" <= c <= "\u9fff" for c in label) else 34 + len(label) * 8
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="30" viewBox="0 0 {w} 30">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="29" rx="14.5" fill="#1c1c24" fill-opacity="0.92" stroke="#ffffff" stroke-opacity="0.16"/>'
            f'<circle cx="15" cy="15" r="4" fill="{color}"/>'
            f'<text x="{w//2 + 7}" y="20" font-family="-apple-system,PingFang SC,Microsoft YaHei,sans-serif" '
            f'font-size="13" fill="#f5f5f7" text-anchor="middle">{label}</text></svg>\n')
def ensure_nav_buttons(check=False):
    changed = False
    for label, url, fname, color in NAV_BUTTONS:
        p = ROOT / "assets" / fname
        svg = nav_svg(label, color)
        if not p.exists() or p.read_text(encoding="utf-8") != svg:
            changed = True
            if not check:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(svg, encoding="utf-8")
    return changed
def nav_html():
    return " ".join(f'<a href="{url}"><img src="assets/{fname}" alt="{label}" height="30"></a>'
                    for label, url, fname, color in NAV_BUTTONS)

def optimize_readme(check=False):
    p = ROOT / "README.md"; s = p.read_text(encoding="utf-8"); orig = s
    ensure_nav_buttons(check)
    # 顶部导航:小胶囊 SVG 标签按钮(用户定版),纯文字链接自动升级不回退
    s = re.sub(r'<p align="center">AI 注音词库 · 中国方言与国际语言<br>\n.*?</p>',
               '<p align="center">AI 注音词库 · 中国方言与国际语言<br>\n' + nav_html() + '</p>',
               s, count=1, flags=re.S)
    # 导航补齐：词库网页 + 统计（logo 已跳词库网页，文字入口也要有）
    if ">巡查日志</a>" not in s:
        s = s.replace('<a href="logs/fetch/latest.md">抓包日志</a>',
                      '<a href="logs/fetch/latest.md">抓包日志</a> · '
                      '<a href="logs/self-check/latest.md">巡查日志</a>', 1)
    if ">词库网页</a>" not in s:
        s = s.replace('<a href="logs/fetch/latest.md">抓包日志</a>',
                      '<a href="https://rock-ttml.github.io/ttml-lexicon/">词库网页</a> · '
                      '<a href="STATS.md">统计</a> · <a href="logs/fetch/latest.md">抓包日志</a>', 1)
    s = tidy_md(s)
    if s != orig and not check: p.write_text(s, encoding="utf-8")
    return s != orig

def optimize_index_html(index, check=False):
    p = ROOT / "index.html"; s = p.read_text(encoding="utf-8"); orig = s
    st = index["stats"]
    desc = (f"TTML Lexicon AI 注音词库：中国方言与国际语言，{st.get('word_entries_dedup', st['word_entries']):,} 条词表（去重）、"
            f"{st.get('char_entries_dedup', st['char_entries']):,} 字单字表（去重），覆盖 {st['covered_langs']}/{st['expected_langs']} 种注音语言，"
            f"每天自动抓包与自我升级。更新 {index['generated']}。")
    meta = f'<meta name="description" content="{desc}">'
    if 'name="description"' in s:
        s = re.sub(r'<meta name="description" content="[^"]*">', meta, s, count=1)
    else:
        s = s.replace("<title>", meta + "<title>", 1)
    marker = f"<!-- lexicon-page-auto:{index['generated']} word={st.get('word_entries_dedup', st['word_entries'])} char={st.get('char_entries_dedup', st['char_entries'])} covered={st['covered_langs']}/{st['expected_langs']} -->"
    if "<!-- lexicon-page-auto:" in s:
        s = re.sub(r"<!-- lexicon-page-auto:[^>]*-->", marker, s, count=1)
    else:
        s = s.replace("</head>", marker + "</head>", 1)
    # 四列表格定版自愈：原文|翻译|音译|语言，每日工作流跑到这里自动保持，不回退旧三列
    for old_h, new_h in [
        ("<th>日期</th><th>语言</th><th>词</th><th>读音</th><th>来源</th>",
         "<th>原文</th><th>翻译</th><th>音译</th><th>语言</th>"),
        ("<th>词</th><th>读音</th><th>来源</th>",
         "<th>原文</th><th>翻译</th><th>音译</th><th>语言</th>"),
        ("<th>语言</th><th>词</th><th>读音</th><th>来源</th>",
         "<th>原文</th><th>翻译</th><th>音译</th><th>语言</th>"),
    ]:
        s = s.replace(old_h, new_h)
    # 翻译列自愈：只显示简体中文真释义，没有或非中文显示 —，
    # 绝不回退原文/英文冒充翻译（英文 gloss 由 translate_gloss_zh.py 译中）
    s = re.sub(r"// 翻译列:[^\n]*\n(?:const ZH_TEXT=new Set\(\[[^\]]*\]\);\n)?const transOf=\(e,lang\)=>\{[^}]*\};",
               lambda m: "// 翻译列:只显示简体中文真释义,没有或非中文显示 —,绝不回退原文/英文冒充翻译\nconst transOf=(e,lang)=>{const t=String(e.translation||e.gloss||e.meaning||'').trim();\n return t&&t!==String(e.text||'').trim()&&/[\\u4e00-\\u9fff]/.test(t)?t:'—'};", s)
    # 表格列宽自愈：语言列不逐字竖排（nowrap+日期小字单独一行），
    # 原文/翻译可断行、音译可断词，手机端四列可读
    if "td:last-child,th:last-child{white-space:nowrap" not in s:
        s = s.replace("th{color:#a1a1aa;font-weight:500}",
                      "th{color:#a1a1aa;font-weight:500}"
                      "td:nth-child(1),td:nth-child(2){word-break:break-word;overflow-wrap:anywhere}"
                      "td.roman{word-break:break-all}"
                      "td:last-child,th:last-child{white-space:nowrap;width:1%}"
                      "td:last-child .muted{display:block;white-space:nowrap;font-size:12px}", 1)
    # 词库加速镜像自愈:大陆免VPN,同源Pages超时回退jsDelivr/gh-proxy/raw
    if "lexicon-mirror-20261229" not in s:
        s = s.replace("async function j(u){const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw new Error(u);return r.json()}",
            "/* lexicon-mirror-20261229 大陆免VPN:同源Pages优先,超时回退jsDelivr/gh-proxy/raw */\n"
            "async function j(u){const bases=['','https://cdn.jsdelivr.net/gh/rock-ttml/ttml-lexicon@main/','https://gcore.jsdelivr.net/gh/rock-ttml/ttml-lexicon@main/','https://gh-proxy.com/https://raw.githubusercontent.com/rock-ttml/ttml-lexicon/main/','https://raw.githubusercontent.com/rock-ttml/ttml-lexicon/main/'];let err;for(const b of bases){try{const ctl=new AbortController();const to=setTimeout(()=>ctl.abort(),b?15000:8000);const r=await fetch(b+u,{cache:'no-store',signal:ctl.signal});clearTimeout(to);if(!r.ok)throw new Error(u);return await r.json()}catch(e){err=e}}throw err}")
    # 数据请求防缓存：每日更新后打开页面即是新统计，不吃旧缓存
    s = s.replace("const r=await fetch(u);", "const r=await fetch(u,{cache:'no-store'});")
    if not s.endswith("\n"): s += "\n"
    if s != orig and not check: p.write_text(s, encoding="utf-8")
    return s != orig

def main():
    check = "--check" in sys.argv
    if not check:
        import optimize_lexicon; optimize_lexicon.main()
        import build_char_tables; build_char_tables.main()
        import build_index; build_index.main()
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    changed = {"README.md": optimize_readme(check), "index.html": optimize_index_html(index, check)}
    # STATS.md 由 build_index 生成，这里只做排版整理
    sp = ROOT / "STATS.md"
    if sp.exists():
        s = sp.read_text(encoding="utf-8"); t = tidy_md(s)
        changed["STATS.md"] = t != s
        if t != s and not check: sp.write_text(t, encoding="utf-8")
    print(json.dumps({"generated": index["generated"], "stats": index["stats"],
                      "page_changed": changed, "check": check}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
