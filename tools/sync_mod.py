#!/usr/bin/env python3
"""Раскладывает мод из репозитория по местам.

    python3 tools/sync_mod.py [--dry-run] [--release]

1. mods/BenchGrinderCraft -> ~/Zomboid/mods/BenchGrinderCraft
   (точная копия, комментарии и DEBUG как есть)
2. только с --release:
   mods/BenchGrinderCraft -> ~/Zomboid/Workshop/BenchGrinderCraft/Contents/mods/BenchGrinderCraft
   (.lua без комментариев и с DEBUG = false;
    workshop.txt и preview.png рядом не трогаются)

Зеркалятся только каталоги 42/ и common/ мода: лишнее в них УДАЛЯЕТСЯ.
Правки делайте в репозитории, а не в ~/Zomboid/mods.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from strip_lua import debug_off, strip  # noqa: E402

MOD = "BenchGrinderCraft"
ROOT = Path(__file__).resolve().parent.parent
MIRROR_DIRS = ("42", "common")


def files_under(base: Path):
    return {p.relative_to(base) for p in base.rglob("*")
            if p.is_file() and p.name != ".gitkeep"}


def write_if_changed(dst: Path, data: bytes, dry: bool, log: list):
    if dst.is_file() and dst.read_bytes() == data:
        return
    log.append(("write", dst))
    if not dry:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)


def mirror(src: Path, dst: Path, dry: bool, release: bool):
    """Зеркалит MIRROR_DIRS из src в dst. release: .lua стрипаются."""
    log = []
    for sub in MIRROR_DIRS:
        s, d = src / sub, dst / sub
        # common/ нужен игре, даже если он пустой
        if not dry:
            d.mkdir(parents=True, exist_ok=True)
        want = files_under(s) if s.is_dir() else set()
        for rel in sorted(want):
            data = (s / rel).read_bytes()
            if release and rel.suffix == ".lua":
                data = debug_off(strip(data.decode("utf-8"))).encode("utf-8")
            write_if_changed(d / rel, data, dry, log)
        if d.is_dir():
            for rel in sorted(files_under(d) - want):
                log.append(("delete", d / rel))
                if not dry:
                    (d / rel).unlink()
    return log


def main():
    home = Path.home() / "Zomboid"
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="только показать, что изменится")
    ap.add_argument("--release", action="store_true", help="собрать и копию для Workshop")
    ap.add_argument("--local", type=Path, default=home / "mods" / MOD)
    ap.add_argument("--workshop", type=Path,
                    default=home / "Workshop" / MOD / "Contents/mods" / MOD)
    a = ap.parse_args()

    repo = ROOT / "mods" / MOD
    # без этой проверки пустой репозиторий стёр бы мод в ~/Zomboid/mods
    if not (repo / "42" / "mod.info").is_file():
        raise SystemExit(f"нет {repo / '42' / 'mod.info'}: нечего раскладывать")

    steps = [(f"репозиторий -> {a.local}", mirror(repo, a.local, a.dry_run, False))]
    if a.release:
        steps.append((f"репозиторий -> {a.workshop} (стрип .lua)",
                      mirror(repo, a.workshop, a.dry_run, True)))
    for title, log in steps:
        print(f"== {title}: {len(log)} изм.")
        for act, p in log:
            print(f"   {act:6s} {p}")
    if a.dry_run:
        print("\n(--dry-run: ничего не записано)")


if __name__ == "__main__":
    main()
