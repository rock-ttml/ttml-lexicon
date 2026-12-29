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

def optimize_readme(check=False):
    p = ROOT / "README.md"; s = p.read_text(encoding="utf-8"); orig = s
    # 导航补齐：词库网页 + 统计（logo 已跳词库网页，文字入口也要有）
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
