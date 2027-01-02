<p align="center"><a href="https://rock-ttml.github.io/ttml-lexicon/"><img src="assets/logo-rounded.svg" width="96" alt="TTML Lexicon"></a></p>

<h1 align="center">TTML Lexicon</h1>

<p align="center">AI 注音词库 · 中国方言与国际语言<br>
<a href="https://rock-ttml.github.io/ttml-editor/"><img src="assets/nav-tool.svg" alt="工具站" height="30"></a> <a href="https://github.com/rock-ttml/ttml-lyrics"><img src="assets/nav-lyrics.svg" alt="歌词库" height="30"></a> <a href="https://rock-ttml.github.io/ttml-lexicon/"><img src="assets/nav-lexicon.svg" alt="词库网页" height="30"></a> <a href="https://modelscope.cn/studios/rockdev2003/ttml-lexicon"><img src="assets/nav-mirror.svg" alt="大陆镜像" height="30"></a> <a href="STATS.md"><img src="assets/nav-stats.svg" alt="统计" height="30"></a> <a href="logs/fetch/latest.md"><img src="assets/nav-fetch-log.svg" alt="抓包日志" height="30"></a> <a href="logs/self-check/latest.md"><img src="assets/nav-self-check.svg" alt="巡查日志" height="30"></a> <a href="https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml"><img src="assets/nav-actions.svg" alt="Actions" height="30"></a></p>

[TTML Editor](https://rock-ttml.github.io/ttml-editor/) 的注音词库：方言与国际语言的词表、单字读音表。工具生成注音/翻译时自动拉取合并，本地命中不调大模型、省额度；大模型补读与手动修正存本机学习词库，一键贡献歌词时注音词条自动同步到本仓库。

词库网页入口：[GitHub Pages](https://rock-ttml.github.io/ttml-lexicon/) · [Cloudflare 海外入口](https://ttml-lexicon.pages.dev)（大陆直连不保证） · [大陆镜像（魔搭）](https://modelscope.cn/studios/rockdev2003/ttml-lexicon)（手动上传版，可能晚于最新版）。

<!-- lexicon-auto:start -->
## 词库一览

**169,691** 条词表（去重） · **61,737** 字单字表（去重） · 覆盖 **46/46** 种语言 · 更新 2027-01-02

### 最近新增

2027-01-02 · 来源 contrib:zjbenjamin

| 原文 | 翻译 | 音译 | 语言 |
| --- | --- | --- | --- |
| M | — | m | 西⁠班⁠牙⁠语 |
| a | — | a | 西⁠班⁠牙⁠语 |
| Y | — | y | 法⁠语 |
| в | — | v | 俄⁠语 |
| г | — | g | 俄⁠语 |
| е | — | e | 俄⁠语 |
| з | — | z | 俄⁠语 |
| к | — | k | 俄⁠语 |
| н | — | n | 俄⁠语 |
| о | — | o | 俄⁠语 |

### 优化变化

均分 74.1 · 淘汰 3 · 择优 197 · 同字异读 940 处（合法异读 686 · 疑似普通话混入待核 254）（[明细](data/meta/conflicts.json)）

<details>
<summary><b>各语言条数（129 种，点开看）</b></summary>

| 语言 | 词表（条） | 单字表（字） |
| --- | ---: | ---: |
| [粤语](data/yue.json) | 12,071 | 8,666 |
| [吴语](data/wuu.json) | 3,077 条（多字词 87 · 单字条目 2,990） | 9,668 字 |
| [普通话](data/zh.json) | 3,088 | 6,002 |
| [晋语](data/cjy.json) | 3,000 | 5,037 |
| [湘语](data/hsn.json) | 3,000 | 4,982 |
| [东北话](data/dongbei.json) | 3,000 | 4,922 |
| [客家话](data/hak.json) | 3,000 | 4,417 |
| [四川话](data/sichuan.json) | 3,000 | 4,151 |
| [赣语](data/gan.json) | 3,000 | 3,867 |
| [蛮讲话（温州泰顺）](data/manjiang.json) | 3,000 | 3,565 |
| [日语](data/ja.json) | 3,155 | 2,072 |
| [加利西亚语](data/gl.json) | 3,147 | 38 |
| [塔吉克语](data/tg.json) | 3,149 | 35 |
| [威尔士语](data/cy.json) | 3,144 | 39 |
| [斯洛文尼亚语](data/sl.json) | 3,150 | 32 |
| [阿尔巴尼亚语](data/sq.json) | 3,150 | 30 |
| [加泰罗尼亚语](data/ca.json) | 3,144 | 35 |
| [爱沙尼亚语](data/et.json) | 3,150 | 28 |
| [拉脱维亚语](data/lv.json) | 3,146 | 24 |
| [泰语](data/th.json) | 3,085 | 51 |
| [希腊语](data/el.json) | 3,076 | 41 |
| [希伯来语](data/he.json) | 3,063 | 27 |
| [白俄罗斯语](data/be.json) | 2,999 | 32 |
| [马其顿语](data/mk.json) | 2,999 | 32 |
| [印地语](data/hi.json) | 2,876 | 45 |
| [冰岛语](data/is.json) | 2,819 | 31 |
| [乌克兰语](data/uk.json) | 2,686 | 36 |
| [巴斯克语](data/eu.json) | 2,521 | 28 |
| [印尼语](data/id.json) | 2,469 | 32 |
| [俄语](data/ru.json) | 2,091 | 51 |
| [韩语](data/ko.json) | 1,745 | 303 |
| [闽南语](data/nan.json) | 1,818 | 224 |
| [英语](data/en.json) | 1,870 | 28 |
| [希利盖农语](data/hil.json) | 1,737 | 24 |
| [切罗基语](data/chr.json) | 1,650 | 85 |
| [越南语](data/vi.json) | 1,534 | 160 |
| [格陵兰语](data/kl.json) | 1,643 | 29 |
| [信德语](data/sd.json) | 1,547 | 75 |
| [维吾尔语](data/ug.json) | 1,513 | 79 |
| [西班牙语](data/es.json) | 1,526 | 34 |
| [纳瓦霍语](data/nv.json) | 1,531 | 26 |
| [瑞典语](data/sv.json) | 1,526 | 31 |
| [阿拉伯语](data/ar.json) | 1,499 | 57 |
| [法语](data/fr.json) | 1,519 | 35 |
| [土库曼语](data/tk.json) | 1,481 | 73 |
| [塞尔维亚语](data/sr.json) | 1,500 | 53 |
| [马拉地语](data/mr.json) | 1,500 | 45 |
| [波斯语](data/fa.json) | 1,500 | 43 |
| [葡萄牙语](data/pt.json) | 1,500 | 36 |
| [匈牙利语](data/hu.json) | 1,500 | 33 |
| [捷克语](data/cs.json) | 1,500 | 32 |
| [德语](data/de.json) | 1,500 | 31 |
| [荷兰语](data/nl.json) | 1,500 | 31 |
| [土耳其语](data/tr.json) | 1,500 | 31 |
| [保加利亚语](data/bg.json) | 1,500 | 30 |
| [芬兰语](data/fi.json) | 1,500 | 30 |
| [意大利语](data/it.json) | 1,500 | 30 |
| [波兰语](data/pl.json) | 1,500 | 30 |
| [丹麦语](data/da.json) | 1,500 | 29 |
| [罗马尼亚语](data/ro.json) | 1,500 | 27 |
| [马来语](data/ms.json) | 1,500 | 26 |
| [他加禄语](data/tl.json) | 1,500 | 26 |
| [毛利语](data/mi.json) | 1,438 | 16 |
| [奥吉布瓦语](data/oj.json) | 1,406 | 23 |
| [梵语](data/sa.json) | 1,310 | 52 |
| [克丘亚语](data/qu.json) | 1,296 | 26 |
| [阿法尔语](data/aa.json) | 1,194 | 23 |
| [奥罗莫语](data/om.json) | 1,127 | 25 |
| [夏威夷语](data/haw.json) | 1,049 | 19 |
| [帕皮阿门托语](data/pap.json) | 980 | 36 |
| [祖鲁语](data/zu.json) | 745 | 26 |
| [苗语](data/hmn.json) | 631 | 129 |
| [塞索托语](data/st.json) | 671 | 22 |
| [吉尔吉斯语](data/ky.json) | 432 | 47 |
| [班巴拉语](data/bm.json) | 441 | 32 |
| [提格里尼亚语](data/ti.json) | 467 | 1 |
| [俾路支语](data/bal.json) | 427 | 37 |
| [斐济语](data/fj.json) | 433 | 24 |
| [萨摩亚语](data/sm.json) | 425 | 17 |
| [因纽特语](data/iu.json) | 381 | 19 |
| [挪威语](data/no.json) | 282 | 27 |
| [古苗语](data/gumiao.json) | 174 | 118 |
| [汤加语](data/to.json) | 268 | 18 |
| [鞑靼语](data/tt.json) | 141 | 58 |
| [巴利语](data/pi.json) | 138 | 47 |
| [普什图语](data/ps.json) | 150 | 34 |
| [斯洛伐克语](data/sk.json) | 149 | 32 |
| [马耳他语](data/mt.json) | 150 | 25 |
| [巴什基尔语](data/ba.json) | 143 | 31 |
| [阿斯图里亚斯语](data/ast.json) | 143 | 29 |
| [立陶宛语](data/lt.json) | 150 | 21 |
| [乌德穆尔特语](data/udm.json) | 138 | 29 |
| [科萨语](data/xh.json) | 141 | 26 |
| [爪哇语](data/jv.json) | 146 | 20 |
| [拉迪诺语](data/lad.json) | 131 | 34 |
| [意第绪语](data/yi.json) | 139 | 26 |
| [卢森堡语](data/lb.json) | 138 | 26 |
| [林堡语](data/li.json) | 134 | 30 |
| [沃洛夫语](data/wo.json) | 138 | 26 |
| [绍纳语](data/sn.json) | 140 | 23 |
| [南非荷兰语](data/af.json) | 137 | 25 |
| [阿拉贡语](data/an.json) | 136 | 26 |
| [奥克语](data/oc.json) | 138 | 24 |
| [罗姆语](data/rom.json) | 135 | 27 |
| [雅库特语](data/sah.json) | 128 | 34 |
| [斯威士语](data/ss.json) | 140 | 22 |
| [富拉语](data/ff.json) | 139 | 22 |
| [康沃尔语](data/kw.json) | 138 | 23 |
| [法罗语](data/fo.json) | 134 | 26 |
| [林加拉语](data/ln.json) | 136 | 24 |
| [布列塔尼语](data/br.json) | 133 | 26 |
| [爱尔兰语](data/ga.json) | 135 | 24 |
| [马恩语](data/gv.json) | 133 | 25 |
| [通布卡语](data/tum.json) | 134 | 24 |
| [巽他语](data/su.json) | 134 | 23 |
| [伊洛卡诺语](data/ilo.json) | 134 | 22 |
| [卡累利阿语](data/krl.json) | 134 | 22 |
| [约鲁巴语](data/yo.json) | 134 | 21 |
| [齐切瓦语](data/ny.json) | 128 | 24 |
| [马达加斯加语](data/mg.json) | 130 | 21 |
| [基库尤语](data/ki.json) | 131 | 19 |
| [埃维语](data/ee.json) | 123 | 26 |
| [奥里亚语](data/or.json) | 143 | 6 |
| [藏语](data/bo.json) | 125 | 20 |
| [宿务语](data/ceb.json) | 123 | 22 |
| [楚瓦什语](data/cv.json) | 116 | 26 |
| [阿萨姆语](data/as.json) | 136 | 0 |
| [邦板牙语](data/pam.json) | 113 | 19 |
| [阿坎语](data/ak.json) | 111 | 18 |

吴语：词表与单字表分开计，均为吴语/苏州/上海/绍兴/越白五张分表合并后按词形/字形去重，不再五表相加；同一字在各分表的不同读音保留在后台数据。

</details>

<!-- lexicon-auto:end -->

## 怎么用

- **生成注音/翻译**：工具自动拉本仓库词表（6 小时内不重复拉），本机已学优先，本地命中直接用。
- **越用越准**：大模型补读成功、手动修正自动存本机，按语言分库，不自动上传整份词库。
- **贡献即同步**：登录贡献歌词后，本首注音词条自动进 `contrib/<用户名>.json`（有写权限直推，无写权限自动提 PR），失败不影响歌词贡献；同步工作流自动把贡献词条并入正式词表（只增不覆盖、冲突保留原读音），工具下次拉取即用上，越贡献越准。

## 贡献

1. 在工具里生成/修正注音，确认读音正确。
2. 一键贡献歌词自动同步；也可导出词库 JSON 放 `contrib/` 提 PR，注明来源。
3. 审核合并后并入 `data/<lang>.json`，同步回工具。

读音规范：全小写、逐词空格；日语只出日语罗马音；粤语粤拼不带声调数字；苗语/古苗语 RPA 声调尾字母不能省；拉丁词不进注音。

<details>
<summary><b>结构与格式</b></summary>

```
data/index.json        总索引（语言、条数、sha256）
data/<lang>.json       词表 {lang, name, count, entries:[{text, roman, source}]}
data/char/<lang>.json  单字表 {lang, name, count, source, entries:[{text, roman:[...]}]}
data/meta/             最近新增、优化变化、质量报告
contrib/               贡献自动同步的注音词条
logs/fetch/            每日抓包日志（latest.md 为最新）
scripts/               校验、索引、抓包、自我升级
```

语言代码与工具一致：`yue` 粤语、`nan` 闽南语、`hak` 客家话、`wuu` 吴语、`manjiang` 蛮讲话（温州泰顺）、`sichuan` 四川话、`hsn` 湘语、`gan` 赣语、`cjy` 晋语、`dongbei` 东北话、`hmn` 苗语、`gumiao` 古苗语、`ja` 日语、`ko` 韩语、`th` 泰语、`vi` 越南语、`ru` 俄语、`uk` 乌克兰语。吴语新词条进 `wuu`。

工具导出格式：`{"format":"ttml-lexicon","version":1,"langs":{"gumiao":{"蝴蝶妈妈":"mais bangx mais lief"}},"translations":{...}}`，导入同格式合并（冲突保留本机并报告）。

</details>

<details>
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

</details>

<details>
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

</details>

<p align="center">运营者：Rock · <a href="https://github.com/rock-ttml/ttml-editor">工具仓库</a> · <a href="https://rock-ttml.github.io/ttml-editor/notice.html">使用须知</a></p>
