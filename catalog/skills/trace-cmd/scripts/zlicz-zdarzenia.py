#!/usr/bin/env python3
# skill: trace-cmd
# danaco-id: danaco-id-1231
# program: trace-cmd
# plik: scripts/zlicz-zdarzenia.py
"""Zlicza zdarzenia z raportu 'trace-cmd report' na proces i rodzaj oraz wywłaszczenia (stan R) w sched_switch.

Użycie: zlicz-zdarzenia.py RAPORT.txt [--ile N]
"""
import argparse
import re
import sys

WIERSZ = re.compile(r"^\s*(.+?-\d+)\s+\[\d+\]\s+\S+\s+[\d.]+:\s+(\w+):\s*(.*)$")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("raport")
    parser.add_argument("--ile", type=int, default=20)
    args = parser.parse_args()
    liczniki = {}
    wywlaszczenia = 0
    with open(args.raport, encoding="utf-8", errors="replace") as plik:
        for linia in plik:
            dopasowanie = WIERSZ.match(linia)
            if not dopasowanie:
                continue
            proces, zdarzenie, pola = dopasowanie.groups()
            klucz = (proces.strip(), zdarzenie)
            liczniki[klucz] = liczniki.get(klucz, 0) + 1
            if zdarzenie == "sched_switch" and re.search(r"\]\s+R\+?\s+==>", pola):
                wywlaszczenia += 1
    if not liczniki:
        print("brak zdarzeń w raporcie", file=sys.stderr)
        sys.exit(1)
    for (proces, zdarzenie), liczba in sorted(liczniki.items(), key=lambda x: x[1], reverse=True)[: args.ile]:
        print(f"{proces}  {zdarzenie}  {liczba}")
    print(f"razem zdarzeń: {sum(liczniki.values())}")
    print(f"wywłaszczenia (R) w sched_switch: {wywlaszczenia}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `trace-cmd` · danaco-id-1231 · plik `scripts/zlicz-zdarzenia.py`
