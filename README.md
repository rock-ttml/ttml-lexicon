<p align="center"><a href="https://rock-ttml.github.io/ttml-lexicon/"><img src="assets/logo-rounded.svg" width="96" alt="TTML Lexicon"></a></p>

<h1 align="center">TTML Lexicon</h1>

<p align="center">AI 注音词库 · 中国方言与国际语言<br>
<a href="https://rock-ttml.github.io/ttml-editor/">工具站</a> · <a href="https://github.com/rock-ttml/ttml-lyrics">歌词库</a> · <a href="logs/fetch/latest.md">抓包日志</a> · <a href="https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml">Actions</a></p>

[TTML Editor](https://rock-ttml.github.io/ttml-editor/) 的注音词库：方言与国际语言的词表、单字读音表。工具生成注音/翻译时自动拉取合并，本地命中不调大模型、省额度；大模型补读与手动修正存本机学习词库，一键贡献歌词时注音词条自动同步到本仓库。

<!-- lexicon-auto:start -->
## 词库一览

**12788** 条词表 · **69791** 字单字表 · 覆盖 **25/46** 种语言 · 更新 2026-12-29

### 🆕 最近新增

2026-12-29 · 来源 cc-canto-cc-by-sa-3.0

| 词 | 读音 | 语言 |
| --- | --- | --- |
| 㗎啦 | gaa3 laa1 | 粤语 |
| 淡水 | taam5 seoi2 | 粤语 |
| 唔准 | m4 zeon2 | 粤语 |
| 瞓觉 | fan3 gaau3 | 粤语 |
| 湿度 | sap1 dou6 | 粤语 |
| 边度 | bin1 dou6 | 粤语 |
| 電話 | din6 waa2 | 粤语 |
| 飲茶 | jam2 caa4 | 粤语 |
| 限度 | haan6 dou6 | 粤语 |
| 视野 | si6 je5 | 粤语 |

### ✨ 优化变化

质量评分 65325 条（均分 20.6）· 淘汰低质 0 条 · 冲突择优 0 处 · 词表/单字表冲突 821 处（以词表为准）

<details>
<summary><b>🌐 各语言条数（26 种，点开看）</b></summary>

| 语言 | 词表 | 单字表 |
| --- | ---: | ---: |
| [吴语](data/wuu.json) | 735 | 29420 |
| [粤语](data/yue.json) | 9165 | 8691 |
| [晋语](data/cjy.json) | 109 | 5036 |
| [湘语](data/hsn.json) | 111 | 4979 |
| [东北话](data/dongbei.json) | 118 | 4900 |
| [客家话](data/hak.json) | 104 | 4387 |
| [四川话](data/sichuan.json) | 139 | 4149 |
| [赣语](data/gan.json) | 109 | 3859 |
| [蛮讲话（温州泰顺）](data/zhuji.json) | 149 | 3532 |
| [日语](data/ja.json) | 466 | 755 |
| [意大利语](data/it.json) | 200 | 0 |
| [荷兰语](data/nl.json) | 200 | 0 |
| [瑞典语](data/sv.json) | 200 | 0 |
| [闽南语](data/nan.json) | 178 | 0 |
| [古苗语](data/gumiao.json) | 174 | 0 |
| [乌克兰语](data/uk.json) | 149 | 0 |
| [苗语](data/hmn.json) | 142 | 0 |
| [匈牙利语](data/hu.json) | 100 | 0 |
| [俄语](data/ru.json) | 39 | 47 |
| [泰语](data/th.json) | 70 | 0 |
| [希腊语](data/el.json) | 30 | 36 |
| [韩语](data/ko.json) | 61 | 0 |
| [越南语](data/vi.json) | 40 | 0 |
| [英语](data/en.json) | 0 | 0 |
| [西班牙语](data/es.json) | 0 | 0 |
| [普通话](data/zh.json) | 0 | 0 |

缺口语言：ar、he、hi、fa、mr、bg、sr、mk、be、id、ms、tl、fr、de、pt、tr、pl、cs、da、fi、ro（靠每日抓包、大模型补读与贡献积累）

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

每天北京时间 08:30 工作流自动跑：从维基词典 kaikki.org（CC BY-SA 4.0）轮转抓 12 种语言增量入仓（抓包清单 157 种语言，查 robots、限速、每语言最多新增 150 条、冲突不覆盖），随后质量评分淘汰低质、冲突择优、校验、重建索引与本页一览，自动提交。

- [最新抓包日志](logs/fetch/latest.md) · [全部日志（每天一份）](logs/fetch/README.md)
- [词库统计](STATS.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)

</details>

<details>
<summary><b>授权与来源</b></summary>

- 苗语/古苗语 RPA 词表：维基词典白苗语数据（kaikki.org），CC BY-SA 4.0。
- 粤语词表/单字表扩充：CC-Canto 与 CC-CEDICT 粤语读音（© Pleco Software，cccanto.org），CC BY-SA 3.0；每日抓包粤语优先（维基词典 kaikki.org 粤拼）。
- 方言单字表：汉字音典 MCPDict（MIT）；吴语含小学堂吴语资料库（PDM）上海三林塘补字。
- 其余种子随工具以 AGPL-3.0 发布；贡献词条默认 CC BY-SA 4.0，提 PR 即视为同意。
- 每条 `source` 标注来源，冲突以文件内标注为准。

</details>

<p align="center">运营者：Rock · <a href="https://github.com/rock-ttml/ttml-editor">工具仓库</a> · <a href="https://rock-ttml.github.io/ttml-editor/notice.html">使用须知</a></p>
