#!/usr/bin/env python3
# skill: 0x
# danaco-id: danaco-id-0627
# program: 0x
# plik: scripts/top-0x.py
"""Tabela najgorętszych funkcji (czas własny SELF i łączny TOTAL) z pliku stacks.*.json 0x (--tree-debug).

Użycie: top-0x.py KATALOG_WYNIKU_0X [--ile 15] [--bez-node]
--bez-node pomija ramki wewnętrzne Node i V8 (node:internal, [CODE:…], [SHARED_LIB]).
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter


def wewnetrzna(nazwa: str) -> bool:
    return "node:internal" in nazwa or "[CODE:" in nazwa or "[SHARED_LIB]" in nazwa or nazwa.startswith("(")


def zbierz(wezel, sciezka, wlasny, laczny):
    nazwa = wezel.get("name", "?")
    wlasny[nazwa] += wezel.get("top", 0)
    if nazwa not in sciezka:
        laczny[nazwa] += wezel.get("value", 0)
    for dziecko in wezel.get("children", []):
        zbierz(dziecko, sciezka | {nazwa}, wlasny, laczny)


def main() -> int:
    parser = argparse.ArgumentParser(description="Najgorętsze funkcje z profilu 0x.")
    parser.add_argument("katalog")
    parser.add_argument("--ile", type=int, default=15)
    parser.add_argument("--bez-node", action="store_true")
    arg = parser.parse_args()

    pliki = sorted(glob.glob(os.path.join(arg.katalog, "stacks.*.json")))
    if not pliki:
        print(f"brak stacks.*.json w {arg.katalog} — uruchom 0x z --tree-debug", file=sys.stderr)
        return 2
    drzewo = json.load(open(pliki[-1], encoding="utf-8"))["merged"]
    wlasny, laczny = Counter(), Counter()
    for dziecko in drzewo.get("children", []):
        zbierz(dziecko, frozenset(), wlasny, laczny)
    razem = drzewo.get("value", 0) or 1
    print(f"próbek: {razem}")
    print(f"{'SELF%':>6} {'TOTAL%':>7}  funkcja")
    wiersze = [(n, s) for n, s in wlasny.most_common() if not (arg.bez_node and wewnetrzna(n))]
    for nazwa, s in wiersze[: arg.ile]:
        print(f"{100 * s / razem:6.1f} {100 * laczny[nazwa] / razem:7.1f}  {nazwa}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `0x` · danaco-id-0627 · plik `scripts/top-0x.py`
