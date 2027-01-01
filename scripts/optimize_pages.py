#!/usr/bin/env python3
"""词库页面每日自动优化：重建索引/统计/README 一览，并整理展示页。

每天同步工作流在抓包、贡献并入、自我升级之后运行本脚本：
1. build_index 重建 data/index.json、STATS.md、README「词库一览」
   （最近新增去重、空表只列「已建表待积累」、数字千分位、吴语旧表合并展示）。
2. README 排版整理：导航补齐词库网页/统计入口、压缩多余空行、去行尾空格。
3. index.html/about.html 展示页(about 以模板为准自愈)：更新 meta description 与生成标记（统计随数据走），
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
    ("大陆镜像", "https://modelscope.cn/studios/rockdev2003/ttml-lexicon", "nav-mirror.svg", "#4ade80"),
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

# README 折叠区定版自愈(2026-12-29):每日链/覆盖/镜像/manjiang 与授权来源逐源列清,
# 每日工作流跑到这里自动保持新版,不回退旧简版
README_SECTIONS_20261229 = {
    "每日抓包与自我升级": r'''<details>
<summary><b>每日抓包与自我升级</b></summary>

每天 **08:30**（北京时间）自动跑完整条链，不用人工干预：

| 步骤 | 做什么 |
|---|---|
| 扫歌词语种 | 扫描歌词库新出现的语言，自动建表并优先进化 |
| 广度抓包 | 157 种语言轮转，每日 12 种；按对应国家口语选词，日常高频、歌词常用、俚语优先，纯语法变形占比压到 10% 内 |
| 深度大扩 | 6 种重点语言深扩，单表封顶 12,000 条；粤语已封顶，低条数、零条表优先补 |
| 音乐元数据 · 公版诗 | MusicBrainz 艺人名读音入仓；普通话表达式续抓公版现代诗、小说、影视短句 |
| 贡献并入 | 贡献歌词自动传来的注音并入正式词表，只增不覆盖，冲突保留原读音 |
| 自我升级 | 质量评分 v2（来源 30 + 读音 30 + 中文释义 25 + 词频/文本 15），现均分 **75.2**；无效条目真淘汰，去重与垃圾清理计入择优；同字异读分类登记（合法多音、文白异读、疑似普通话混入标待核） |
| 翻译列简体中文化 | 国际语言与所有方言的翻译列统一为简体中文普通话释义；每日增量翻译新条目，样式自优化、自我进化：歌词化、口语化、精英化，像歌词能唱、顺口不机翻腔，语法说明保持清楚简洁；低质译文限量重翻，术语靠缓存保持一致 |
| 自检巡查 · 页面优化 | 重建统计索引，本页与词库网页自动更新；每日自检写人话巡查日志，异常标严重程度 |

**翻译列覆盖现状**

| 范围 | 简体中文释义覆盖 |
|---|---|
| 国际语言 | 92.1%（英文残留 0） |
| 中国方言（含普通话） | 95.3%（英文残留 0） |
| 闽南语 | 250 / 1,627，最低：罗马字条目源里无匹配释义，如实留空显示「—」，每日回填继续试 |

没有真释义就不显示，绝不拿原文或英文冒充翻译。

**加速镜像**：工具拉词表走大陆镜像链 jsDelivr → gcore → fastly → gh-proxy → raw 兜底，任一超时自动切下一个；新词条进镜像可能延迟数小时，索引 sha 校验防旧数据覆盖本机学习。

**命名**：蛮讲话是温州泰顺的，代码 `manjiang`（注音标签 `cdo-Latn`），不是诸暨话、也不是吴语。

- [最新抓包日志](logs/fetch/latest.md) · [全部抓包日志（每天一份）](logs/fetch/README.md) · [最新巡查日志](logs/self-check/latest.md)
- [词库统计](STATS.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)

</details>''',
    "授权与来源": r'''<details>
<summary><b>授权与来源</b></summary>

只抓授权明确的官方与第三方开放源，逐条在 `source` 字段标注来源，冲突以文件内标注为准。

| 来源 | 授权 | 用途 |
|---|---|---|
| 维基词典 kaikki.org | CC BY-SA 4.0 | 国际语言与方言词表、释义；苗语/古苗语白苗语 RPA 数据 |
| CC-CEDICT | CC BY-SA 4.0 | 普通话词表扩充、中文释义 |
| CC-Canto | CC BY-SA 3.0 | 粤语词表与单字表读音、释义（© Pleco Software，cccanto.org） |
| 汉字音典 MCPDict | MIT | 方言单字表 |
| 小学堂吴语资料库 | PDM（公有领域） | 吴语上海三林塘补字 |
| MusicBrainz 核心数据 | CC0 | 艺人名、别名读音；只取元数据，不取歌词、封面、音频、乐评 |
| 维基文库 | 公有领域 | 普通话表达式：只抓作者逝世满 50 年的公版现代诗、鸡汤、小说、影视短句，逐条标作者、作品、来源 |

- **不抓音乐软件歌词**：网易云、QQ 音乐等平台的歌词不抓取、不入仓，评估见 [docs/MUSIC-SOURCES.md](docs/MUSIC-SOURCES.md)；完整来源清单见 [docs/SOURCES.md](docs/SOURCES.md)。
- **翻译可追溯**：翻译列的简体中文释义由英文释义译成，原英文保留在 `gloss_en` 字段，可逐条核对、重翻。
- 其余种子词表随工具以 AGPL-3.0 发布；贡献词条默认 CC BY-SA 4.0，提 PR 即视为同意。

</details>''',
}
def ensure_readme_sections(s):
    for title, section in README_SECTIONS_20261229.items():
        s = re.sub(r"<details>\n<summary><b>" + title + r"</b></summary>.*?</details>",
                   lambda m, sec=section: sec, s, count=1, flags=re.S)
    return s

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
    s = ensure_readme_sections(s)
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
    # 展示页视觉定版自愈(2026-12-30):深色毛玻璃精简版,首屏只留 logo/标题/大数字/搜索/折叠卡
    # optimize 只更新 meta/标记,不覆盖页面结构;旧统计卡片网格与顶部链接行不得回流
    # 折叠区为自制抽屉(.drawer),不用原生 details;每日链不得回退
    s = s.replace('class="drawer glass open"', 'class="drawer glass"')
    # 动态模糊背景自愈(2026-12-30):预模糊渐变色块+transform缓慢漂移,
    # 不用大面积 backdrop-filter 实时模糊防掉帧;reduced-motion 关闭
    if "lexicon-bg-drift-20261230" not in s:
        s = s.replace("</style>",
            "/* lexicon-bg-drift-20261230 动态模糊背景:预模糊渐变色块+transform缓慢漂移,无实时backdrop大面积模糊 */\n"
            "body::before,body::after{content:'';position:fixed;inset:-25%;z-index:0;pointer-events:none;will-change:transform}\n"
            "body::before{background:radial-gradient(38% 30% at 22% 18%,rgba(250,45,72,.20),transparent 70%),radial-gradient(34% 28% at 82% 12%,rgba(59,91,219,.18),transparent 70%);animation:bgDrift1 26s ease-in-out infinite alternate}\n"
            "body::after{background:radial-gradient(36% 30% at 78% 82%,rgba(124,58,237,.15),transparent 70%),radial-gradient(30% 26% at 15% 88%,rgba(250,45,72,.10),transparent 70%);animation:bgDrift2 32s ease-in-out infinite alternate}\n"
            "@keyframes bgDrift1{from{transform:translate3d(-2%,-1%,0) scale(1)}to{transform:translate3d(3%,2.5%,0) scale(1.08)}}\n"
            "@keyframes bgDrift2{from{transform:translate3d(2%,1.5%,0) scale(1.06)}to{transform:translate3d(-3%,-2%,0) scale(1)}}\n"
            ".wrap{position:relative;z-index:1}\n"
            "@media(prefers-reduced-motion:reduce){body::before,body::after{animation:none}}\n"
            "</style>", 1)
    # 下拉菜单层叠自愈(2026-12-30):抽屉毛玻璃(backdrop-filter)自成层叠上下文,
    # 后写的抽屉会盖住搜索区里的菜单;搜索区抬到最高层,菜单实色深底不透,
    # 「全部」箭头 22px 圆形底 chevron 与抽屉同款
    if "scope-menu-fix-20261230" not in s:
        s = s.replace("</style>",
            "/* scope-menu-fix-20261230 下拉最高层+实色底+圆圈箭头同抽屉 */\n"
            ".search{position:relative;z-index:60}\n"
            "#result,.drawer{position:relative;z-index:1}\n"
            ".scopewrap{z-index:61}\n"
            ".scopemenu{z-index:999;background:#1c1c24;backdrop-filter:none;-webkit-backdrop-filter:none}\n"
            ".scopebtn .chev{width:22px;height:22px;background:rgba(255,255,255,.1);"
            "border:1px solid rgba(255,255,255,.28);border-radius:50%}\n"
            "</style>", 1)
    # 统计行对齐自愈(2026-12-30):拆两行均衡、日期 nowrap 不被拆行,卡片左右边距一致
    s = s.replace(".statline{text-align:center;color:#8e8e96;font-size:13px;margin:8px 0 22px}",
                  ".statline{text-align:center;color:#8e8e96;font-size:13px;line-height:1.75;margin:10px 0 22px}.statline span{white-space:nowrap}")
    s = s.replace("种语言 · 单字", "种语言</span> · <span>单字")
    s = s.replace("字 · 注音覆盖", "字</span><br><span>注音覆盖")
    s = s.replace(" · 更新 ${esc(idx.generated)}</div>", "</span> · <span>更新 ${esc(idx.generated)}</span></div>")
    s = s.replace('<div class="statline">${tables', '<div class="statline"><span>${tables')
    # 大数字描述简化自愈(2026-12-30):首屏只留「N 种语言」「更新 MM-DD」两胶囊,
    # 单字/注音覆盖不占首屏(抽屉与统计页仍有),旧两行灰字不得回流
    s = re.sub(r'<div class="statline">.*?</div>`;', lambda m: '<div class="statcaps"><span class="statcap">${tables.filter(t=>t.count>0).length} 种语言</span><span class="statcap" id="updateCap">${capRecent(st.recent_count)}</span></div>`;', s, count=1)
    if "statcaps-20261230" not in s:
        s = s.replace("</style>",
            "/* statcaps-20261230 大数字下只留两胶囊:语言数+更新日期,单字/覆盖不占首屏 */\n"
            ".statcaps{display:flex;justify-content:center;gap:8px;margin:12px 0 22px;flex-wrap:nowrap}\n"
            ".statcap{white-space:nowrap;color:#c7c7cc;font-size:12.5px;border:1px solid rgba(255,255,255,.12);"
            "background:rgba(255,255,255,.055);border-radius:999px;padding:5px 13px;"
            "font-variant-numeric:tabular-nums}\n"
            "</style>", 1)
    # 毛玻璃v2自愈(2026-12-30):无边框无高光,只靠半透明底色区分
    if "glass-v2-20261230" not in s:
        s = s.replace("</style>",
            "/* glass-v2-20261230 无边框无高光:只靠半透明底色与背景区分,干净 */\n"
            ".glass{background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,.03) 55%,rgba(255,255,255,.05));border:0;box-shadow:0 16px 38px rgba(0,0,0,.28);}\n"
            ".scopebtn,.chip,footer a,.statcap{background:rgba(255,255,255,.07);border:0;box-shadow:none}\n"
            ".scopebtn .chev,.drawer .chev{border:0;background:rgba(255,255,255,.09 ) }\n"
            ".chip.on{background:#fa2d48}\n"
            "</style>", 1)
    # 性能+胶囊自愈(2026-12-30):胶囊「更新 MM-DD · 新增 N 条」(recent_count 真实数,
      # build_index 写入 stats);首屏只拉 index,最近新增/优化变化展开抽屉才加载,
      # 芯片 idle 建,搜索防抖300ms+并行6表+旧结果丢弃,无 backdrop 实时模糊防卡
    s = s.replace('<span class="statcap">更新 ${esc(String(idx.generated).slice(5))}</span>',
                  '<span class="statcap" id="updateCap">${capRecent(st.recent_count)}</span>')
    if "lexicon-perf-20261230" not in s:
        s = s.replace("</style>",
            "/* lexicon-perf-20261230 性能:无backdrop实时模糊,抽屉离屏跳过渲染,背景切后台暂停 */\n"
            ".drawer{content-visibility:auto;contain-intrinsic-size:auto 64px}\n"
            "body.bgpause::before,body.bgpause::after{animation-play-state:paused}\n"
            "</style>", 1)
    # 红标签角标自愈(2026-12-30):500条红标签在总条数右上角,抽屉标题旁不重复
    s = s.replace('最近新增 <span class="badge" id="recentCount"></span>', '最近新增')
    s = s.replace('`<b>${fmt(st.word_entries_dedup??st.word_entries)}</b>',
                  '`<span class="totalnum"><b>${fmt(st.word_entries_dedup??st.word_entries)}</b><span class="badge" id="recentCount"></span></span>')
    if "badge-corner-20261230" not in s:
        s = s.replace("</style>",
            "/* badge-corner-20261230 红标签移总条数右上角小角标,抽屉标题旁不重复 */\n"
            "html,body{overflow-x:clip}\n"
            ".totalnum{position:relative;display:inline-block;max-width:100%}\n"
            ".totalnum:has(.badge:not(:empty)){padding-right:66px}\n"
            ".totalnum .badge{position:absolute;top:4px;right:0;white-space:nowrap}\n"
            ".totalnum .badge:empty{display:none}\n"
            "@media(max-width:420px){.totalnum:has(.badge:not(:empty)){padding-right:58px}.totalnum .badge{padding:1px 7px;font-size:11px}}\n"
            "</style>", 1)
    # 角标溢出自愈(2026-12-30):旧 left:100% 角标超屏,收进容器内右对齐
    if "badge-inside-20261230" not in s:
        s = s.replace(".totalnum{position:relative;display:inline-block}",
                      "html,body{overflow-x:clip}\n.totalnum{position:relative;display:inline-block;max-width:100%}\n.totalnum:has(.badge:not(:empty)){padding-right:66px}")
        s = s.replace(".totalnum .badge{position:absolute;top:4px;left:100%;margin-left:8px;white-space:nowrap}",
                      ".totalnum .badge{position:absolute;top:4px;right:0;white-space:nowrap}")
        s = s.replace("@media(max-width:420px){.totalnum .badge{margin-left:5px;padding:1px 7px;font-size:11px}}",
                      "@media(max-width:420px){.totalnum:has(.badge:not(:empty)){padding-right:58px}.totalnum .badge{padding:1px 7px;font-size:11px}}")
        s = s.replace("/* badge-corner-20261230", "/* badge-inside-20261230 角标收进数字容器内右对齐,窄屏不超边不横滚 */\n/* badge-corner-20261230", 1)
    # 重力感应自愈(2026-12-30):logo到总条数小幅视差,权限点击授权,reduced-motion静止
    if "gravity-20261230" not in s:
        s = s.replace("</style>", '/* gravity-20261230 重力感应视差:logo/标题/大数字/背景小幅跟随,不晕不卡 */\n:root{--gx:0;--gy:0}\nheader img{transform:translate3d(calc(var(--gx)*6px),calc(var(--gy)*4px),0)}\nheader h1{transform:translate3d(calc(var(--gx)*3px),calc(var(--gy)*2px),0)}\nheader .sub{transform:translate3d(calc(var(--gx)*2px),calc(var(--gy)*1.5px),0)}\n.totalnum{transform:translate3d(calc(var(--gx)*4px),calc(var(--gy)*2.5px),0)}\n@media(prefers-reduced-motion:reduce){header img,header h1,header .sub,.totalnum{transform:none}}\n' + "</style>", 1)
        s = s.replace("translate3d(-2%,-1%,0)", "translate3d(calc(-2% + var(--gx)*14px),calc(-1% + var(--gy)*10px),0)")
        s = s.replace("translate3d(3%,2.5%,0)", "translate3d(calc(3% + var(--gx)*14px),calc(2.5% + var(--gy)*10px),0)")
        s = s.replace("translate3d(2%,1.5%,0)", "translate3d(calc(2% - var(--gx)*10px),calc(1.5% - var(--gy)*8px),0)")
        s = s.replace("translate3d(-3%,-2%,0)", "translate3d(calc(-3% - var(--gx)*10px),calc(-2% - var(--gy)*8px),0)")
        s = s.replace("</body>", "<script>/* gravity-20261230 */\n(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('DeviceOrientationEvent'in window))return;\nlet bx=null,by=null,tx=0,ty=0,cx=0,cy=0,raf=0;\nconst clamp=v=>Math.max(-1,Math.min(1,v));\nfunction loop(){cx+=(tx-cx)*.06;cy+=(ty-cy)*.06;document.documentElement.style.setProperty('--gx',cx.toFixed(3));document.documentElement.style.setProperty('--gy',cy.toFixed(3));if(Math.abs(tx-cx)>.001||Math.abs(ty-cy)>.001)raf=requestAnimationFrame(loop);else raf=0}\nfunction on(e){if(e.gamma==null||e.beta==null)return;if(bx===null){bx=e.gamma;by=e.beta}tx=clamp((e.gamma-bx)/18);ty=clamp((e.beta-by)/18);if(!raf&&!document.hidden)raf=requestAnimationFrame(loop)}\nfunction start(){addEventListener('deviceorientation',on,{passive:true})}\nif(typeof DeviceOrientationEvent.requestPermission==='function'){const ask=()=>{DeviceOrientationEvent.requestPermission().then(r=>{if(r==='granted')start()}).catch(()=>{})};addEventListener('click',ask,{once:true})}else start();\n})();\n</script>" + "</body>", 1)
    # 多色模糊球物理背景自愈(2026-12-30):预模糊精灵+重力感应滚动堆积/碰撞边界,
    # 低透明保可读,切后台暂停,reduced-motion静止,静止休眠不卡
    if "gravity-balls-20261230" not in s:
        s = s.replace("</style>", '/* gravity-balls-20261230 多色模糊球物理背景:预模糊精灵+重力/碰撞,低透明保可读,不卡 */\n#bgBalls{position:fixed;inset:0;z-index:0;pointer-events:none}\n' + "</style>", 1)
        s = s.replace("<body>", '<body><canvas id="bgBalls" aria-hidden="true"></canvas>', 1)
        s = s.replace("</body>", "<script>/* gravity-balls-20261230 多色模糊球:物理重力感应滚动堆积,预模糊精灵无实时filter,切后台暂停,reduced-motion静止 */\n(()=>{const cv=document.getElementById('bgBalls');if(!cv)return;const ctx=cv.getContext('2d');\nconst reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;\nconst COLORS=[[255,59,48],[10,132,255],[191,90,242],[64,224,208],[255,159,10],[255,100,180],[100,210,255],[48,209,88]];\nconst sprites=COLORS.map(c=>{const s=document.createElement('canvas');s.width=s.height=256;const g=s.getContext('2d');\n const gr=g.createRadialGradient(128,128,0,128,128,128);\n gr.addColorStop(0,`rgba(${c[0]},${c[1]},${c[2]},.52)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.34)`);\n gr.addColorStop(.78,`rgba(${c[0]},${c[1]},${c[2]},.13)`);gr.addColorStop(1,`rgba(${c[0]},${c[1]},${c[2]},0)`);\n g.fillStyle=gr;g.fillRect(0,0,256,256);return s});\nlet W=0,H=0,balls=[],gx=0,gy=300,hasSensor=false,raf=0,last=0,settled=0;\nfunction resize(){const dpr=Math.min(devicePixelRatio||1,1.5);W=innerWidth;H=innerHeight;\n cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+'px';cv.style.height=H+'px';ctx.setTransform(dpr,0,0,dpr,0,0);\n for(const b of balls){b.x=Math.max(b.r,Math.min(W-b.r,b.x));b.y=Math.max(b.r,Math.min(H-b.r,b.y))}draw()}\nfunction init(){const n=Math.max(10,Math.min(16,Math.round(innerWidth*innerHeight/52000)));balls=[];\n for(let i=0;i<n;i++){const r=34+Math.random()*62;balls.push({x:r+Math.random()*Math.max(1,innerWidth-2*r),\n  y:r+Math.random()*Math.max(1,innerHeight*.7),vx:(Math.random()-.5)*60,vy:(Math.random()-.5)*40,r,\n  s:sprites[i%sprites.length]})}}\nfunction draw(){ctx.clearRect(0,0,W,H);ctx.globalCompositeOperation='lighter';\n for(const b of balls){const d=b.r*2.6;ctx.drawImage(b.s,b.x-d/2,b.y-d/2,d,d)}\n ctx.globalCompositeOperation='source-over'}\nfunction step(t){raf=0;if(document.hidden)return;const dt=Math.min(.033,last?(t-last)/1000:.016);last=t;\n if(!hasSensor)gx=Math.sin(t/4200)*36; // 无传感器:微风轻晃,不死堆\n let energy=0;\n for(const b of balls){b.vx+=gx*dt;b.vy+=gy*dt;const drag=Math.pow(.55,dt);b.vx*=drag;b.vy*=drag;\n  b.x+=b.vx*dt;b.y+=b.vy*dt;\n  if(b.x<b.r){b.x=b.r;b.vx=Math.abs(b.vx)*.72}if(b.x>W-b.r){b.x=W-b.r;b.vx=-Math.abs(b.vx)*.72}\n  if(b.y<b.r){b.y=b.r;b.vy=Math.abs(b.vy)*.72}\n  if(b.y>H-b.r){b.y=H-b.r;b.vy=-Math.abs(b.vy)*.68;b.vx*=Math.pow(.12,dt)} // 落地滚动摩擦\n  energy+=b.vx*b.vx+b.vy*b.vy}\n for(let i=0;i<balls.length;i++)for(let j=i+1;j<balls.length;j++){const a=balls[i],b=balls[j];\n  let dx=b.x-a.x,dy=b.y-a.y;const min=(a.r+b.r)*.82,d2=dx*dx+dy*dy;\n  if(d2>min*min||d2===0)continue;const d=Math.sqrt(d2);dx/=d;dy/=d;const push=(min-d)/2;\n  a.x-=dx*push;a.y-=dy*push;b.x+=dx*push;b.y+=dy*push;\n  const rvx=b.vx-a.vx,rvy=b.vy-a.vy,vn=rvx*dx+rvy*dy;\n  if(vn<0){const imp=-vn*.78;a.vx-=imp*dx;a.vy-=imp*dy;b.vx+=imp*dx;b.vy+=imp*dy}}\n draw();\n settled=energy<balls.length*9?settled+1:0;\n if(settled<25)raf=requestAnimationFrame(step);else last=0} // 静止休眠,倾斜再唤醒\nfunction wake(){settled=0;if(!raf&&!document.hidden&&!reduced){last=0;raf=requestAnimationFrame(step)}}\nfunction on(e){if(e.gamma==null||e.beta==null)return;hasSensor=true;const G=620,rad=Math.PI/180;\n const tx=G*Math.sin(e.gamma*rad),ty=G*Math.sin(Math.max(-90,Math.min(90,e.beta))*rad);gx+=(tx-gx)*.45;gy+=(ty-gy)*.45;wake()}\nfunction start(){addEventListener('deviceorientation',on,{passive:true})}\ninit();resize();addEventListener('resize',()=>{resize();wake()},{passive:true});\ndocument.addEventListener('visibilitychange',()=>{if(document.hidden){if(raf)cancelAnimationFrame(raf);raf=0;last=0}else wake()});\nif(reduced){draw();return}\nwake();\nif('DeviceOrientationEvent'in window){\n if(typeof DeviceOrientationEvent.requestPermission==='function'){\n  addEventListener('click',()=>DeviceOrientationEvent.requestPermission().then(r=>{if(r==='granted')start()}).catch(()=>{}),{once:true});\n }else start()}\n})();\n</script>" + "</body>", 1)
    # 真毛玻璃+白天黑夜自愈(2026-12-30):backdrop只用卡片透多色球,无描边无高光;
    # prefers-color-scheme浅色毛玻璃+彩球/深色,切换平滑,白天彩球正常合成不洗白
    if "glass-frost-20261230" not in s:
        s = s.replace("</style>", '/* glass-frost-20261230 真毛玻璃:backdrop只用卡片透多色球,无描边无高光,文字清晰; scheme-auto-20261230 白天黑夜自动适配 */\nbody,.glass,.drawer>button,.search input,.scopebtn,.chip,footer a,.statcap,.scopemenu{transition:background-color .5s ease,color .5s ease}\n.glass{background:linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.04) 55%,rgba(255,255,255,.06));border:0;box-shadow:0 16px 38px rgba(0,0,0,.28);backdrop-filter:blur(18px) saturate(170%);-webkit-backdrop-filter:blur(18px) saturate(170%);content-visibility:visible}\n@media(prefers-color-scheme:light){\n body{background:radial-gradient(120% 60% at 50% -10%,#ffe4ea 0%,#f2f2f7 55%);color:#1c1c1e}\n .sub,.total>span,.muted,th,footer{color:#636366}\n .glass{background:linear-gradient(160deg,rgba(255,255,255,.55),rgba(255,255,255,.32) 55%,rgba(255,255,255,.42));box-shadow:0 16px 38px rgba(60,40,80,.14)}\n .drawer>button,.search input,.scopebtn,.chip,footer a{color:#1c1c1e}\n .search input::placeholder{color:#8e8e93}\n .scopebtn,.chip,footer a,.statcap{background:rgba(255,255,255,.5);color:#3a3a3c}\n .scopebtn .chev,.drawer .chev{background:rgba(0,0,0,.06)}\n .scopemenu{background:#ffffff;color:#1c1c1e;box-shadow:0 18px 44px rgba(60,40,80,.2)}\n .scopemenu button{color:#1c1c1e}.scopemenu button small{color:#8e8e93}\n .scopemenu button.on{background:rgba(250,45,72,.12);color:#1c1c1e}\n td,th{border-bottom-color:rgba(0,0,0,.07)}\n .roman{color:#0369a1}\n .empty{color:#636366}\n}\n' + "</style>", 1)
        s = s.replace("<title>", '<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f2f2f7"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0b0b10">' + "<title>", 1)
        s = s.replace("ctx.globalCompositeOperation='lighter';",
                      "ctx.globalCompositeOperation=matchMedia('(prefers-color-scheme: light)').matches?'source-over':'lighter';", 1)
        s = s.replace("document.addEventListener('visibilitychange',()=>{if(document.hidden)",
                      "matchMedia('(prefers-color-scheme: light)').addEventListener?.('change',()=>{draw();wake()});\n"
                      "document.addEventListener('visibilitychange',()=>{if(document.hidden)", 1)
    # 高明度球+高灵敏度自愈(2026-12-30):鲜亮色/高不透明,G620轻倾明显滚动低通不抖
    if "bright-balls-20261230" not in s:
        s = s.replace('const COLORS=[[250,45,72],[59,91,219],[124,58,237],[45,212,191],[250,204,21],[244,114,182],[56,189,248]];', 'const COLORS=[[255,59,48],[10,132,255],[191,90,242],[64,224,208],[255,159,10],[255,100,180],[100,210,255],[48,209,88]];')
        s = s.replace(',.34)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.20)`);', ',.52)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.34)`);')
        s = s.replace(',.07)`);gr.addColorStop(1,', ',.13)`);gr.addColorStop(1,')
        s = s.replace('const G=340,rad=Math.PI/180;', 'const G=620,rad=Math.PI/180;')
        s = s.replace('gx=G*Math.sin(e.gamma*rad);gy=G*Math.sin(Math.max(-90,Math.min(90,e.beta))*rad);wake()', 'const tx=G*Math.sin(e.gamma*rad),ty=G*Math.sin(Math.max(-90,Math.min(90,e.beta))*rad);gx+=(tx-gx)*.45;gy+=(ty-gy)*.45;wake()')
        s = s.replace('const drag=Math.pow(.35,dt);', 'const drag=Math.pow(.55,dt);')
        s = s.replace('if(settled<50)raf=requestAnimationFrame(step);', 'if(settled<25)raf=requestAnimationFrame(step);')
        s = s.replace("</style>", '/* bright-balls-20261230 高明度鲜亮球+高灵敏度重力:轻倾明显滚动,低通平滑不抖 */\n' + "</style>", 1)
    # 弹力球自愈(2026-12-30):球放大减少不规则,高弹力碰撞+轻微形变,球色干净通透不脏
    if "bouncy-balls-20261230" not in s:
        s = s.replace('gr.addColorStop(0,`rgba(${c[0]},${c[1]},${c[2]},.52)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.34)`);', 'gr.addColorStop(0,`rgba(${c[0]},${c[1]},${c[2]},.40)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.24)`);', 1)
        s = s.replace('gr.addColorStop(.78,`rgba(${c[0]},${c[1]},${c[2]},.13)`);', 'gr.addColorStop(.78,`rgba(${c[0]},${c[1]},${c[2]},.08)`);', 1)
        s = s.replace('function init(){const n=Math.max(10,Math.min(16,Math.round(innerWidth*innerHeight/52000)));balls=[];\n for(let i=0;i<n;i++){const r=34+Math.random()*62;balls.push({x:r+Math.random()*Math.max(1,innerWidth-2*r),\n  y:r+Math.random()*Math.max(1,innerHeight*.7),vx:(Math.random()-.5)*60,vy:(Math.random()-.5)*40,r,\n  s:sprites[i%sprites.length]})}}', 'function init(){const n=Math.max(6,Math.min(9,Math.round(innerWidth*innerHeight/115000)));balls=[];\n for(let i=0;i<n;i++){const r=52+Math.pow(Math.random(),1.5)*96;balls.push({x:r+Math.random()*Math.max(1,innerWidth-2*r),\n  y:r+Math.random()*Math.max(1,innerHeight*.7),vx:(Math.random()-.5)*90,vy:(Math.random()-.5)*60,r,\n  sx:.84+Math.random()*.34,sy:.84+Math.random()*.34,rot:Math.random()*6.28,vr:(Math.random()-.5)*.5,q:0,qv:0,qa:0,\n  s:sprites[(i*3+((Math.random()*sprites.length)|0))%sprites.length]})}}', 1)
        s = s.replace("function draw(){ctx.clearRect(0,0,W,H);ctx.globalCompositeOperation=matchMedia('(prefers-color-scheme: light)').matches?'source-over':'lighter';\n for(const b of balls){const d=b.r*2.6;ctx.drawImage(b.s,b.x-d/2,b.y-d/2,d,d)}\n ctx.globalCompositeOperation='source-over'}", "function draw(){ctx.clearRect(0,0,W,H);ctx.globalCompositeOperation='source-over';\n for(const b of balls){const d=b.r*2.6;ctx.save();ctx.translate(b.x,b.y);ctx.rotate(b.qa);ctx.scale((1-b.q)*b.sx,(1+b.q*.65)*b.sy);ctx.rotate(b.rot-b.qa);ctx.drawImage(b.s,-d/2,-d/2,d,d);ctx.restore()}}", 1)
        s = s.replace('const drag=Math.pow(.55,dt);', 'const drag=Math.pow(.74,dt);b.qv+=(-b.q*190-b.qv*9)*dt;b.q+=b.qv*dt;b.rot+=b.vr*dt;', 1)
        s = s.replace('if(b.x<b.r){b.x=b.r;b.vx=Math.abs(b.vx)*.72}if(b.x>W-b.r){b.x=W-b.r;b.vx=-Math.abs(b.vx)*.72}', 'if(b.x<b.r){b.x=b.r;hit(b,0,Math.abs(b.vx));b.vx=Math.abs(b.vx)*.9}if(b.x>W-b.r){b.x=W-b.r;hit(b,0,Math.abs(b.vx));b.vx=-Math.abs(b.vx)*.9}', 1)
        s = s.replace('if(b.y<b.r){b.y=b.r;b.vy=Math.abs(b.vy)*.72}', 'if(b.y<b.r){b.y=b.r;hit(b,1.57,Math.abs(b.vy));b.vy=Math.abs(b.vy)*.9}', 1)
        s = s.replace('if(b.y>H-b.r){b.y=H-b.r;b.vy=-Math.abs(b.vy)*.68;b.vx*=Math.pow(.12,dt)}', 'if(b.y>H-b.r){b.y=H-b.r;hit(b,1.57,Math.abs(b.vy));b.vy=-Math.abs(b.vy)*.88;b.vx*=Math.pow(.4,dt)}', 1)
        s = s.replace('if(vn<0){const imp=-vn*.78;a.vx-=imp*dx;a.vy-=imp*dy;b.vx+=imp*dx;b.vy+=imp*dy}', 'if(vn<0){const imp=-vn*.95;a.vx-=imp*dx;a.vy-=imp*dy;b.vx+=imp*dx;b.vy+=imp*dy;hit(a,Math.atan2(dy,dx),-vn);hit(b,Math.atan2(dy,dx),-vn)}', 1)
        s = s.replace("function step(t){", "function hit(b,ang,sp){if(sp>90){b.qa=ang;b.q=Math.min(.24,sp/1500);b.qv=0}}\nfunction step(t){", 1)
        s = s.replace("</style>", "/* bouncy-balls-20261230 球放大减少不规则高弹力形变,球色干净通透不脏 */\n</style>", 1)
    # 菜单毛玻璃自愈(2026-12-30):下拉半透明透球色,白天黑夜都透文字清晰
    if "menu-glass-20261230" not in s:
        s = s.replace("</style>", '/* menu-glass-20261230 下拉菜单毛玻璃半透明透球色,白天黑夜都透文字清晰 */\n.scopemenu{background:rgba(28,28,36,.52);backdrop-filter:blur(20px) saturate(180%);-webkit-backdrop-filter:blur(20px) saturate(180%)}\n@media(prefers-color-scheme:light){.scopemenu{background:rgba(255,255,255,.42)}}\n' + "</style>", 1)
    # 关于我们单独放自愈(2026-12-30):页脚按钮说明收进关于我们抽屉
    if "about-only-20261230" not in s:
        s = re.sub(r"<footer>.*?</footer>\n?", "", s, count=1, flags=re.S)
        s = s.replace('<a href="https://github.com/rock-ttml">组织主页</a>\n</div>', '<a href="https://github.com/rock-ttml">组织主页</a>\n' + '<div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:8px"><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon">GitHub 仓库</a><a class="chip" href="https://rock-ttml.github.io/ttml-editor/">TTML Editor</a><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon/blob/main/STATS.md">统计</a><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon/blob/main/logs/fetch/latest.md">抓包日志</a></div><div style="margin-top:10px">每天 08:30 自动抓包与自我升级 · 来源见仓库授权说明</div>' + '\n</div>', 1)
        s = s.replace("</style>", "/* about-only-20261230 页脚按钮说明收进关于我们,页脚只留关于我们入口 */\n</style>", 1)
    if "badge-tight-20261230" not in s:
        s = s.replace("</style>", '/* badge-tight-20261230 红角标紧贴数字右上角,整体居中胶囊行对齐 */\n.totalnum:has(.badge:not(:empty)){padding-right:46px}\n.totalnum .badge{top:6px;right:0}\n.statcaps{justify-content:center;align-items:center}\n@media(max-width:420px){.totalnum:has(.badge:not(:empty)){padding-right:42px}}\n' + "</style>", 1)
    if "total-unit-roll-20261230" not in s:
        s = s.replace('$(\'stats\').innerHTML=`<span class="totalnum"><b>${fmt(st.word_entries_dedup??st.word_entries)}</b><span class="badge" id="recentCount"></span></span>', '$(\'stats\').innerHTML=`<span class="totalnum"><span class="unit">已收录</span><b id="totalNum">0</b><span class="unit">条</span><span class="badge" id="recentCount"></span></span>', 1)
        _i = s.find('id="totalNum"')
        if _i > 0:
            _j = s.find("`;", _i)
            s = s[:_j+2] + ";(()=>{const el=$('totalNum'),target=st.word_entries_dedup??st.word_entries;if(!el||!target)return;if(matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=fmt(target);return}const t0=performance.now(),dur=1500;const tick=t=>{const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=fmt(Math.round((target-(st.recent_count||0))+(st.recent_count||0)*e));if(k<1)requestAnimationFrame(tick)};requestAnimationFrame(tick)})()" + s[_j+2:]
        s = s.replace("</style>", '/* total-unit-roll-20261230 已收录小字+大数字滚动+条 */\n.total .unit{font-size:15px;color:#a1a1aa;font-weight:500;margin:0 8px;vertical-align:14px}\n@media(prefers-color-scheme:light){.total .unit{color:#636366}}\n' + "</style>", 1)
    if "live-poll-20261230" not in s:
        s = s.replace("</body>", "<script>/* live-poll-20261230 30秒轮询索引实时增加,断网停统计显示已暂停,恢复续 */\n(()=>{let timer=0,cur=null;const fmt=n=>Number(n||0).toLocaleString('zh-CN');\nfunction roll(to){const el=document.getElementById('totalNum');if(!el)return;const from=(cur??parseInt(el.textContent.replace(/[^0-9]/g,''))||0;cur=to;if(from===to){el.textContent=fmt(to);return}const t0=performance.now(),dur=1200;const tick=t=>{const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=fmt(Math.round(from+(to-from)*e));if(k<1&&navigator.onLine)requestAnimationFrame(tick)};requestAnimationFrame(tick)}\nfunction paused(on){const c=document.getElementById('updateCap');if(!c)return;if(on&&!c.textContent.includes('已暂停'))c.dataset.prev=c.textContent,c.textContent=c.textContent+' · 已暂停';if(!on&&c.dataset.prev)c.textContent=c.dataset.prev,delete c.dataset.prev}\nasync function poll(){if(!navigator.onLine||document.hidden)return;try{const r=await fetch('data/index.json',{cache:'no-store'});if(!r.ok)throw 0;const idx=await r.json(),st=idx.stats,to=st.word_entries_dedup??st.word_entries;paused(false);if(to)roll(to);const c=document.getElementById('updateCap');if(c&&st.recent_count!=null)c.textContent='更新于'+(()=>{const d=new Date(idx.generated_at||idx.generated);return isNaN(d)?String(idx.generated):d.getFullYear()+'年'+(d.getMonth()+1)+'月'+d.getDate()+'日'+String(d.getHours()).padStart(2,'0')+'时'+String(d.getMinutes()).padStart(2,'0')+'分'})();const b=document.getElementById('recentCount');if(b&&st.recent_count!=null)b.textContent='今日新增 '+fmt(st.recent_count)+' 条'}catch(e){paused(true)}}\nfunction start(){if(timer||!navigator.onLine)return;timer=setInterval(poll,30000)}function stop(){clearInterval(timer);timer=0;paused(true)}\naddEventListener('offline',stop);addEventListener('online',()=>{paused(false);poll();start()});\ndocument.addEventListener('visibilitychange',()=>{if(document.hidden){clearInterval(timer);timer=0}else{poll();start()}});\nif(navigator.onLine)start();else paused(true)})();\n</script>" + "</body>", 1)
    # 数字玻璃自愈(2026-12-30):数字加大半透明渐变字,去掉词表条数描述行
    if "numglass-20261230" not in s:
        s = s.replace("<span>词表条数（去重）</span>", "")
        s = s.replace("</style>", '/* numglass-20261230 数字加大+玻璃质感:半透明渐变字彩球透出,去掉词表条数描述行 */\n.total{margin-top:30px}\n.total b{font-size:72px;background:linear-gradient(165deg,rgba(255,255,255,.97),rgba(255,255,255,.52) 55%,rgba(255,255,255,.8));-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 10px 26px rgba(0,0,0,.35))}\n.totalnum .badge{top:8px}\n@media(max-width:560px){.total b{font-size:60px}}\n@media(prefers-color-scheme:light){.total b{background:linear-gradient(165deg,rgba(28,28,30,.94),rgba(28,28,30,.48) 55%,rgba(28,28,30,.75));-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 10px 24px rgba(60,40,80,.18))}}\n' + "</style>", 1)
    # 展示页定版自愈(2026-12-30):列表默认折叠(details.sec 默认收起,点展开才看),标题不用 emoji
    for _e in ("🆕 ","✨ ","🔍 ","🌐 ","📚 "):
        s = s.replace(_e, "")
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
    # 词库加速镜像自愈:大陆直连,同源Pages超时回退jsDelivr/gh-proxy/raw
    # 入口文案统一:旧注释说法自愈替换为大陆直连(保留海外/大陆镜像口径)
    s = s.replace("大陆免" + "V" + "PN", "大陆直连")
    if "lexicon-mirror-20261229" not in s:
        s = s.replace("async function j(u){const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw new Error(u);return r.json()}",
            "/* lexicon-mirror-20261229 大陆直连:同源Pages优先,超时回退jsDelivr/gh-proxy/raw */\n"
            "async function j(u){const bases=['','https://cdn.jsdelivr.net/gh/rock-ttml/ttml-lexicon@main/','https://gcore.jsdelivr.net/gh/rock-ttml/ttml-lexicon@main/','https://gh-proxy.com/https://raw.githubusercontent.com/rock-ttml/ttml-lexicon/main/','https://raw.githubusercontent.com/rock-ttml/ttml-lexicon/main/'];let err;for(const b of bases){try{const ctl=new AbortController();const to=setTimeout(()=>ctl.abort(),b?15000:8000);const r=await fetch(b+u,{cache:'no-store',signal:ctl.signal});clearTimeout(to);if(!r.ok)throw new Error(u);return await r.json()}catch(e){err=e}}throw err}")
    # 数据请求防缓存：每日更新后打开页面即是新统计，不吃旧缓存
    s = s.replace("const r=await fetch(u);", "const r=await fetch(u,{cache:'no-store'});")
    if "total-inline-20261230" not in s:
        s = s.replace("</style>", '/* total-inline-20261230 已收录+大数字+条同行基线,角标贴右上窄屏不换行 */\n.totalnum{display:inline-flex!important;align-items:baseline;flex-wrap:nowrap;white-space:nowrap;justify-content:center}\n.totalnum b{display:inline-block!important}\n.total .unit{flex:none;margin:0 6px;vertical-align:baseline}\n.totalnum:has(.badge:not(:empty)){padding-right:48px}\n.totalnum .badge{top:2px;right:0}\n@media(max-width:420px){.total b{font-size:52px}.total .unit{font-size:13px;margin:0 4px}.totalnum:has(.badge:not(:empty)){padding-right:44px}}\n' + "</style>", 1)
    if "menu-opaque-20261230" not in s:
        s = s.replace("</style>", '/* menu-opaque-20261230 菜单底色加深,毛玻璃保留不透下方文字 */\n.scopemenu{background:rgba(22,22,30,.88)!important;backdrop-filter:blur(24px) saturate(160%);-webkit-backdrop-filter:blur(24px) saturate(160%)}\n@media(prefers-color-scheme:light){.scopemenu{background:rgba(255,255,255,.88)!important}}\n' + "</style>", 1)
    if "changes-grid-20261230" not in s:
        s = s.replace("</style>", '/* changes-grid-20261230 优化变化指标网格整齐 */\n.chgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:2px 0 10px}\n.chgrid div{background:rgba(127,127,140,.14);border-radius:12px;padding:10px 6px;text-align:center}\n.chgrid b{display:block;font-size:17px;line-height:1.2}\n.chgrid span{font-size:11px;color:#a1a1aa}\n@media(prefers-color-scheme:light){.chgrid span{color:#636366}}\n#changes h3{font-size:13px;margin:12px 0 6px}\n#changes table{font-size:13px}\n' + "</style>", 1)
        s = s.replace("$('changes').innerHTML=`<div>更新 ${esc(ch.updated||'')} · 已评分 ${esc(s.entries_scored??'-')} 条 · 均分 ${esc(s.avg_score??'-')} · <b>淘汰低质 ${esc(s.pruned_low_quality??0)} 条</b> · <b>冲突择优 ${esc(s.conflicts_resolved_high_freq??0)} 条</b> · 词表/单字表冲突 ${esc(s.word_char_conflicts??'-')} 处（词表读音优先）</div>`", '$(\'changes\').innerHTML=`<div class="chgrid"><div><b>${esc(s.avg_score??\'-\')}</b><span>均分</span></div><div><b>${esc(s.entries_scored??\'-\')}</b><span>已评分</span></div><div><b>${esc(ch.updated||\'-\')}</b><span>更新</span></div><div><b>${esc(s.pruned_low_quality??0)}</b><span>淘汰低质</span></div><div><b>${esc(s.conflicts_resolved_high_freq??0)}</b><span>冲突择优</span></div><div><b>${esc(s.word_char_conflicts??\'-\')}</b><span>同字异读</span></div></div>`', 1)
    if "about-page-20261230" not in s:
        import re as _re
        s = _re.sub(r'<div class="drawer glass"><button[^>]*>关于我们.*?</div></div></div></div>\n</div>', '<footer style="text-align:center;padding:18px"><a href="about.html">关于我们</a></footer>\n</div><!-- about-page-20261230 -->', s, flags=re.S)
    if "breathing-balls-20261230" not in s:
        import re as _re2
        s = _re2.sub(r"<script>/\* gravity-balls-20261230.*?</script>", "<script>/* breathing-balls-20261230 模糊球呼吸缩放+自动随机缓慢漂移,无重力 */\n(()=>{const cv=document.getElementById('bgBalls');if(!cv)return;const ctx=cv.getContext('2d');\nconst reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;\nconst COLORS=[[255,59,48],[10,132,255],[191,90,242],[64,224,208],[255,159,10],[255,100,180],[100,210,255],[48,209,88]];\nconst sprites=COLORS.map(c=>{const s=document.createElement('canvas');s.width=s.height=256;const g=s.getContext('2d');\n const gr=g.createRadialGradient(128,128,0,128,128,128);\n gr.addColorStop(0,`rgba(${c[0]},${c[1]},${c[2]},.40)`);gr.addColorStop(.45,`rgba(${c[0]},${c[1]},${c[2]},.24)`);\n gr.addColorStop(.78,`rgba(${c[0]},${c[1]},${c[2]},.08)`);gr.addColorStop(1,`rgba(${c[0]},${c[1]},${c[2]},0)`);\n g.fillStyle=gr;g.fillRect(0,0,256,256);return s});\nlet W=0,H=0,balls=[],raf=0;\nfunction resize(){const dpr=Math.min(devicePixelRatio||1,1.5);W=innerWidth;H=innerHeight;\n cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+'px';cv.style.height=H+'px';ctx.setTransform(dpr,0,0,dpr,0,0);draw(performance.now())}\nfunction init(){const n=Math.max(6,Math.min(9,Math.round(innerWidth*innerHeight/115000)));balls=[];\n for(let i=0;i<n;i++){const r=52+Math.pow(Math.random(),1.5)*96;balls.push({\n  x:Math.random(),y:Math.random(),r,ax:20+Math.random()*46,ay:16+Math.random()*38,\n  px:Math.random()*6.28,py:Math.random()*6.28,tx:14000+Math.random()*16000,ty:16000+Math.random()*18000,\n  bp:Math.random()*6.28,bt:4200+Math.random()*3600,ba:.10+Math.random()*.10,\n  sx:.86+Math.random()*.3,sy:.86+Math.random()*.3,rot:Math.random()*6.28,\n  s:sprites[(i*3+((Math.random()*sprites.length)|0))%sprites.length]})}}\nfunction draw(t){ctx.clearRect(0,0,W,H);\n for(const b of balls){const x=b.x*W+Math.sin(t/b.tx*6.28+b.px)*b.ax;\n  const y=b.y*H+Math.cos(t/b.ty*6.28+b.py)*b.ay;\n  const br=1+Math.sin(t/b.bt*6.28+b.bp)*b.ba,d=b.r*2.6*br;\n  ctx.save();ctx.translate(x,y);ctx.rotate(b.rot);ctx.scale(b.sx,b.sy);\n  ctx.drawImage(b.s,-d/2,-d/2,d,d);ctx.restore()}}\nfunction loop(t){raf=0;if(document.hidden)return;draw(t);raf=requestAnimationFrame(loop)}\ninit();resize();addEventListener('resize',resize,{passive:true});\ndocument.addEventListener('visibilitychange',()=>{if(document.hidden){if(raf)cancelAnimationFrame(raf);raf=0}else if(!reduced&&!raf)raf=requestAnimationFrame(loop)});\nif(!reduced)raf=requestAnimationFrame(loop);\n})();\n</script>", s, flags=_re2.S)
    if "no-longpress-20261230" not in s:
        s = s.replace("</style>", '/* no-longpress-20261230 全页禁长按,输入框除外 */\n*{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}\ninput,textarea{user-select:text;-webkit-user-select:text;-webkit-touch-callout:default}\n' + "</style>", 1).replace("</body>", "<script>/* no-longpress-20261230 */document.addEventListener('contextmenu',e=>{if(!e.target.closest('input,textarea'))e.preventDefault()});</script>" + "</body>", 1)
    if "no-blue-tap-20261230" not in s:
        s = s.replace("</style>", '/* no-blue-tap-20261230 去安卓蓝色块,关于我们胶囊毛玻璃 */\n*{-webkit-tap-highlight-color:transparent}\n::selection{background:transparent}\nfooter a{display:inline-block;padding:9px 22px;border-radius:999px;background:rgba(127,127,140,.16);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);color:inherit;text-decoration:none}\nfooter a:active{background:rgba(127,127,140,.28)}\n' + "</style>", 1)
    if "hide-scrollbar-20261230" not in s:
        s = s.replace("</style>", '/* hide-scrollbar-20261230 隐藏滚动条仍可滚动 */\nhtml{scrollbar-width:none;-ms-overflow-style:none}\n::-webkit-scrollbar{display:none;width:0;height:0}\n' + "</style>", 1)
    if "glass-num-20261230" not in s:
        s = s.replace("</style>", '/* glass-num-20261230 透明玻璃字厚边缘折射高光,深色白字白天深字 */\n.total b{background:linear-gradient(165deg,rgba(255,255,255,.98),rgba(255,255,255,.62) 48%,rgba(255,255,255,.92));-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:1.5px rgba(255,255,255,.55);filter:drop-shadow(0 2px 1px rgba(255,255,255,.35)) drop-shadow(0 12px 28px rgba(0,0,0,.45))}\n@media(prefers-color-scheme:light){.total b{background:linear-gradient(165deg,rgba(20,20,28,.96),rgba(20,20,28,.55) 48%,rgba(20,20,28,.88));-webkit-background-clip:text;background-clip:text;-webkit-text-stroke:1.5px rgba(20,20,28,.35);filter:drop-shadow(0 2px 1px rgba(255,255,255,.7)) drop-shadow(0 12px 26px rgba(60,40,80,.25))}}\n' + "</style>", 1)
    if "spring-anim-20261230" not in s:
        s = s.replace("</style>", '/* spring-anim-20261230 展开非线性弹簧缓动先快后慢轻微过冲 */\n.drawer .bodywrap{transition:grid-template-rows .52s cubic-bezier(.22,1.18,.32,1)!important;will-change:grid-template-rows}\n.drawer .chev{transition:transform .48s cubic-bezier(.22,1.25,.32,1)!important}\n.drawer .bodyinner{opacity:0;transform:translateY(-6px);transition:opacity .38s ease,transform .52s cubic-bezier(.22,1.12,.32,1)}\n.drawer.open .bodyinner{opacity:1;transform:none}\n.scopemenu{transition:opacity .28s ease,transform .42s cubic-bezier(.22,1.2,.32,1)!important}\n@media(prefers-reduced-motion:reduce){.drawer .bodywrap,.drawer .bodyinner,.scopemenu{transition:none!important}}\n' + "</style>", 1)
    if "jelly-anim-20261230" not in s:
        s = s.replace("</style>", '/* jelly-anim-20261230 展开隐藏Q弹果冻非线性 */\n.drawer .bodywrap{transition:grid-template-rows .58s cubic-bezier(.2,1.35,.3,1)!important}\n.drawer:not(.open) .bodywrap{transition:grid-template-rows .48s cubic-bezier(.55,-.18,.32,1)!important}\n.drawer .bodyinner{transform-origin:top center}\n.drawer.open .bodyinner{animation:jellyIn .58s cubic-bezier(.2,1.3,.32,1)}\n@keyframes jellyIn{0%{transform:scaleY(.92);opacity:0}55%{transform:scaleY(1.025);opacity:1}78%{transform:scaleY(.992)}100%{transform:scaleY(1)}}\n.scopemenu{transition:opacity .26s ease,transform .46s cubic-bezier(.2,1.35,.32,1)!important}\n@media(prefers-reduced-motion:reduce){.drawer.open .bodyinner{animation:none}}\n' + "</style>", 1)
    if "glass-fill-20261230" not in s:
        s = s.replace("</style>", '/* glass-fill-20261230 玻璃字半透明填充透背景非空心描边 */\n.total b{-webkit-text-stroke:0!important;background:linear-gradient(165deg,rgba(255,255,255,.96),rgba(255,255,255,.72) 50%,rgba(255,255,255,.94));-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 1px 0 rgba(255,255,255,.45)) drop-shadow(0 10px 24px rgba(0,0,0,.4))}\n@media(prefers-color-scheme:light){.total b{background:linear-gradient(165deg,rgba(24,24,32,.94),rgba(24,24,32,.68) 50%,rgba(24,24,32,.9));-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 1px 0 rgba(255,255,255,.8)) drop-shadow(0 10px 22px rgba(60,40,80,.22))}}\n' + "</style>", 1)
    if "smooth-anim-20261230" not in s:
        s = s.replace("</style>", '/* smooth-anim-20261230 展开60fps:动画期停球/停毛玻璃重绘,只高度Q弹+opacity,内容预渲染 */\n.drawer{content-visibility:visible;contain:layout style}\n.drawer .bodywrap{transition:grid-template-rows .45s cubic-bezier(.2,1.28,.3,1)!important;will-change:auto}\n.drawer:not(.open) .bodywrap{transition:grid-template-rows .4s cubic-bezier(.5,-.15,.3,1)!important}\n.drawer .bodyinner{opacity:0;transform:none!important;transition:opacity .25s ease!important;animation:none!important}\n.drawer.open .bodyinner{opacity:1;animation:none!important}\n.secbody{contain:layout paint}\nbody.animating .glass,body.animating .scopemenu,body.animating footer a{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}\nbody.animating .glass{background:rgba(28,28,36,.92)}\n@media(prefers-color-scheme:light){body.animating .glass{background:rgba(255,255,255,.94)}}\n@media(prefers-reduced-motion:reduce){.drawer .bodywrap{transition:none!important}}\n' + "</style>", 1)
        s = s.replace("document.querySelectorAll('.drawer>button').forEach(b=>b.onclick=()=>{const d=b.parentElement,o=d.classList.toggle('open');b.setAttribute('aria-expanded',o);if(o&&d.dataset.lazy)lazyDrawer(d.dataset.lazy)});", "/* smooth-anim-20261230 预渲染+动画期暂停背景 */\nlet animTimer=0;function animating(){document.body.classList.add('animating');window.__lexAnim=true;clearTimeout(animTimer);animTimer=setTimeout(()=>{document.body.classList.remove('animating');window.__lexAnim=false},520)}\ndocument.querySelectorAll('.drawer>button').forEach(b=>{const d=b.parentElement;\n b.addEventListener('pointerdown',()=>{if(d.dataset.lazy)lazyDrawer(d.dataset.lazy)},{passive:true});\n b.onclick=()=>{animating();requestAnimationFrame(()=>{const o=d.classList.toggle('open');b.setAttribute('aria-expanded',o);if(o&&d.dataset.lazy)lazyDrawer(d.dataset.lazy)})}});\nidle(()=>{lazyDrawer('recent');lazyDrawer('chars')});", 1)
        s = s.replace("function loop(t){raf=0;if(document.hidden)return;draw(t);raf=requestAnimationFrame(loop)}",
                      "function loop(t){raf=0;if(document.hidden)return;if(!window.__lexAnim)draw(t);raf=requestAnimationFrame(loop)}", 1)
    if "liquid-glass-20261230" not in s:
        s = s.replace("</style>", '/* liquid-glass-20261230 借AndroidLiquidGlass配方:调色(saturate150%+brightness+contrast)先于blur,仅门面搜索胶囊/统计胶囊/页脚胶囊,无高光边无描边,展开动画期停重绘 */\n.search.glass{backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(18px);-webkit-backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(18px)}\n.statcap,footer a{backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(14px);-webkit-backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(14px)}\n@media(prefers-color-scheme:light){.search.glass,.statcap,footer a{backdrop-filter:saturate(150%) brightness(1.03) contrast(1.02) blur(16px);-webkit-backdrop-filter:saturate(150%) brightness(1.03) contrast(1.02) blur(16px)}}\nbody.animating .statcap{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}\n' + "</style>", 1)
    if "no-flash-expand-20261230" not in s:
        s = s.replace("</style>", '/* no-flash-expand-20261230 展开不闪:动画期不切实色不关毛玻璃,内容不淡入,高度Q弹保留 */\n.drawer{transition:none!important}\n.drawer .bodyinner{opacity:1!important;transition:none!important;animation:none!important}\n.drawer .secbody table,.drawer .secbody .chips{animation:none!important}\nbody.animating .glass{background:linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.04) 55%,rgba(255,255,255,.06));backdrop-filter:blur(18px) saturate(170%)!important;-webkit-backdrop-filter:blur(18px) saturate(170%)!important}\nbody.animating .search.glass{backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(18px)!important;-webkit-backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(18px)!important}\nbody.animating .statcap,body.animating footer a{backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(14px)!important;-webkit-backdrop-filter:saturate(150%) brightness(1.06) contrast(1.04) blur(14px)!important}\nbody.animating .scopemenu{background:rgba(22,22,30,.88)!important;backdrop-filter:blur(24px) saturate(160%)!important;-webkit-backdrop-filter:blur(24px) saturate(160%)!important}\n@media(prefers-color-scheme:light){\n body.animating .glass{background:linear-gradient(160deg,rgba(255,255,255,.55),rgba(255,255,255,.32) 55%,rgba(255,255,255,.42))}\n body.animating .search.glass,body.animating .statcap,body.animating footer a{backdrop-filter:saturate(150%) brightness(1.03) contrast(1.02) blur(16px)!important;-webkit-backdrop-filter:saturate(150%) brightness(1.03) contrast(1.02) blur(16px)!important}\n body.animating .scopemenu{background:rgba(255,255,255,.88)!important}\n}\n' + "</style>", 1)
        s = s.replace("function animating(){document.body.classList.add('animating');window.__lexAnim=true;clearTimeout(animTimer);animTimer=setTimeout(()=>{document.body.classList.remove('animating');window.__lexAnim=false},520)}", "function animating(){window.__lexAnim=true;clearTimeout(animTimer);animTimer=setTimeout(()=>{window.__lexAnim=false},520)}", 1)
        s = s.replace("b.onclick=()=>{animating();requestAnimationFrame(()=>{const o=d.classList.toggle('open');b.setAttribute('aria-expanded',o);if(o&&d.dataset.lazy)lazyDrawer(d.dataset.lazy)})}});", "b.onclick=()=>{animating();const o=d.classList.toggle('open');b.setAttribute('aria-expanded',o);if(o&&d.dataset.lazy)lazyDrawer(d.dataset.lazy)}});", 1)
        s = s.replace("idle(()=>{lazyDrawer('recent');lazyDrawer('chars')});", "idle(()=>{lazyDrawer('recent');lazyDrawer('chars');idle(()=>lazyDrawer('langs'))});", 1)
        s = s.replace("else if(kind==='langs'&&!langsShown){langsShown=true;", "else if(kind==='langs'&&!langsShown&&tables.length){langsShown=true;", 1)
        s = s.replace("function loop(t){raf=0;if(document.hidden)return;if(!window.__lexAnim)draw(t);raf=requestAnimationFrame(loop)}", "let pauseAt=0,pauseAcc=0;function loop(t){raf=0;if(document.hidden)return;if(window.__lexAnim){if(!pauseAt)pauseAt=t}else{if(pauseAt){pauseAcc+=t-pauseAt;pauseAt=0}draw(t-pauseAcc)}raf=requestAnimationFrame(loop)}", 1)
    if not s.endswith("\n"): s += "\n"
    if "num-bright-20261230" not in s:
        s = s.replace("</style>", '/* num-bright-20261230 玻璃数字防浏览器强制深色压暗 */\n:root{color-scheme:light dark}\n.total b{forced-color-adjust:none;-webkit-text-fill-color:transparent;background:linear-gradient(165deg,#fff,rgba(255,255,255,.88) 50%,#fff);-webkit-background-clip:text;background-clip:text;color:#fff;filter:drop-shadow(0 1px 0 rgba(255,255,255,.5)) drop-shadow(0 10px 24px rgba(0,0,0,.35))}\n@media(prefers-color-scheme:light){.total b{background:linear-gradient(165deg,#181820,rgba(24,24,32,.82) 50%,#181820);-webkit-background-clip:text;background-clip:text;color:#181820}}\n' + "</style>", 1)
        s = s.replace('<meta name="theme-color"', '<meta name="color-scheme" content="light dark"><meta name="theme-color"', 1)
    if "badge-bubble-20261230" not in s:
        s = s.replace("</style>", "/* badge-bubble-20261230 红标签CSS气泡:尾巴+漂浮呼吸,Q弹入场 */\n.totalnum:has(.badge:not(:empty)){padding-right:100px}\n.totalnum .badge{top:-4px;right:0;padding:2px 8px;font-size:11px;font-weight:600;border-radius:999px;box-shadow:0 3px 10px rgba(250,45,72,.28);animation:bubbleFloat 4.5s ease-in-out infinite;transform-origin:20% 100%}\n.totalnum .badge::after{content:'';position:absolute;left:12px;bottom:-3px;width:7px;height:7px;background:#fa2d48;border-radius:1px;transform:rotate(45deg)}\n@keyframes bubbleFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}\n@media(max-width:420px){.totalnum:has(.badge:not(:empty)){padding-right:92px}.totalnum .badge{font-size:10.5px;padding:2px 7px}}\n@media(prefers-reduced-motion:reduce){.totalnum .badge{animation:none}}\n" + "</style>", 1)
    s = s.replace("const upd=esc(String(idx.generated).slice(5));", "const upd=(()=>{const d=new Date(idx.generated_at||idx.generated);return isNaN(d)?esc(String(idx.generated)):d.getFullYear()+'年'+(d.getMonth()+1)+'月'+d.getDate()+'日'+String(d.getHours()).padStart(2,'0')+'时'+String(d.getMinutes()).padStart(2,'0')+'分'})();")
    s = s.replace("const capRecent=n=>n!=null?`更新 ${upd} · 新增 ${fmt(n)} 条`:`更新 ${upd}`;", "const capRecent=n=>`更新于${upd}`;")
    # badge-count-fix-20261230:今日新增只认 index.recent_count / recent.today_added,
    # recent.entries 是保留上限500的示例列表,绝不能覆盖气泡(否则11064与500乱变);
    # 替换必须幂等,已带「今日新增」前缀的不再叠加
    s = s.replace("b.textContent=fmt(st.recent_count)+' 条'", "b.textContent='今日新增 '+fmt(st.recent_count)+' 条'")
    s = s.replace("'今日新增 '+fmt(rec.entries.length)+' 条'", "'今日新增 '+fmt(rec.today_added??rec.entries.length)+' 条'")
    s = s.replace("fmt(rec.entries.length)+' 条'", "'今日新增 '+fmt(rec.today_added??rec.entries.length)+' 条'")
    # badge-live-20261230:lazyRecent不得写气泡,单一数据源index.recent_count+30秒轮询
    s = s.replace(" $('recentCount').textContent='今日新增 '+fmt(rec.today_added??rec.entries.length)+' 条';\n $('recent').innerHTML",
                  " /* badge-live-20261230 气泡只认index.recent_count轮询更新,recent列表不覆盖 */\n $('recent').innerHTML")
    s = s.replace("timer=setInterval(poll,60000)", "timer=setInterval(poll,30000)")
    s = s.replace("`只显示最近 50 条，共 ${fmt(rec.entries.length)} 条，全部见 data/meta/recent.json`",
                  "`只显示最近 50 条，今日新增 ${fmt(rec.today_added??rec.entries.length)} 条，最近记录保留 ${fmt(rec.entries.length)} 条见 data/meta/recent.json`")
    # hourly-single-source-20270101:气泡与最近新增底注同认 index.stats.recent_count
    # (每小时累计真实具体数,不取整不封顶);recent.json 只供列表,底注/气泡禁止第二数据源
    if "hourly-single-source-20270101" not in s:
     s = s.replace("else idle(()=>ensureRecent().then(rec=>{const c=$('updateCap');if(c)c.textContent=capRecent(rec.entries.length);$('recentCount').textContent='今日新增 '+fmt(rec.today_added??rec.entries.length)+' 条'}).catch(()=>{}));",
                  "/* hourly-single-source-20270101 气泡只认index.recent_count,无值不拿recent列表冒充 */")
     s = s.replace("if(st.recent_count!=null)$('recentCount').textContent='今日新增 '+fmt(st.recent_count)+' 条';",
                  "window.__lexRecentCount=st.recent_count;if(st.recent_count!=null)$('recentCount').textContent='今日新增 '+fmt(st.recent_count)+' 条';")
     s = s.replace("`只显示最近 50 条，今日新增 ${fmt(rec.today_added??rec.entries.length)} 条，最近记录保留 ${fmt(rec.entries.length)} 条见 data/meta/recent.json`",
                  "`只显示最近 50 条，今日新增 ${fmt(window.__lexRecentCount??0)} 条，最近记录保留 ${fmt(rec.entries.length)} 条见 data/meta/recent.json`")
     # lazyRecent同源补拉:底注预渲染早于index加载时仍只认index.recent_count
     s = s.replace("async function lazyRecent(){const rec=await ensureRecent();",
                   "async function lazyRecent(){const rec=await ensureRecent();if(window.__lexRecentCount==null){try{window.__lexRecentCount=(await j('data/index.json')).stats.recent_count}catch(e){}}")
     s = s.replace("const b=document.getElementById('recentCount');if(b&&st.recent_count!=null)b.textContent='今日新增 '+fmt(st.recent_count)+' 条'",
                  "window.__lexRecentCount=st.recent_count;const b=document.getElementById('recentCount');if(b&&st.recent_count!=null)b.textContent='今日新增 '+fmt(st.recent_count)+' 条';const rn=document.getElementById('recentNote');if(rn&&st.recent_count!=null&&rn.textContent.includes('今日新增'))rn.textContent=rn.textContent.replace(/今日新增 [0-9,]+ 条/,'今日新增 '+fmt(st.recent_count)+' 条')")
    if s != orig and not check: p.write_text(s, encoding="utf-8")
    return s != orig


# about.html 定版模板(2026-12-30):关于我们独立页,优化变化平铺+词库来源,
# 每日工作流以此模板为准自愈,冲突/回退/误删都恢复,不被旧版覆盖
ABOUT_HTML = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<!-- about-template-20261230 优化变化平铺/来源/禁长按/去蓝块/隐藏滚动条,模板为准每日自愈 --><title>关于我们 · TTML Lexicon</title><meta name="theme-color" media="(prefers-color-scheme:dark)" content="#0b0b10"><meta name="theme-color" media="(prefers-color-scheme:light)" content="#f4f4f8">\n<style>body{margin:0;font-family:MiSans,system-ui,sans-serif;background:#0b0b10;color:#f5f5f7;min-height:100vh;overflow-x:clip}\nbody::before,body::after{content:\'\';position:fixed;border-radius:50%;filter:blur(70px);opacity:.55;pointer-events:none}\nbody::before{width:55vw;height:55vw;background:#fa2d48;top:-18vw;left:-14vw}\nbody::after{width:50vw;height:50vw;background:#0a84ff;bottom:-16vw;right:-12vw}\n.wrap{position:relative;z-index:1;max-width:640px;margin:auto;padding:36px 18px 48px;text-align:center}\nimg{width:84px;border-radius:22%}\n.card{background:rgba(28,28,36,.55);backdrop-filter:blur(22px) saturate(170%);-webkit-backdrop-filter:blur(22px) saturate(170%);border-radius:24px;padding:22px;margin-top:18px;line-height:1.9;text-align:left}\n.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}\n.chip{background:rgba(127,127,140,.18);color:inherit;text-decoration:none;padding:8px 16px;border-radius:999px}\na{color:#fa2d48}.muted{color:#a1a1aa}\n@media(prefers-color-scheme:light){body{background:#f4f4f8;color:#1c1c1e}.card{background:rgba(255,255,255,.5)}.muted{color:#636366}}\n/* no-longpress-20261230 全页禁长按,输入框除外 */\n*{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}\ninput,textarea{user-select:text;-webkit-user-select:text;-webkit-touch-callout:default}\n/* no-blue-tap-20261230 去安卓蓝色块,关于我们胶囊毛玻璃 */\n*{-webkit-tap-highlight-color:transparent}\n::selection{background:transparent}\nfooter a{display:inline-block;padding:9px 22px;border-radius:999px;background:rgba(127,127,140,.16);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);color:inherit;text-decoration:none}\nfooter a:active{background:rgba(127,127,140,.28)}\n/* hide-scrollbar-20261230 隐藏滚动条仍可滚动 */\nhtml{scrollbar-width:none;-ms-overflow-style:none}\n::-webkit-scrollbar{display:none;width:0;height:0}\n/* spring-anim-20261230 展开非线性弹簧缓动先快后慢轻微过冲 */\n.drawer .bodywrap{transition:grid-template-rows .52s cubic-bezier(.22,1.18,.32,1)!important;will-change:grid-template-rows}\n.drawer .chev{transition:transform .48s cubic-bezier(.22,1.25,.32,1)!important}\n.drawer .bodyinner{opacity:0;transform:translateY(-6px);transition:opacity .38s ease,transform .52s cubic-bezier(.22,1.12,.32,1)}\n.drawer.open .bodyinner{opacity:1;transform:none}\n.scopemenu{transition:opacity .28s ease,transform .42s cubic-bezier(.22,1.2,.32,1)!important}\n@media(prefers-reduced-motion:reduce){.drawer .bodywrap,.drawer .bodyinner,.scopemenu{transition:none!important}}\n/* jelly-anim-20261230 展开隐藏Q弹果冻非线性 */\n.drawer .bodywrap{transition:grid-template-rows .58s cubic-bezier(.2,1.35,.3,1)!important}\n.drawer:not(.open) .bodywrap{transition:grid-template-rows .48s cubic-bezier(.55,-.18,.32,1)!important}\n.drawer .bodyinner{transform-origin:top center}\n.drawer.open .bodyinner{animation:jellyIn .58s cubic-bezier(.2,1.3,.32,1)}\n@keyframes jellyIn{0%{transform:scaleY(.92);opacity:0}55%{transform:scaleY(1.025);opacity:1}78%{transform:scaleY(.992)}100%{transform:scaleY(1)}}\n.scopemenu{transition:opacity .26s ease,transform .46s cubic-bezier(.2,1.35,.32,1)!important}\n@media(prefers-reduced-motion:reduce){.drawer.open .bodyinner{animation:none}}\n/* chgrid-center-20261230 */\n.chgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:6px 0 12px}\n.chgrid>div{background:rgba(127,127,140,.14);border-radius:16px;padding:16px 4px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;min-height:78px;box-sizing:border-box;line-height:1.25}\n.chgrid b{display:block;font-size:19px;line-height:1.2;white-space:nowrap;font-variant-numeric:tabular-nums;text-align:center}\n.chgrid b.date{font-size:14px;letter-spacing:-.03em}\n.chgrid span{display:block;font-size:11px;opacity:.65;margin-top:7px;white-space:nowrap;text-align:center}\n</style></head><body><div class="wrap">\n<a href="./"><img src="assets/logo-rounded.svg" alt="TTML Lexicon"></a>\n<h1>关于我们</h1><div class="muted">TTML Editor 组织 · 运营者 Rock</div>\n<div class="card">AI 注音词库 · 中国方言与国际语言<br>\n<a href="https://github.com/rock-ttml/ttml-editor">TTML Editor 工具</a> ·\n<a href="https://github.com/rock-ttml/ttml-lyrics">歌词库</a> ·\n<a href="https://github.com/rock-ttml/ttml-lexicon">AI 词库</a> ·\n<a href="https://github.com/rock-ttml">组织主页</a>\n<div class="chips"><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon">GitHub 仓库</a><a class="chip" href="https://rock-ttml.github.io/ttml-editor/">TTML Editor</a><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon/blob/main/STATS.md">统计</a><a class="chip" href="https://github.com/rock-ttml/ttml-lexicon/blob/main/logs/fetch/latest.md">抓包日志</a><a class="chip" href="./">返回词库</a></div>\n<div class="muted" style="margin-top:12px">每天 08:30 自动抓包与自我升级 · 来源见仓库授权说明</div></div>\n<script>/* no-longpress-20261230 */document.addEventListener(\'contextmenu\',e=>{if(!e.target.closest(\'input,textarea\'))e.preventDefault()});</script><div class="card"><h2>优化变化</h2><div id="ch">加载中…</div><div class="muted">每天 08:30，词库会自动抓新词、给条目评分，低质的淘汰，同字异读择优保留，翻译列统一成简体中文。数字每天都在变，这里放的是最新一轮的结果。</div></div>\n<div class="card"><h2>词库从哪来</h2><div class="muted">国际语言和方言读音主要来自维基词典（kaikki）、CC-CEDICT、CC-Canto、汉字音典和小学堂，都是授权明确的公开来源；不抓音乐软件的歌词。贡献歌词时带上的注音也会并进词表，只增不覆盖。</div></div>\n<script>fetch(\'data/meta/changes.json\').then(r=>r.json()).then(ch=>{const s=ch.summary||{};document.getElementById(\'ch\').innerHTML=\'<div class="chgrid">\'+[[s.avg_score,\'均分\'],[s.entries_scored,\'已评分\'],[ch.updated,\'更新\'],[s.pruned_low_quality,\'淘汰低质\'],[s.conflicts_resolved_high_freq,\'冲突择优\'],[s.word_char_conflicts,\'同字异读\']].map((x,i)=>\'<div><b\'+(i==2?\' class="date"\':\'\')+\'>\'+(x[0]??\'-\')+\'</b><span>\'+x[1]+\'</span></div>\').join(\'\')+\'</div>\'}).catch(()=>document.getElementById(\'ch\').textContent=\'暂时读不到，稍后再看。\')</script>\n<footer style=\"text-align:center;padding:22px 0 6px\"><a href=\"check.html\">站点自检日志</a></footer>\n</div></body></html>\n'

def optimize_about_html(check=False):
    p = ROOT / "about.html"
    cur = p.read_text(encoding="utf-8") if p.exists() else ""
    if cur != ABOUT_HTML and not check:
        p.write_text(ABOUT_HTML, encoding="utf-8")
    return cur != ABOUT_HTML

# check.html 站点自检日志独立页(2026-12-30定版):日志只在本页展示,仓库不建日志文件
# 历史记录内嵌页面 JSON,模板自愈时保留历史;每日23:59 site_check.py 追加
CHECK_TEMPLATE = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<!-- check-template-20261230 站点自检日志独立页,日志只在本页,不建仓库日志文件 -->
<title>站点自检日志 · TTML Lexicon</title>
<meta name="theme-color" media="(prefers-color-scheme:dark)" content="#0b0b10">
<meta name="theme-color" media="(prefers-color-scheme:light)" content="#f4f4f8">
<style>body{margin:0;font-family:MiSans,system-ui,sans-serif;background:#0b0b10;color:#f5f5f7;min-height:100vh;overflow-x:clip}
body::before,body::after{content:'';position:fixed;border-radius:50%;filter:blur(70px);opacity:.5;pointer-events:none}
body::before{width:55vw;height:55vw;background:#fa2d48;top:-18vw;left:-14vw}
body::after{width:50vw;height:50vw;background:#0a84ff;bottom:-16vw;right:-12vw}
.wrap{position:relative;z-index:1;max-width:640px;margin:auto;padding:36px 18px 48px}
.card{background:rgba(28,28,36,.55);backdrop-filter:blur(22px) saturate(170%);-webkit-backdrop-filter:blur(22px) saturate(170%);border-radius:24px;padding:22px;margin-top:18px;line-height:1.9}
.muted{color:#a1a1aa}a{color:#fa2d48}
.row{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid rgba(127,127,140,.15)}
@media(prefers-color-scheme:light){body{background:#f4f4f8;color:#1c1c1e}.card{background:rgba(255,255,255,.5)}.muted{color:#636366}}
*{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
html{scrollbar-width:none}::-webkit-scrollbar{display:none;width:0;height:0}
footer{text-align:center;padding:22px}footer a{display:inline-block;padding:9px 22px;border-radius:999px;background:rgba(127,127,140,.16);color:inherit;text-decoration:none}
</style></head><body><div class="wrap">
<h1 style="text-align:center">站点自检日志</h1>
<div class="muted" style="text-align:center">每天 23:59 自动自检页面链接、模板、数据与性能，能修的当场修；没发现问题也会记一笔。</div>
<div class="card" id="list">加载中…</div>
<footer><a href="about.html">返回关于我们</a></footer>
</div>
<script type="application/json" id="history">__HISTORY__</script>
<script>const h=JSON.parse(document.getElementById('history').textContent);
document.getElementById('list').innerHTML=h.length?h.map((x,i)=>'<div class="row"><span>'+x.time+'</span><b>'+x.conclusion+'</b></div>'+((x.fixed||[]).map(f=>'<div class="muted">已修复：'+f+'</div>').join(''))+((x.issues||[]).map(f=>'<div class="muted">待处理：'+f+'</div>').join(''))).join(''):'暂无记录，今晚 23:59 第一次自检。';
document.addEventListener('contextmenu',e=>e.preventDefault());</script>
</body></html>
"""

def load_check_history():
    p = ROOT / "check.html"
    if p.exists():
        m = re.search(r'id="history">(.*?)</script>', p.read_text(encoding="utf-8"), re.S)
        if m:
            try: return json.loads(m.group(1))
            except Exception: pass
    return []

def render_check_html(history):
    return CHECK_TEMPLATE.replace("__HISTORY__", json.dumps(history, ensure_ascii=False))

def optimize_check_html(check=False):
    p = ROOT / "check.html"
    cur = p.read_text(encoding="utf-8") if p.exists() else ""
    new = render_check_html(load_check_history())
    if cur != new and not check:
        p.write_text(new, encoding="utf-8")
    return cur != new


def main():
    check = "--check" in sys.argv
    if not check and "--pages-only" not in sys.argv:
        import optimize_lexicon; optimize_lexicon.main()
        import build_char_tables; build_char_tables.main()
        import build_index; build_index.main()
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    changed = {"README.md": optimize_readme(check), "index.html": optimize_index_html(index, check), "about.html": optimize_about_html(check), "check.html": optimize_check_html(check)}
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
