#!/usr/bin/env python3
"""Вырезает комментарии и пустые строки из Lua для релиза.

    python3 tools/strip_lua.py ВХОД.lua ВЫХОД.lua [--debug-off]

Не трогает `--` внутри строк ('...', "...", [[...]], [=[...]=]).
--debug-off меняет `<ИМЯ>.DEBUG = true` на false (например BGC.DEBUG).
Исходники с комментариями остаются как есть, стрипается только копия для публикации.
"""
import argparse
import re
from pathlib import Path


def strip(src: str) -> str:
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c in "\"'":                       # обычная строка
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1]); i = j + 1
        elif c == "[" and (m := re.match(r"\[(=*)\[", src[i:])):   # длинная строка
            close = "]" + m.group(1) + "]"
            j = src.find(close, i + len(m.group(0)))
            j = n if j < 0 else j + len(close)
            out.append(src[i:j]); i = j
        elif src.startswith("--", i):         # комментарий
            m = re.match(r"--\[(=*)\[", src[i:])
            if m:
                close = "]" + m.group(1) + "]"
                j = src.find(close, i)
                i = n if j < 0 else j + len(close)
            else:
                j = src.find("\n", i)
                i = n if j < 0 else j       # перевод строки оставляем
        else:
            out.append(c); i += 1
    lines = [l.rstrip() for l in "".join(out).split("\n")]
    return "\n".join(l for l in lines if l.strip()) + "\n"


def debug_off(text: str) -> str:
    return re.sub(r"\b(\w+\.DEBUG)\s*=\s*true\b", r"\1 = false", text)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--debug-off", action="store_true")
    a = ap.parse_args()
    text = strip(a.src.read_text(encoding="utf-8"))
    if a.debug_off:
        text = debug_off(text)
    a.dst.write_text(text, encoding="utf-8")
    print(f"{a.src.name}: {a.src.stat().st_size} -> {a.dst.stat().st_size} байт")


if __name__ == "__main__":
    main()
