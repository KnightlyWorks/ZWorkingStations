#!/usr/bin/env python3
"""Копирует ванильные рецепты с ручной дрелью на сверлильный станок.

    python3 tools/gen_drill_recipes.py --game "$DIR" [--dry-run]

Берёт рецепты, где дрель является инструментом (tags[...drill...] mode:keep),
убирает эту строку, переименовывает в BGC_<имя> и ставит Tags = StandingDrillPress.
Ваниль не меняется. После патча игры просто запустите заново.
"""
import argparse
import json
import re
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/BenchGrinderCraft/42/media"
TAG = "StandingDrillPress"
TIME_FACTOR = 1.0          # 1.0 = ванильное время
EXCLUDE = set()            # имена рецептов, которые копировать не нужно

DRILL_TOOL = re.compile(
    r"^[ \t]*item\s+\d+\s+tags\[[^\]]*base:drill[^\]]*\][^\n]*mode:keep[^\n]*\n",
    re.M | re.I)
HEADER = re.compile(r"^[ \t]*craftRecipe[ \t]+([A-Za-z0-9_]+)", re.M)


def blocks(text):
    """(имя, тело в фигурных скобках) для каждого craftRecipe."""
    text = re.sub(r"/\*.*?\*/", "", text.replace("\r", ""), flags=re.S)
    for m in HEADER.finditer(text):
        start = text.find("{", m.end())
        depth = 0
        for i in range(start, len(text)):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            if depth == 0:
                yield m.group(1), text[start:i + 1]
                break


def convert(name, body):
    body = DRILL_TOOL.sub("", body)

    tags = re.compile(r"^([ \t]*)tags[ \t]*=[^\n]*$", re.M | re.I)
    if tags.search(body):
        body = tags.sub(lambda m: f"{m[1]}Tags = {TAG},", body, count=1)
    else:
        body = body.replace("{", "{\n        Tags = %s," % TAG, 1)

    body = re.sub(r"^([ \t]*time[ \t]*=[ \t]*)(\d+)",
                  lambda m: f"{m[1]}{max(1, round(int(m[2]) * TIME_FACTOR))}",
                  body, count=1, flags=re.M | re.I)

    # кто знает оригинал, тот знает и копию
    learn = re.search(r"^[ \t]*NeedToBeLearn[ \t]*=[ \t]*true", body, re.M | re.I)
    if learn and not re.search(r"^[ \t]*MetaRecipe[ \t]*=", body, re.M | re.I):
        body = body.replace("{", "{\n        MetaRecipe = %s," % name, 1)

    return f"    craftRecipe BGC_{name}\n    {body}\n"


def read_json(path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(re.sub(r",(\s*})", r"\1", text), strict=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--game", type=Path, required=True, help="папка игры (где media/)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    scripts = a.game / "media/scripts"
    if not scripts.is_dir():
        raise SystemExit(f"нет {scripts}")

    found = {}
    for path in sorted(scripts.rglob("*.txt")):
        for name, body in blocks(path.read_text(encoding="utf-8", errors="replace")):
            if name not in EXCLUDE and DRILL_TOOL.search(body):
                found[name] = body
    if not found:
        raise SystemExit("рецептов с дрелью не найдено, файлы не тронуты")

    print(f"рецептов: {len(found)}")
    for name in sorted(found):
        print("  ", name)
    if a.dry_run:
        return

    out = MOD / "scripts/bgc_drill_recipes.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "/* Сгенерировано tools/gen_drill_recipes.py, руками не править */\n"
        "module Base\n{\n"
        + "\n".join(convert(n, found[n]) for n in sorted(found))
        + "}\n", encoding="utf-8")
    print("записано:", out)

    for lang in ("RU", "EN"):
        vanilla = a.game / f"media/lua/shared/Translate/{lang}/Recipes.json"
        if not vanilla.is_file():
            continue
        names = read_json(vanilla)
        ours = MOD / f"lua/shared/Translate/{lang}/Recipes.json"
        data = read_json(ours) if ours.is_file() else {}
        data.update({f"BGC_{n}": names[n] for n in found if n in names})
        ours.parent.mkdir(parents=True, exist_ok=True)
        ours.write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n",
                        encoding="utf-8")
        print("переводы:", ours)


if __name__ == "__main__":
    main()
