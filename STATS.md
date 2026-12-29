# 词库统计

更新：2026-12-29 · [← 返回 README](README.md) · [最新抓包日志](logs/fetch/latest.md) · [Actions](https://github.com/rock-ttml/ttml-lexicon/actions/workflows/sync.yml)

- 词表：73 种语言 · 124,856 条（去重）
- 单字表：73 种语言 · 59,869 字（去重）
- 吴语：词表 3,077 条（多字词 87 · 单字条目 2,990）、单字表 9,668 字，五张分表合并去重（五表相加为 3,609 / 29,548，重复计数不作展示）
- 覆盖：46/46 种注音语言，缺口 0 种（无）
- 词表/单字表冲突：829 处（以词表为准，逐步核对）

## 词表

| 语言 | 代码 | 条数（去重） | 文件 |
| --- | --- | ---: | --- |
| 粤语 | `yue` | 11,998 | [data/yue.json](data/yue.json) |
| 泰语 | `th` | 3,085 | [data/th.json](data/th.json) |
| 吴语 | `wuu` | 3,077 条（多字词 87 · 单字条目 2,990） | [data/wuu.json](data/wuu.json) |
| 希腊语 | `el` | 3,076 | [data/el.json](data/el.json) |
| 希伯来语 | `he` | 3,063 | [data/he.json](data/he.json) |
| 晋语 | `cjy` | 3,000 | [data/cjy.json](data/cjy.json) |
| 东北话 | `dongbei` | 3,000 | [data/dongbei.json](data/dongbei.json) |
| 赣语 | `gan` | 3,000 | [data/gan.json](data/gan.json) |
| 客家话 | `hak` | 3,000 | [data/hak.json](data/hak.json) |
| 湘语 | `hsn` | 3,000 | [data/hsn.json](data/hsn.json) |
| 四川话 | `sichuan` | 3,000 | [data/sichuan.json](data/sichuan.json) |
| 普通话 | `zh` | 3,000 | [data/zh.json](data/zh.json) |
| 蛮讲话（温州泰顺） | `zhuji` | 3,000 | [data/zhuji.json](data/zhuji.json) |
| 白俄罗斯语 | `be` | 2,999 | [data/be.json](data/be.json) |
| 马其顿语 | `mk` | 2,999 | [data/mk.json](data/mk.json) |
| 印地语 | `hi` | 2,876 | [data/hi.json](data/hi.json) |
| 乌克兰语 | `uk` | 2,686 | [data/uk.json](data/uk.json) |
| 日语 | `ja` | 2,599 | [data/ja.json](data/ja.json) |
| 印尼语 | `id` | 2,469 | [data/id.json](data/id.json) |
| 俄语 | `ru` | 2,062 | [data/ru.json](data/ru.json) |
| 英语 | `en` | 1,870 | [data/en.json](data/en.json) |
| 切罗基语 | `chr` | 1,650 | [data/chr.json](data/chr.json) |
| 格陵兰语 | `kl` | 1,643 | [data/kl.json](data/kl.json) |
| 闽南语 | `nan` | 1,627 | [data/nan.json](data/nan.json) |
| 韩语 | `ko` | 1,572 | [data/ko.json](data/ko.json) |
| 信德语 | `sd` | 1,547 | [data/sd.json](data/sd.json) |
| 越南语 | `vi` | 1,534 | [data/vi.json](data/vi.json) |
| 纳瓦霍语 | `nv` | 1,531 | [data/nv.json](data/nv.json) |
| 维吾尔语 | `ug` | 1,513 | [data/ug.json](data/ug.json) |
| 保加利亚语 | `bg` | 1,500 | [data/bg.json](data/bg.json) |
| 捷克语 | `cs` | 1,500 | [data/cs.json](data/cs.json) |
| 丹麦语 | `da` | 1,500 | [data/da.json](data/da.json) |
| 德语 | `de` | 1,500 | [data/de.json](data/de.json) |
| 西班牙语 | `es` | 1,500 | [data/es.json](data/es.json) |
| 波斯语 | `fa` | 1,500 | [data/fa.json](data/fa.json) |
| 芬兰语 | `fi` | 1,500 | [data/fi.json](data/fi.json) |
| 法语 | `fr` | 1,500 | [data/fr.json](data/fr.json) |
| 匈牙利语 | `hu` | 1,500 | [data/hu.json](data/hu.json) |
| 意大利语 | `it` | 1,500 | [data/it.json](data/it.json) |
| 马拉地语 | `mr` | 1,500 | [data/mr.json](data/mr.json) |
| 马来语 | `ms` | 1,500 | [data/ms.json](data/ms.json) |
| 荷兰语 | `nl` | 1,500 | [data/nl.json](data/nl.json) |
| 波兰语 | `pl` | 1,500 | [data/pl.json](data/pl.json) |
| 葡萄牙语 | `pt` | 1,500 | [data/pt.json](data/pt.json) |
| 罗马尼亚语 | `ro` | 1,500 | [data/ro.json](data/ro.json) |
| 塞尔维亚语 | `sr` | 1,500 | [data/sr.json](data/sr.json) |
| 瑞典语 | `sv` | 1,500 | [data/sv.json](data/sv.json) |
| 他加禄语 | `tl` | 1,500 | [data/tl.json](data/tl.json) |
| 土耳其语 | `tr` | 1,500 | [data/tr.json](data/tr.json) |
| 阿拉伯语 | `ar` | 1,499 | [data/ar.json](data/ar.json) |
| 土库曼语 | `tk` | 1,481 | [data/tk.json](data/tk.json) |
| 毛利语 | `mi` | 1,438 | [data/mi.json](data/mi.json) |
| 奥吉布瓦语 | `oj` | 1,406 | [data/oj.json](data/oj.json) |
| 克丘亚语 | `qu` | 1,296 | [data/qu.json](data/qu.json) |
| 夏威夷语 | `haw` | 1,049 | [data/haw.json](data/haw.json) |
| 帕皮阿门托语 | `pap` | 980 | [data/pap.json](data/pap.json) |
| 苗语 | `hmn` | 631 | [data/hmn.json](data/hmn.json) |
| 斐济语 | `fj` | 433 | [data/fj.json](data/fj.json) |
| 萨摩亚语 | `sm` | 425 | [data/sm.json](data/sm.json) |
| 俾路支语 | `bal` | 424 | [data/bal.json](data/bal.json) |
| 因纽特语 | `iu` | 381 | [data/iu.json](data/iu.json) |
| 汤加语 | `to` | 268 | [data/to.json](data/to.json) |
| 古苗语 | `gumiao` | 174 | [data/gumiao.json](data/gumiao.json) |
| 爱沙尼亚语 | `et` | 150 | [data/et.json](data/et.json) |
| 冰岛语 | `is` | 150 | [data/is.json](data/is.json) |
| 马耳他语 | `mt` | 150 | [data/mt.json](data/mt.json) |
| 普什图语 | `ps` | 150 | [data/ps.json](data/ps.json) |
| 斯洛文尼亚语 | `sl` | 150 | [data/sl.json](data/sl.json) |
| 阿尔巴尼亚语 | `sq` | 150 | [data/sq.json](data/sq.json) |
| 吉尔吉斯语 | `ky` | 149 | [data/ky.json](data/ky.json) |
| 斯洛伐克语 | `sk` | 149 | [data/sk.json](data/sk.json) |
| 塔吉克语 | `tg` | 149 | [data/tg.json](data/tg.json) |
| 挪威语 | `no` | 148 | [data/no.json](data/no.json) |

## 单字表

| 语言 | 代码 | 字数（去重） | 文件 |
| --- | --- | ---: | --- |
| 吴语 | `wuu` | 9,668 字 | [data/char/wuu.json](data/char/wuu.json) |
| 粤语 | `yue` | 8,665 | [data/char/yue.json](data/char/yue.json) |
| 普通话 | `zh` | 5,998 | [data/char/zh.json](data/char/zh.json) |
| 晋语 | `cjy` | 5,037 | [data/char/cjy.json](data/char/cjy.json) |
| 湘语 | `hsn` | 4,982 | [data/char/hsn.json](data/char/hsn.json) |
| 东北话 | `dongbei` | 4,922 | [data/char/dongbei.json](data/char/dongbei.json) |
| 客家话 | `hak` | 4,417 | [data/char/hak.json](data/char/hak.json) |
| 四川话 | `sichuan` | 4,151 | [data/char/sichuan.json](data/char/sichuan.json) |
| 赣语 | `gan` | 3,867 | [data/char/gan.json](data/char/gan.json) |
| 蛮讲话（温州泰顺） | `zhuji` | 3,565 | [data/char/zhuji.json](data/char/zhuji.json) |
| 日语 | `ja` | 1,861 | [data/char/ja.json](data/char/ja.json) |
| 韩语 | `ko` | 207 | [data/char/ko.json](data/char/ko.json) |
| 越南语 | `vi` | 160 | [data/char/vi.json](data/char/vi.json) |
| 闽南语 | `nan` | 140 | [data/char/nan.json](data/char/nan.json) |
| 苗语 | `hmn` | 129 | [data/char/hmn.json](data/char/hmn.json) |
| 古苗语 | `gumiao` | 118 | [data/char/gumiao.json](data/char/gumiao.json) |
| 切罗基语 | `chr` | 85 | [data/char/chr.json](data/char/chr.json) |
| 维吾尔语 | `ug` | 79 | [data/char/ug.json](data/char/ug.json) |
| 信德语 | `sd` | 75 | [data/char/sd.json](data/char/sd.json) |
| 土库曼语 | `tk` | 73 | [data/char/tk.json](data/char/tk.json) |
| 阿拉伯语 | `ar` | 57 | [data/char/ar.json](data/char/ar.json) |
| 塞尔维亚语 | `sr` | 53 | [data/char/sr.json](data/char/sr.json) |
| 俄语 | `ru` | 51 | [data/char/ru.json](data/char/ru.json) |
| 泰语 | `th` | 51 | [data/char/th.json](data/char/th.json) |
| 印地语 | `hi` | 45 | [data/char/hi.json](data/char/hi.json) |
| 马拉地语 | `mr` | 45 | [data/char/mr.json](data/char/mr.json) |
| 波斯语 | `fa` | 43 | [data/char/fa.json](data/char/fa.json) |
| 希腊语 | `el` | 41 | [data/char/el.json](data/char/el.json) |
| 俾路支语 | `bal` | 37 | [data/char/bal.json](data/char/bal.json) |
| 吉尔吉斯语 | `ky` | 36 | [data/char/ky.json](data/char/ky.json) |
| 帕皮阿门托语 | `pap` | 36 | [data/char/pap.json](data/char/pap.json) |
| 葡萄牙语 | `pt` | 36 | [data/char/pt.json](data/char/pt.json) |
| 乌克兰语 | `uk` | 36 | [data/char/uk.json](data/char/uk.json) |
| 法语 | `fr` | 35 | [data/char/fr.json](data/char/fr.json) |
| 西班牙语 | `es` | 34 | [data/char/es.json](data/char/es.json) |
| 普什图语 | `ps` | 34 | [data/char/ps.json](data/char/ps.json) |
| 匈牙利语 | `hu` | 33 | [data/char/hu.json](data/char/hu.json) |
| 塔吉克语 | `tg` | 33 | [data/char/tg.json](data/char/tg.json) |
| 白俄罗斯语 | `be` | 32 | [data/char/be.json](data/char/be.json) |
| 捷克语 | `cs` | 32 | [data/char/cs.json](data/char/cs.json) |
| 印尼语 | `id` | 32 | [data/char/id.json](data/char/id.json) |
| 马其顿语 | `mk` | 32 | [data/char/mk.json](data/char/mk.json) |
| 斯洛伐克语 | `sk` | 32 | [data/char/sk.json](data/char/sk.json) |
| 德语 | `de` | 31 | [data/char/de.json](data/char/de.json) |
| 荷兰语 | `nl` | 31 | [data/char/nl.json](data/char/nl.json) |
| 瑞典语 | `sv` | 31 | [data/char/sv.json](data/char/sv.json) |
| 土耳其语 | `tr` | 31 | [data/char/tr.json](data/char/tr.json) |
| 保加利亚语 | `bg` | 30 | [data/char/bg.json](data/char/bg.json) |
| 芬兰语 | `fi` | 30 | [data/char/fi.json](data/char/fi.json) |
| 意大利语 | `it` | 30 | [data/char/it.json](data/char/it.json) |
| 波兰语 | `pl` | 30 | [data/char/pl.json](data/char/pl.json) |
| 丹麦语 | `da` | 29 | [data/char/da.json](data/char/da.json) |
| 冰岛语 | `is` | 29 | [data/char/is.json](data/char/is.json) |
| 格陵兰语 | `kl` | 29 | [data/char/kl.json](data/char/kl.json) |
| 英语 | `en` | 28 | [data/char/en.json](data/char/en.json) |
| 希伯来语 | `he` | 27 | [data/char/he.json](data/char/he.json) |
| 罗马尼亚语 | `ro` | 27 | [data/char/ro.json](data/char/ro.json) |
| 马来语 | `ms` | 26 | [data/char/ms.json](data/char/ms.json) |
| 纳瓦霍语 | `nv` | 26 | [data/char/nv.json](data/char/nv.json) |
| 克丘亚语 | `qu` | 26 | [data/char/qu.json](data/char/qu.json) |
| 阿尔巴尼亚语 | `sq` | 26 | [data/char/sq.json](data/char/sq.json) |
| 他加禄语 | `tl` | 26 | [data/char/tl.json](data/char/tl.json) |
| 马耳他语 | `mt` | 25 | [data/char/mt.json](data/char/mt.json) |
| 挪威语 | `no` | 25 | [data/char/no.json](data/char/no.json) |
| 斐济语 | `fj` | 24 | [data/char/fj.json](data/char/fj.json) |
| 爱沙尼亚语 | `et` | 23 | [data/char/et.json](data/char/et.json) |
| 奥吉布瓦语 | `oj` | 23 | [data/char/oj.json](data/char/oj.json) |
| 斯洛文尼亚语 | `sl` | 22 | [data/char/sl.json](data/char/sl.json) |
| 夏威夷语 | `haw` | 19 | [data/char/haw.json](data/char/haw.json) |
| 因纽特语 | `iu` | 19 | [data/char/iu.json](data/char/iu.json) |
| 汤加语 | `to` | 18 | [data/char/to.json](data/char/to.json) |
| 萨摩亚语 | `sm` | 17 | [data/char/sm.json](data/char/sm.json) |
| 毛利语 | `mi` | 16 | [data/char/mi.json](data/char/mi.json) |
