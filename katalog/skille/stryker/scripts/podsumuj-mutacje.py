#!/usr/bin/env python3
# skill: stryker
# danaco-id: danaco-id-1055
# program: stryker
# plik: scripts/podsumuj-mutacje.py
"""Podsumowuje raport reports/mutation/mutation.json StrykerJS: liczby według statusu,
wynik mutacyjny i lista mutantów, które nie zostały zabite (plik:wiersz, operator, zamiana).

Użycie: podsumuj-mutacje.py [ŚCIEŻKA_DO_mutation.json]
"""
import collections
import json
import sys


def main():
    sciezka = sys.argv[1] if len(sys.argv) > 1 else "reports/mutation/mutation.json"
    with open(sciezka, encoding="utf-8") as plik:
        raport = json.load(plik)
    statusy = collections.Counter()
    niezabite = []
    for nazwa, dane in raport["files"].items():
        for mutant in dane["mutants"]:
            statusy[mutant["status"]] += 1
            if mutant["status"] in ("Survived", "NoCoverage"):
                wiersz = mutant["location"]["start"]["line"]
                niezabite.append(f"{nazwa}:{wiersz} {mutant['mutatorName']} {mutant['status']} -> {mutant.get('replacement', '')}")
    wykryte = statusy["Killed"] + statusy["Timeout"]
    wszystkie = wykryte + statusy["Survived"] + statusy["NoCoverage"]
    wynik = 100.0 * wykryte / wszystkie if wszystkie else 0.0
    print("statusy:", ", ".join(f"{k}={v}" for k, v in sorted(statusy.items())))
    print(f"wynik mutacyjny: {wynik:.2f}%")
    for wpis in niezabite:
        print("  " + wpis)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stryker` · danaco-id-1055 · plik `scripts/podsumuj-mutacje.py`
