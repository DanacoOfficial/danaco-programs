#!/usr/bin/env python3
# skill: copy-podpowiedzi
# danaco-id: danaco-id-1069
# program: copy-podpowiedzi
# plik: scripts/pytania-i-intencje.py
"""Porządkuje wynik `copy-podpowiedzi --json`: liczność intencji i lista pytań do sekcji FAQ."""
import argparse
import json
import sys
from collections import Counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wynik", help="plik JSON z copy-podpowiedzi --json")
    parser.add_argument("--min-zrodel", type=int, default=1, help="najmniejsza liczba źródeł, w których fraza wystąpiła")
    parser.add_argument("--limit", type=int, default=10, help="najwyżej tyle pytań na liście FAQ")
    argumenty = parser.parse_args()
    with open(argumenty.wynik, encoding="utf-8") as plik:
        dane = json.load(plik)
    frazy = [f for f in dane["frazy"] if f["ile_zrodel"] >= argumenty.min_zrodel]
    if not frazy:
        sys.exit("brak fraz: sprawdź połączenie z siecią i komunikaty błędów programu na stderr")
    intencje = Counter(i for f in frazy for i in f["intencje"])
    print(f'fraza: {dane["fraza"]}, fraz: {len(frazy)}')
    for nazwa, ile in intencje.most_common():
        print(f"intencja {nazwa}: {ile}")
    pytania = [f["fraza"] for f in frazy if f["pytanie"]]
    print(f"pytania do FAQ ({min(len(pytania), argumenty.limit)} z {len(pytania)}):")
    for pytanie in pytania[: argumenty.limit]:
        print(f"- {pytanie}?")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-podpowiedzi` · danaco-id-1069 · plik `scripts/pytania-i-intencje.py`
