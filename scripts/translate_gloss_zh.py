#!/usr/bin/env python3
"""翻译列简体中文化：英文 gloss -> 简体中文，英文原文存 gloss_en 可追溯。

定版（2026-12-29 用户）：国际语言（及所有语言）翻译列必须是简体中文，
不能显示英文释义。每日工作流在 backfill_gloss（self_upgrade 内）之后、
页面优化之前运行本脚本增量处理：
- 已有中文 gloss 不动；
- 非中文 gloss 先查缓存 data/meta/gloss-zh-cache.json（英文->简体中文），
  命中直接套用；未命中用 argostranslate 离线 en->zh 模型翻译（免费、
  无需付费 key），每轮限量 --limit 条防工作流超时，剩余下轮续翻；
- 翻译结果必须含汉字且经繁转简（zhconv，如可用）才写入 gloss，
  原英文存 gloss_en；翻不出中文的 gloss 清空（展示显示「—」，
  绝不拿英文或原文冒充翻译），英文仍存 gloss_en 待下轮重试。
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "meta" / "gloss-zh-cache.json"
CJK = re.compile(r"[\u4e00-\u9fff]")

try:
    import zhconv
    def t2s(s):
        return zhconv.convert(s, "zh-cn")
except Exception:
    def t2s(s):
        return s


def load(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def is_zh(s):
    return bool(CJK.search(str(s or "")))


def make_translator():
    """argostranslate en->zh 离线模型；装不上返回 None（只套缓存）。"""
    try:
        import argostranslate.package
        import argostranslate.translate
        langs = argostranslate.translate.get_installed_languages()
        en = next((l for l in langs if l.code == "en"), None)
        zh = next((l for l in langs if l.code == "zh"), None)
        if en is None or zh is None:
            argostranslate.package.update_package_index()
            pkgs = argostranslate.package.get_available_packages()
            pkg = next((p for p in pkgs if p.from_code == "en" and p.to_code == "zh"), None)
            if pkg is None:
                print("argostranslate 无 en->zh 包，只套缓存")
                return None
            argostranslate.package.install_from_path(pkg.download())
            langs = argostranslate.translate.get_installed_languages()
            en = next(l for l in langs if l.code == "en")
            zh = next(l for l in langs if l.code == "zh")
        return en.get_translation(zh)
    except Exception as e:
        print(f"argostranslate 不可用，只套缓存: {e}")
        return None


def collect():
    """返回 (文件列表, 待翻英文去重列表)。"""
    files = []
    todo = []
    seen = set()
    for p in sorted((ROOT / "data").glob("*.json")):
        if p.name == "index.json":
            continue
        d = load(p, {})
        files.append((p, d))
        for e in d.get("entries", []):
            g = str(e.get("gloss") or "").strip()
            if g and not is_zh(g) and g not in seen:
                seen.add(g)
                todo.append(g)
    return files, todo


def apply(files, cache):
    """把缓存里的中文套到条目：gloss=中文，gloss_en=原英文。返回改动条数。"""
    changed = 0
    for p, d in files:
        n = 0
        for e in d.get("entries", []):
            g = str(e.get("gloss") or "").strip()
            if not g or is_zh(g):
                continue
            zh = cache.get(g)
            if zh and is_zh(zh):
                e["gloss_en"] = g
                e["gloss"] = t2s(zh)
                n += 1
            elif zh == "":
                # 已确认翻不出：清空 gloss 展示「—」，英文留 gloss_en 待重试
                e["gloss_en"] = g
                e["gloss"] = ""
                n += 1
        if n:
            d["count"] = len(d.get("entries", []))
            save(p, d)
            changed += n
    # meta 展示条目同步中文 gloss
    lookup = {}
    for p, d in files:
        for e in d.get("entries", []):
            if is_zh(e.get("gloss")):
                lookup[(d.get("lang"), e.get("text"))] = e["gloss"]
    for name in ("recent.json", "changes.json"):
        p = ROOT / "data" / "meta" / name
        if not p.exists():
            continue
        d = load(p, {})
        n = 0
        for key in ("entries", "pruned", "resolved"):
            for e in d.get(key) or []:
                g = str(e.get("gloss") or "").strip()
                zh = lookup.get((e.get("lang"), e.get("text")))
                if zh and g != zh:
                    if g and not is_zh(g):
                        e["gloss_en"] = g
                    e["gloss"] = zh
                    n += 1
                elif g and not is_zh(g) and cache.get(g) and is_zh(cache[g]):
                    e["gloss_en"] = g
                    e["gloss"] = t2s(cache[g])
                    n += 1
        if n:
            save(p, d)
            changed += n
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=3000, help="每轮最多新翻条数")
    ap.add_argument("--cache-only", action="store_true", help="只套缓存不翻译")
    a = ap.parse_args()
    cache = load(CACHE, {})
    files, todo = collect()
    new = [g for g in todo if g not in cache]
    print(f"非中文 gloss 去重 {len(todo)}，缓存已有 {len(todo) - len(new)}，待新翻 {len(new)}")
    translated = 0
    if new and not a.cache_only:
        tr = make_translator()
        if tr is not None:
            for g in new[:a.limit]:
                try:
                    zh = t2s(str(tr.translate(g) or "").strip())
                except Exception:
                    zh = ""
                cache[g] = zh if is_zh(zh) else ""
                translated += 1
            save(CACHE, cache)
            print(f"本轮新翻 {translated}，缓存共 {len(cache)}")
    changed = apply(files, cache)
    files2, todo2 = collect()
    print(f"套用改动 {changed} 条；剩余非中文 gloss 去重 {len(todo2)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
