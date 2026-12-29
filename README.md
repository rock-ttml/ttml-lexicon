<p align="center"><a href="https://rock-ttml.github.io/ttml-editor/"><img src="assets/logo-rounded.svg" width="112" alt="TTML Editor"></a></p>

<h1 align="center">TTML Lexicon · AI 注音词库</h1>

[TTML Editor](https://rock-ttml.github.io/ttml-editor/) 的注音词库仓库：中国方言与国际语言的词表、单字读音表，以及工具本机「AI 学习词库」的导出格式与贡献入口。

工具注音区与翻译区都绑定本仓库：

- **注音区**（注音设置 → 本机 AI 学习词库）：入口链本仓库；点「生成注音」时自动拉取本仓库词表合并进本机（6 小时内不重复拉，本机已学词条优先、不被仓库覆盖），生成本地优先命中。
- **大模型 API**：注音/翻译请求会注入词库命中条目（已定读音/译法必须照用）；本地整行/整段命中直接用词库、不调 API 省额度，注音只把本地缺的段发给大模型。
- **翻译区**（翻译设置 → 翻译学习词库）：入口链本仓库；手动修正的翻译自动存本机，点「生成翻译」时先用学习词条填空行再生成其余。
- 大模型补读成功、手动修正的注音/翻译存**本机**学习词库（按语言分库、不自动上传）。**一键贡献歌词时自动同步注音**：登录 GitHub 点「贡献歌词」成功后，本首歌的注音词条自动同步到本仓库 `contrib/<用户名>.json`（有写权限直推、无写权限自动 fork 提 PR），不用额外操作，失败不阻断歌词贡献；只传所贡献歌词的注音词条，不上传整份本机学习词库。

> ## 👀 [打开词库展示页（最近新增 · 优化变化 · 各语言条数样例 · 搜索）](https://rock-ttml.github.io/ttml-lexicon/)
>
> 点进去即可看：最近新增词条（日期/语言/词/读音/来源）、优化择优/淘汰变化、各语言条数与样例、全文搜索。

## 结构

```
data/
  index.json        总索引（语言、条数、文件）
  <lang>.json       词表：{lang, name, count, entries:[{text, roman, source}]}
  char/<lang>.json  单字读音表：{lang, name, count, source, entries:[{text, roman:[...]}]}
contrib/            贡献自动同步的注音词条（<用户名>.json）；手动导出也可放这里提 PR
scripts/            validate.py 结构校验、build_index.py 统计索引、sync_from_tool.mjs 从工具仓同步种子
logs/fetch/         抓包日志：每天一份按日期归档（latest.md 为最新一次）
工作流：push 校验+索引统计自动更新；每天 08:30（北京时间）从工具仓同步内置词库种子（只增不删）
.github/            校验工作流、PR 模板、词条纠错 Issue 模板
```

语言代码与工具一致：`yue` 粤语、`nan` 闽南语、`hak` 客家话、`wuu` 吴语、`zhuji` 蛮讲话（温州泰顺）、`sichuan` 四川话、`hsn` 湘语、`gan` 赣语、`cjy` 晋语、`dongbei` 东北话、`hmn` 苗语、`gumiao` 古苗语、`ja` 日语、`ko` 韩语、`th` 泰语、`vi` 越南语、`ru` 俄语。`shaoxing`/`suzhou`/`shanghai`/`yuebai` 是旧表（已并入吴语），保留作历史数据，新词条请进 `wuu`。

当前数据：词表 22 种语言共 2853 条，单字表 15 种语言共 61672 字，覆盖 19/46 种注音语言。**[词库统计（每种语言条数，自动生成）](STATS.md)** · [最新抓包日志](logs/fetch/latest.md) · [Actions 运行页](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)。改数据后跑 `python3 scripts/build_index.py` 重建索引与统计页，`python3 scripts/validate.py` 校验（CI 同步校验，索引不一致会拦截）。

## 导出 / 导入格式

工具导出的学习词库 JSON：

```json
{
  "format": "ttml-lexicon",
  "version": 1,
  "exportedAt": "2026-12-29T02:00:00.000Z",
  "translations": { "zh-Hans": { "原文行": "译文" } },
  "langs": {
    "gumiao": { "蝴蝶妈妈": "mais bangx mais lief" },
    "wuu": { "阿拉": "a la" }
  }
}
```

工具「导入词库」接受同格式文件，合并进本机学习词库（同词不同读音保留本机并报告冲突），不覆盖内置词库。

## 贡献

1. 在工具里生成/修正注音，学习词库自动积累。
2. 一键贡献歌词即自动同步本首歌注音词条到 `contrib/<用户名>.json`；也可手动导出 JSON 提 PR。
3. 手动提 PR 时把文件放 `contrib/<lang>-<用户名>.json`，只放你确认读音正确的词条，注明来源（大模型补读/手动修正/词典）。
4. 维护者审核合并后，词条会并入 `data/<lang>.json` 并同步回工具内置表。

读音规范：注音全小写、逐词空格分开；日语只出日语罗马音不混拼音；粤语粤拼默认不带声调数字；苗语/古苗语用 RPA 拼写（声调尾字母 b/s/m/v/j/g/d 不能省）；英语等拉丁词不进注音。

## 授权与来源

- 苗语/古苗语 RPA 词表：维基词典白苗语数据（kaikki.org 结构化提取），CC BY-SA 4.0。
- 方言单字表：汉字音典 MCPDict，MIT；吴语另含小学堂吴语资料库（PDM）上海（三林塘）补字。
- 其余种子词表为 TTML Editor 内置表，随工具以 AGPL-3.0 发布；用户贡献词条默认按 CC BY-SA 4.0 授权本仓库再分发，提 PR 即视为同意。
- 各文件 `source` 字段标注单条来源，冲突时以文件内标注为准。

## 相关

- 工具站：https://rock-ttml.github.io/ttml-editor/
- 工具仓库：https://github.com/rock-ttml/ttml-editor
- 歌词仓库：https://github.com/rock-ttml/ttml-lyrics

## 词库优化（2026-12-29）

- `data/index.json` 每表带 `sha256`/`bytes`，工具拉取只下变更表（增量缓存），6 小时内不重复拉。
- 冲突处理：导入/拉取同词不同读音保留本机版本并报告冲突条数，不静默覆盖；`scripts/normalize.py` 合并完全重复、冲突保留首条并报告。
- 统计：`stats` 含覆盖语言数（46 种注音语言中已覆盖 19 种）、缺口语言清单 `missing_langs`、词表/单字表冲突数；缺口语言暂无种子数据，不硬凑，靠大模型补读与用户贡献积累。
- 校验：`validate.py` 查归一化重复、词表缺 `source`、index 的 count/sha256 一致性。
- 工具注音区显示本机条数、各语言条数、本地命中率与上次拉取新增/冲突。

## 自我升级

同步工作流每天自动跑 `scripts/self_upgrade.py`：质量评分淘汰 ai/contrib 低质无效条目（种子/人工永不删）、同词冲突自动选高频/高分、词表与单字表冲突以词表为准，缺口语言生成大模型补种建议 `data/meta/seed-suggestions.json`（不编造词条，核实后 PR 入仓），质量报告 `data/meta/quality.json`。工具端定期增量拉取、本机学习条目同样评分淘汰与冲突择优。

## 每日抓包

同步工作流每天北京时间 08:30 跑 `scripts/fetch_sources.py`：从维基词典 kaikki.org（CC BY-SA 4.0）轮转抓 5 种语言（缺口优先、薄表补抓），先查 robots、明确 UA、每语言只 Range 取 4MB 小段、间隔 2 秒、每语言最多新增 100 条，逐条标注来源 `wiktionary-kaikki-cc-by-sa`，冲突不覆盖，随后自我升级、校验、重建索引并自动提交。

**抓包日志（点进去查看）**：

- [最新一次抓包日志](logs/fetch/latest.md)
- [全部抓包日志（按日期归档，每天一份）](logs/fetch/README.md)
- [Actions 运行页（词库同步工作流）](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)

每次抓包自动写 `logs/fetch/YYYY-MM-DD.md`（北京时间，同日多次运行追加小节）并随工作流自动提交入仓，日志里有抓取语言、每种新增条数、新增样例、失败原因与本次 Actions 运行链接。
