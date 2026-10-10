#!/usr/bin/env python3
# skill: scalene
# danaco-id: danaco-id-0865
# program: scalene
# plik: scripts/scalene-wiersze.py
"""Tabela najcięższych wierszy z profilu JSON scalene (scalene run -o profil.json).

Użycie: scalene-wiersze.py profil.json [--n 10] [--funkcje]
Kolumny: Python% i natywny% (czas CPU w kodzie Pythona i w bibliotekach C), system% (czekanie
i wywołania systemowe), MB (pamięć przydzielona w wierszu), kopia MB/s (kopiowanie między Pythonem
a kodem natywnym). Wiersze sortowane po łącznym udziale czasu.
"""
import argparse
import json
import os


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--n", type=int, default=10, help="liczba wierszy tabeli")
    parser.add_argument("--funkcje", action="store_true", help="podsumowanie funkcji zamiast wierszy")
    args = parser.parse_args()

    with open(args.plik, encoding="utf-8") as f:
        profil = json.load(f)
    print(f"czas: {profil['elapsed_time_sec']:.2f} s; szczyt pamięci: {profil['max_footprint_mb']:.1f} MB")
    wiersze = []
    for plik, dane in profil["files"].items():
        for w in dane["functions" if args.funkcje else "lines"]:
            czas = w["n_cpu_percent_python"] + w["n_cpu_percent_c"] + w["n_sys_percent"]
            if czas == 0 and w["n_malloc_mb"] == 0:
                continue
            wiersze.append((czas, os.path.basename(plik), w))
    wiersze.sort(key=lambda x: (x[0], x[2]["n_malloc_mb"]), reverse=True)
    print(f"{'Python%':>7} {'natywny%':>8} {'system%':>7} {'MB':>7} {'kopia MB/s':>10}  miejsce")
    for _, plik, w in wiersze[: args.n]:
        opis = w["line"].strip()
        print(f"{w['n_cpu_percent_python']:7.1f} {w['n_cpu_percent_c']:8.1f} {w['n_sys_percent']:7.1f} "
              f"{w['n_malloc_mb']:7.1f} {w['n_copy_mb_s']:10.1f}  {plik}:{w['lineno']} {opis}")


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scalene` · danaco-id-0865 · plik `scripts/scalene-wiersze.py`
