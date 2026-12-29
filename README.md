# TTML Lexicon · AI 注音词库

[TTML Editor](https://rock-ttml.github.io/ttml-editor/) 的注音词库仓库：中国方言与国际语言的词表、单字读音表，以及工具本机「AI 学习词库」的导出格式与贡献入口。

工具里大模型补读成功、手动修正的注音会存进**本机**学习词库（按语言分库、本地优先命中、不自动上传）。愿意分享时，在工具「注音设置」里点「导出词库」得到 JSON，再到本仓库提 Pull Request，或点「同步到词库仓库」登录后直接提 PR——**不点就不会上传任何本机数据**。

## 结构

```
data/
  index.json        总索引（语言、条数、文件）
  <lang>.json       词表：{lang, name, count, entries:[{text, roman, source}]}
  char/<lang>.json  单字读音表：{lang, name, count, source, entries:[{text, roman:[...]}]}
contrib/            用户导出的学习词库放这里提 PR（文件名 <lang>-<用户名>.json）
scripts/            validate.py 结构校验、build_index.py 统计索引
.github/            校验工作流、PR 模板、词条纠错 Issue 模板
```

语言代码与工具一致：`yue` 粤语、`nan` 闽南语、`hak` 客家话、`wuu` 吴语、`zhuji` 蛮讲话（温州泰顺）、`sichuan` 四川话、`hsn` 湘语、`gan` 赣语、`cjy` 晋语、`dongbei` 东北话、`hmn` 苗语、`gumiao` 古苗语、`ja` 日语、`ko` 韩语、`th` 泰语、`vi` 越南语、`ru` 俄语。`shaoxing`/`suzhou`/`shanghai`/`yuebai` 是旧表（已并入吴语），保留作历史数据，新词条请进 `wuu`。

当前种子数据（2026-12-29 从工具内置表导出）：词表 21 个语言共 2833 条，单字表 15 个语言共 61672 字。其中古苗语 174 条、苗语 142 条、日语词表 436 条、粤语词表 165 条。统计见 `data/index.json` 的 `stats`，改数据后跑 `python3 scripts/build_index.py` 重建，`python3 scripts/validate.py` 校验结构（CI 同步校验，索引不一致会拦截）。

## 导出 / 导入格式

工具导出的学习词库 JSON：

```json
{
  "format": "ttml-lexicon",
  "version": 1,
  "exportedAt": "2026-12-29T02:00:00.000Z",
  "langs": {
    "gumiao": { "蝴蝶妈妈": "mais bangx mais lief" },
    "wuu": { "阿拉": "a la" }
  }
}
```

工具「导入词库」接受同格式文件，合并进本机学习词库（同词以导入为准），不覆盖内置词库。

## 贡献

1. 在工具里生成/修正注音，学习词库自动积累。
2. 点「导出词库」下载 JSON，或点「同步到词库仓库」登录 GitHub 后自动 fork 提 PR。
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
