<p align="center"><a href="https://rock-ttml.github.io/ttml-lexicon/"><img src="assets/logo-rounded.svg" width="96" alt="TTML Lexicon"></a></p>

<h1 align="center">TTML Lexicon</h1>

<p align="center">AI 注音词库 · 中国方言与国际语言<br>
<a href="https://rock-ttml.github.io/ttml-editor/">工具站</a> · <a href="https://github.com/rock-ttml/ttml-lyrics">歌词库</a> · <a href="https://rock-ttml.github.io/ttml-lexicon/">词库网页</a> · <a href="STATS.md">统计</a> · <a href="logs/fetch/latest.md">抓包日志</a> · <a href="https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml">Actions</a></p>

[TTML Editor](https://rock-ttml.github.io/ttml-editor/) 的注音词库：方言与国际语言的词表、单字读音表。工具生成注音/翻译时自动拉取合并，本地命中不调大模型、省额度；大模型补读与手动修正存本机学习词库，一键贡献歌词时注音词条自动同步到本仓库。

<!-- lexicon-auto:start -->
## 词库一览

**122,900** 条词表（去重） · **59,583** 字单字表（去重） · 覆盖 **46/46** 种语言 · 更新 2026-12-29

### 🆕 最近新增

2026-12-29 · 来源 char-table:词表单字条目转入 + 字母表标准转写（build_char_tables.py 每日自动补齐）

| 原文 | 翻译 | 音译 | 语言 |
| --- | --- | --- | --- |
| A | — | a | 土库曼语 |
| B | — | b | 土库曼语 |
| E | — | e | 土库曼语 |
| G | — | g | 土库曼语 |
| H | — | h | 土库曼语 |
| M | — | m | 土库曼语 |
| O | — | o | 土库曼语 |
| R | — | r | 土库曼语 |
| S | — | s | 土库曼语 |
| T | — | t | 土库曼语 |

### ✨ 优化变化

质量评分 203750 条（均分 55.0）· 淘汰低质 0 条 · 冲突择优 0 处 · 词表/单字表同字异读 829 处（方言口语读/粤语多音字，以词表为准，明细见 [data/meta/conflicts.json](data/meta/conflicts.json)）· 每日自动清理垃圾条目、规范化与去重（scripts/optimize_lexicon.py）

<details>
<summary><b>🌐 各语言条数（63 种，点开看）</b></summary>

| 语言 | 词表（条） | 单字表（字） |
| --- | ---: | ---: |
| [粤语](data/yue.json) | 11,998 | 8,665 |
| [吴语](data/wuu.json) | 3,077 条（多字词 87 · 单字条目 2,990） | 9,668 字 |
| [普通话](data/zh.json) | 3,000 | 5,998 |
| [晋语](data/cjy.json) | 3,000 | 5,037 |
| [湘语](data/hsn.json) | 3,000 | 4,982 |
| [东北话](data/dongbei.json) | 3,000 | 4,922 |
| [客家话](data/hak.json) | 3,000 | 4,417 |
| [四川话](data/sichuan.json) | 3,000 | 4,151 |
| [赣语](data/gan.json) | 3,000 | 3,867 |
| [蛮讲话（温州泰顺）](data/zhuji.json) | 3,000 | 3,565 |
| [日语](data/ja.json) | 2,581 | 1,861 |
| [泰语](data/th.json) | 3,085 | 51 |
| [希腊语](data/el.json) | 3,076 | 41 |
| [希伯来语](data/he.json) | 3,060 | 27 |
| [白俄罗斯语](data/be.json) | 2,999 | 32 |
| [马其顿语](data/mk.json) | 2,999 | 32 |
| [印地语](data/hi.json) | 2,876 | 45 |
| [乌克兰语](data/uk.json) | 2,686 | 36 |
| [印尼语](data/id.json) | 2,469 | 32 |
| [俄语](data/ru.json) | 2,062 | 51 |
| [韩语](data/ko.json) | 1,572 | 207 |
| [闽南语](data/nan.json) | 1,627 | 140 |
| [切罗基语](data/chr.json) | 1,650 | 85 |
| [越南语](data/vi.json) | 1,534 | 160 |
| [格陵兰语](data/kl.json) | 1,643 | 29 |
| [信德语](data/sd.json) | 1,547 | 75 |
| [维吾尔语](data/ug.json) | 1,513 | 79 |
| [纳瓦霍语](data/nv.json) | 1,531 | 26 |
| [阿拉伯语](data/ar.json) | 1,499 | 57 |
| [土库曼语](data/tk.json) | 1,481 | 73 |
| [塞尔维亚语](data/sr.json) | 1,500 | 53 |
| [马拉地语](data/mr.json) | 1,500 | 45 |
| [波斯语](data/fa.json) | 1,500 | 43 |
| [葡萄牙语](data/pt.json) | 1,500 | 36 |
| [法语](data/fr.json) | 1,500 | 35 |
| [西班牙语](data/es.json) | 1,500 | 34 |
| [匈牙利语](data/hu.json) | 1,500 | 33 |
| [捷克语](data/cs.json) | 1,500 | 32 |
| [德语](data/de.json) | 1,500 | 31 |
| [荷兰语](data/nl.json) | 1,500 | 31 |
| [瑞典语](data/sv.json) | 1,500 | 31 |
| [土耳其语](data/tr.json) | 1,500 | 31 |
| [保加利亚语](data/bg.json) | 1,500 | 30 |
| [芬兰语](data/fi.json) | 1,500 | 30 |
| [意大利语](data/it.json) | 1,500 | 30 |
| [波兰语](data/pl.json) | 1,500 | 30 |
| [丹麦语](data/da.json) | 1,500 | 29 |
| [英语](data/en.json) | 1,500 | 27 |
| [罗马尼亚语](data/ro.json) | 1,500 | 27 |
| [马来语](data/ms.json) | 1,500 | 26 |
| [他加禄语](data/tl.json) | 1,500 | 26 |
| [毛利语](data/mi.json) | 1,438 | 16 |
| [奥吉布瓦语](data/oj.json) | 1,406 | 23 |
| [克丘亚语](data/qu.json) | 1,296 | 26 |
| [夏威夷语](data/haw.json) | 1,049 | 19 |
| [帕皮阿门托语](data/pap.json) | 980 | 36 |
| [苗语](data/hmn.json) | 631 | 129 |
| [俾路支语](data/bal.json) | 424 | 37 |
| [斐济语](data/fj.json) | 412 | 24 |
| [萨摩亚语](data/sm.json) | 410 | 17 |
| [因纽特语](data/iu.json) | 364 | 19 |
| [古苗语](data/gumiao.json) | 174 | 118 |
| [汤加语](data/to.json) | 251 | 18 |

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

语言代码与工具一致：`yue` 粤语、`nan` 闽南语、`hak` 客家话、`wuu` 吴语、`zhuji` 蛮讲话（温州泰顺）、`sichuan` 四川话、`hsn` 湘语、`gan` 赣语、`cjy` 晋语、`dongbei` 东北话、`hmn` 苗语、`gumiao` 古苗语、`ja` 日语、`ko` 韩语、`th` 泰语、`vi` 越南语、`ru` 俄语、`uk` 乌克兰语。吴语新词条进 `wuu`。

工具导出格式：`{"format":"ttml-lexicon","version":1,"langs":{"gumiao":{"蝴蝶妈妈":"mais bangx mais lief"}},"translations":{...}}`，导入同格式合并（冲突保留本机并报告）。

</details>

<details>
<summary><b>每日抓包与自我升级</b></summary>

每天北京时间 08:30 工作流自动跑：先广度抓包（维基词典 kaikki.org，CC BY-SA 4.0，轮转 12 种语言、每语言最多新增 150 条），再深度大扩（像粤语一次扩 9000 条那样每天进行：1 个重点语言攻坚 + 2 个语言轮转，每语言最多新增 3000 条、单表封顶 12000 条；粤语续扩 CC-Canto、普通话 CC-CEDICT、方言单字表转词条、其余语言 kaikki 大段顺序推进），随后贡献并入、质量评分淘汰低质、冲突择优、重建索引与统计、自动优化本页与词库网页排版、校验，自动提交。词库新增多少，本页一览、统计与词库网页就自动跟随变化。

- [最新抓包日志](logs/fetch/latest.md) · [全部日志（每天一份）](logs/fetch/README.md)
- [词库统计](STATS.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)

</details>

<details>
<summary><b>授权与来源</b></summary>

- 苗语/古苗语 RPA 词表：维基词典白苗语数据（kaikki.org），CC BY-SA 4.0。
- 粤语词表/单字表扩充：CC-Canto 与 CC-CEDICT 粤语读音（© Pleco Software，cccanto.org），CC BY-SA 3.0；每日大扩粤语优先续扩至封顶。
- 普通话词表扩充：CC-CEDICT（CC BY-SA 4.0，mdbg.net 分发），每日大扩批量入仓。
- 每日大扩其余语言：维基词典 kaikki.org（CC BY-SA 4.0）大段顺序推进，方言单字表转词条（汉字音典 MIT 等）。
- 方言单字表：汉字音典 MCPDict（MIT）；吴语含小学堂吴语资料库（PDM）上海三林塘补字。
- 其余种子随工具以 AGPL-3.0 发布；贡献词条默认 CC BY-SA 4.0，提 PR 即视为同意。
- 每条 `source` 标注来源，冲突以文件内标注为准。

</details>

<p align="center">运营者：Rock · <a href="https://github.com/rock-ttml/ttml-editor">工具仓库</a> · <a href="https://rock-ttml.github.io/ttml-editor/notice.html">使用须知</a></p>
