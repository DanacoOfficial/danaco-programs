#!/usr/bin/env python3
# skill: python-jakosc
# danaco-id: danaco-id-0838
# program: python-jakosc
# plik: scripts/raport-jakosci.py
"""Wspólny raport JSON złożoności (lizard) i martwego kodu (vulture) dla katalogu albo plików Pythona.

Użycie: python-jakosc raport-jakosci.py [--ccn PRÓG] [--pewnosc PRÓG] ŚCIEŻKA [ŚCIEŻKA ...]
Kod wyjścia 1, gdy jest funkcja powyżej progu CCN albo martwy kod o pewności co najmniej progu.
"""
import argparse
import json
import os
import pathlib
import sys

import lizard
import vulture


def pliki_py(sciezki):
    for s in sciezki:
        p = pathlib.Path(s)
        if p.is_dir():
            yield from sorted(str(x) for x in p.rglob("*.py"))
        else:
            yield str(p)


def main() -> int:
    parser = argparse.ArgumentParser(description="Raport złożoności i martwego kodu.")
    parser.add_argument("--ccn", type=int, default=15, help="próg złożoności cyklomatycznej")
    parser.add_argument("--pewnosc", type=int, default=80, help="minimalna pewność martwego kodu")
    parser.add_argument("sciezki", nargs="+")
    arg = parser.parse_args()

    pliki = list(pliki_py(arg.sciezki))
    zlozone = []
    for plik in pliki:
        for f in lizard.analyze_file(plik).function_list:
            if f.cyclomatic_complexity > arg.ccn:
                zlozone.append({"plik": plik, "funkcja": f.name, "ccn": f.cyclomatic_complexity,
                                "nloc": f.nloc, "wiersz": f.start_line})

    v = vulture.Vulture()
    v.scavenge(pliki)
    martwe = [{"plik": os.path.relpath(i.filename),"nazwa": i.name, "rodzaj": i.typ, "pewnosc": i.confidence,
               "wiersz": i.first_lineno}
              for i in v.get_unused_code(min_confidence=arg.pewnosc)]

    raport = {"pliki": len(pliki), "zlozone": zlozone, "martwy_kod": martwe}
    json.dump(raport, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 1 if zlozone or martwe else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-jakosc` · danaco-id-0838 · plik `scripts/raport-jakosci.py`
