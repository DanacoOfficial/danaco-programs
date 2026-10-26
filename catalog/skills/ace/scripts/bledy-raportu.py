#!/usr/bin/env python3
# skill: ace
# danaco-id: danaco-id-0372
# program: ace
# plik: scripts/bledy-raportu.py
"""Streszcza report.json z Ace: wynik, naruszenia według wagi, brakujące metadane i teksty alternatywne.

Użycie: bledy-raportu.py KATALOG_RAPORTU/report.json
Kod wyjścia: 0 przy wyniku pass, 2 przy fail (do kontroli w skrypcie).
"""
import json
import sys

WAGI = {"critical": 0, "serious": 1, "moderate": 2, "minor": 3}


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: bledy-raportu.py report.json")
    with open(sys.argv[1], encoding="utf-8") as plik:
        raport = json.load(plik)
    wynik = raport["earl:result"]["earl:outcome"]
    print(f"wynik: {wynik}")
    naruszenia = []
    for dokument in raport.get("assertions", []):
        adres = dokument["earl:testSubject"]["url"]
        for test in dokument.get("assertions", []):
            if test["earl:result"]["earl:outcome"] != "fail":
                continue
            opis = test["earl:test"]
            waga = opis.get("earl:impact", "minor")
            naruszenia.append((WAGI.get(waga, 9), waga, opis["dct:title"], adres))
    for _, waga, regula, adres in sorted(naruszenia):
        print(f"naruszenie: {regula} | {waga} | {adres}")
    brak = raport.get("a11y-metadata", {}).get("missing", [])
    print("brak metadanych: " + (", ".join(brak) if brak else "-"))
    for obraz in raport.get("data", {}).get("images", []):
        print(f"obraz: {obraz.get('src')} | alt={obraz.get('alt')!r}")
    sys.exit(0 if wynik == "pass" else 2)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ace` · danaco-id-0372 · plik `scripts/bledy-raportu.py`
