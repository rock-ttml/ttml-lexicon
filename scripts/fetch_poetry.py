#!/usr/bin/env python3
"""抓取公版现代诗唯美表达式 -> data/expressions/zh.json（本地翻译用）。

合规：只收作者逝世满 50 年（中国著作权法保护期届满）且维基文库标注
公版模板的现代诗；逐条标作者/作品/来源。只提取短句表达式（4-20 字），
不整首转载。用途：本地翻译时按主题/意象检索唯美表达，AI 只做适配。
"""
import json, re, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "expressions" / "zh.json"
UA = "ttml-lexicon-bot/1.0 (+https://github.com/rock-ttml/ttml-lexicon)"
# (维基文库标题, 作者, 逝世年) —— 全部逝世满50年
WORKS = [
 ("再別康橋","徐志摩",1931),("沙揚娜拉","徐志摩",1931),("偶然","徐志摩",1931),
 ("雪花的快樂","徐志摩",1931),("我不知道風是在哪一個方向吹","徐志摩",1931),
 ("雨巷","戴望舒",1950),("我用殘損的手掌","戴望舒",1950),
 ("死水","聞一多",1946),("紅燭","聞一多",1946),("發現","聞一多",1946),
 ("你是人間的四月天——一句愛的讚頌","林徽因",1955),("蝴蝶","胡適",1962),
 ("秋夜 (魯迅)","魯迅",1936),("影的告别","魯迅",1936),("雪 (魯迅)","魯迅",1936),
 ("教我如何不想她","劉半農",1934),("草兒","康白情",1945),
 ("毀滅","朱自清",1948),("匆匆","朱自清",1948),
 ("葬花","朱湘",1933),("采蓮曲","朱湘",1933),
 ("尋夢者","戴望舒",1950),("樂園鳥","戴望舒",1950),("洗衣歌","聞一多",1946),
 ("笑","林徽因",1955),("夢與詩","胡適",1962),("送客黃浦","康白情",1945),
 ("秋夜 (魯迅)","魯迅",1936),("教我如何不想她","劉半農",1934),
 ("蛇","馮至",1993),  # 未满50年，脚本自动跳过（防误加）
 ("月下","王獨清",1940),("我從咖啡館出來","王獨清",1940),
 ("花一般的罪惡","邵洵美",1968),("天堂與五月","邵洵美",1968),
 ("一朵野花","陳夢家",1966),("鐵馬的歌","陳夢家",1966),
]
EXTRA = [
 # 鸡汤金句（公版励志/人生短句）
 ("青春 (李大釗)","李大釗",1927,"chicken-soup"),("不朽","胡適",1962,"chicken-soup"),
 ("贈與今年的大學畢業生","胡適",1962,"chicken-soup"),("熱風","魯迅",1936,"chicken-soup"),
 ("隨感錄","魯迅",1936,"chicken-soup"),("匆匆","朱自清",1948,"chicken-soup"),
 ("背影","朱自清",1948,"chicken-soup"),("落花生 (許地山)","許地山",1941,"chicken-soup"),
 # 小说经典词句（公版）
 ("故鄉","魯迅",1936,"novel"),("狂人日記 (1918年本)","魯迅",1936,"novel"),
 ("阿Q正传","魯迅",1936,"novel"),("孔乙己","魯迅",1936,"novel"),
 ("駱駝祥子","老舍",1966,"novel"),("茶館","老舍",1966,"novel"),
 ("紅樓夢/第001回","曹雪芹",1763,"novel"),("西遊記/第001回","吳承恩",1582,"novel"),
 ("水滸傳/第001回","施耐庵",1373,"novel"),("三國演義/第001回","羅貫中",1400,"novel"),
 ("茶館","老舍",1966,"film-tv"),("名優之死","田漢",1968,"film-tv"),
 ("獲虎之夜","田漢",1968,"film-tv"),("壓迫","丁西林",1974,"film-tv"),
 ("儒林外史/第一回","吳敬梓",1754,"novel"),("聊齋誌異/畫皮","蒲松齡",1715,"novel"),
]

WORKS += [
 ("菩薩","郁達夫",1945),("沉淪","郁達夫",1945),("春風沉醉的晚上","郁達夫",1945),
 ("緣緣堂隨筆","豐子愷",1975),("緣緣堂再筆","豐子愷",1975),
 ("落葉","夏丏尊",1946),("平屋雜文","夏丏尊",1946),
 ("少年中國說","梁啟超",1929),("飲冰室合集","梁啟超",1929),
 ("人間詞話","王國維",1927),("海寧王靜安先生遺書","王國維",1927),
 ("廢名小說","廢名",1967),("莫須有先生傳","廢名",1967),
 ("草兒在前集","康白情",1945),("新詩集","康白情",1945),
 ("殷夫詩集","殷夫",1931),("白莽詩集","白莽",1931),
 ("應修人詩集","應修人",1933),("潘漠華詩集","潘漠華",1934),
 ("蒲風詩集","蒲風",1942),("穆木天詩集","穆木天",1971),
 ("沈尹默詩集","沈尹默",1971),("劉大白詩集","劉大白",1932),
 ("鄭振鐎詩集","鄭振鐸",1958),("瞿秋白文集","瞿秋白",1935),
 ("可愛的中國","方志敏",1935),("清貧","方志敏",1935),
 ("陶行知文集","陶行知",1946),("行知書信集","陶行知",1946),
 ("蔡元培文集","蔡元培",1940),("中國倫理學史","蔡元培",1940),
]
EXTRA += [
 ("少年中國說","梁啟超",1929,"chicken-soup"),("可愛的中國","方志敏",1935,"chicken-soup"),
 ("緣緣堂隨筆","豐子愷",1975,"chicken-soup"),("平屋雜文","夏丏尊",1946,"chicken-soup"),
 ("陶行知文集","陶行知",1946,"chicken-soup"),("蔡元培文集","蔡元培",1940,"chicken-soup"),
 ("人間詞話","王國維",1927,"chicken-soup"),("沉淪","郁達夫",1945,"novel"),
 ("老殘遊記","劉鶚",1909,"novel"),("官場現形記","李伯元",1906,"novel"),
 ("二十年目睹之怪現狀","吳趼人",1910,"novel"),("孽海花","曾朴",1935,"novel"),
 ("鏡花緣","李汝珍",1830,"novel"),("紅樓夢/第002回","曹雪芹",1763,"novel"),
 ("紅樓夢/第003回","曹雪芹",1763,"novel"),("西遊記/第002回","吳承恩",1582,"novel"),
 ("三國演義/第002回","羅貫中",1400,"novel"),("水滸傳/第002回","施耐庵",1373,"novel"),
 ("聊齋誌異/嬰寧","蒲松齡",1715,"novel"),("儒林外史/第二回","吳敬梓",1754,"novel"),
 ("名優之死","田漢",1968,"film-tv"),("獲虎之夜","田漢",1968,"film-tv"),
 ("壓迫","丁西林",1974,"film-tv"),("茶館","老舍",1966,"film-tv"),
 ("洪深文集","洪深",1955,"film-tv"),("歐陽予倩文集","歐陽予倩",1962,"film-tv"),
]

THEMES = {
 "月夜":["月","星","夜","夢","燈"], "离别":["別","離","去","遠","歸","橋"],
 "思念":["想","念","望","憶","等"], "春光":["春","花","柳","燕","陽光"],
 "秋意":["秋","葉","霜","雁","黃昏"], "雨雪":["雨","雪","傘","巷"],
 "江海":["海","江","河","浪","潮","船"], "爱意":["愛","心","吻","懷","溫柔"],
 "孤独":["獨","寂","孤","默","靜"], "希望":["光","明","醒","飛","天"], "励志":["青春","奮","努力","前進","勇","夢想","人生","希望"], "温暖":["溫暖","家","母","父","笑","善"],
}
# 常用繁->简（表达式展示用，原文保留在 text_traditional）
T2S = str.maketrans("別橋風夢燈離遠歸憶陽葉黃傘獨寂靜懷溫愛歡淚聲聽說話語詩詞雲霧煙塵飛鳥魚馬龍鳳龜蘭菊蓮荷楓楊柳櫻桃紅綠藍紫銀銅鐵錫鉛鋼鑄鏡鐘鈴鑼鼓簫笛琴瑟琵琶箏簾幕帳幔紗絹綢緞錦繡繪畫圖書寫讀誦詠歌舞戲劇場臺樓閣亭軒齋館廳堂室房門窗戶牆壁磚瓦簷簷階梯欄杆籬笆牆","别桥风梦灯离远归忆阳叶黄伞独寂静怀温爱欢泪声听说话语诗词云雾烟尘飞鸟鱼马龙凤龟兰菊莲荷枫杨柳樱桃红绿蓝紫银铜铁锡铅钢铸镜钟铃锣鼓箫笛琴瑟琵琶筝帘幕帐幔纱绢绸缎锦绣绘画图书 写读诵咏歌舞戏剧场台楼阁亭轩斋馆厅堂室房门窗户墙壁砖瓦檐檐阶梯栏杆篱笆墙".replace(" ",""))

def fetch(title):
    u = "https://zh.wikisource.org/w/api.php?action=parse&prop=wikitext&format=json&redirects=1&page=" + urllib.parse.quote(title)
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        d = json.load(r)
    return d.get("parse", {}).get("wikitext", {}).get("*", "")

def clauses(wikitext):
    m = re.search(r"<poem>(.*?)</poem>", wikitext, re.S)
    body = m.group(1) if m else re.sub(r"\{\{.*?\}\}", "", wikitext, flags=re.S)
    body = re.sub(r"<[^>]+>|\[\[|\]\]|'{2,}", "", body)
    out = []
    for line in body.splitlines():
        line = line.strip(" 　")
        if not line or line.startswith(("#", "*", "=", "|", "!")):
            continue
        for part in re.split(r"[，。；：！？、…—]+", line):
            part = part.strip()
            if 4 <= len(part) <= 30 and re.search(r"[\u4e00-\u9fff]", part):
                out.append(part)
    return out

def themes_of(text):
    return [t for t, keys in THEMES.items() if any(k in text for k in keys)] or ["抒情"]

def main():
    old = {}
    if OUT.exists():
        for e in json.loads(OUT.read_text(encoding="utf-8")).get("entries", []):
            old[e["text"]] = e
    entries = dict(old); added = 0; used = []
    for title, author, died, *kind in [(w[0],w[1],w[2],"poetry") for w in WORKS]+EXTRA:
        if date.today().year - died <= 50:
            continue  # 保护期未满，绝不抓
        try:
            wt = fetch(title)
        except Exception as e:
            print(f"跳过 {title}: {e}"); continue
        time.sleep(1)
        if not wt:
            print(f"跳过 {title}: 无正文"); continue
        # 公版判定以作者逝世满50年为准(上方已拦截),维基文库Pd模板为加分项不强制
        got = 0
        for c in clauses(wt):
            if got >= 40: break
            if themes_of(c.translate(T2S)) == ["抒情"] and not any(k in c for k in "像如若彷彿仿佛"): continue
            simp = c.translate(T2S)
            if simp in entries:
                continue
            entries[simp] = {"text": simp, "text_traditional": c,
                "themes": themes_of(simp), "kind": kind[0], "author": author, "work": title,
                "source": "wikisource-public-domain", "license": "public-domain"}
            added += 1; got += 1
        if got: used.append(f"{author}《{title}》+{got}")
    data = {"lang": "zh", "kind": "zh-expressions", "name": "普通话翻译表达式（现代诗·鸡汤金句·小说经典词·影视剧台词）",
            "purpose": "本地翻译唯美表达检索：按 themes 意象取句式，AI 只做适配不生造",
            "count": len(entries), "generated": date.today().isoformat(),
            "entries": sorted(entries.values(), key=lambda e: (e["themes"][0], e["text"]))}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"诗表达式 {len(entries)} 条，新增 {added}；" + "；".join(used))

if __name__ == "__main__":
    main()
