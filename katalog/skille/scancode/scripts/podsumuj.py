#!/usr/bin/env python3
# skill: scancode
# danaco-id: danaco-id-0867
# program: scancode
# plik: scripts/podsumuj.py
"""Zestawienie wyniku scancode (--json albo --json-pp) w postaci tabeli TSV.

Użycie: podsumuj.py wynik.json
Kolumny: ścieżka, licencja SPDX, prawa autorskie, etykiety polityki; na końcu liczba plików
według licencji i pakiety z deklarowaną licencją. Pliki bez żadnych ustaleń są pomijane.
"""
import collections
import json
import sys


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: podsumuj.py wynik.json")
    with open(sys.argv[1], encoding="utf-8") as plik:
        dane = json.load(plik)
    licznik = collections.Counter()
    for f in dane.get("files", []):
        if f.get("type") != "file":
            continue
        licencja = f.get("detected_license_expression_spdx") or ""
        prawa = "; ".join(c["copyright"] for c in f.get("copyrights", []))
        polityka = ",".join(p["label"] for p in f.get("license_policy", []))
        if licencja or prawa or polityka:
            print(f"{f['path']}\t{licencja}\t{prawa}\t{polityka}")
        licznik[licencja or "(brak)"] += 1
    print("\n# pliki według licencji")
    for licencja, liczba in licznik.most_common():
        print(f"{liczba}\t{licencja}")
    pakiety = dane.get("packages", [])
    if pakiety:
        print("\n# pakiety")
        for p in pakiety:
            print(f"{p.get('purl')}\t{p.get('declared_license_expression_spdx') or '(brak deklaracji)'}")
    bledy = dane.get("headers", [{}])[0].get("errors", [])
    if bledy:
        print(f"\n# błędy skanu: {len(bledy)}", file=sys.stderr)


main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scancode` · danaco-id-0867 · plik `scripts/podsumuj.py`
