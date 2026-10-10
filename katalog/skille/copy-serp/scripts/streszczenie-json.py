#!/usr/bin/env python3
# skill: copy-serp
# danaco-id: danaco-id-1070
# program: copy-serp
# plik: scripts/streszczenie-json.py
"""Skraca wynik `copy-serp --json` do tabeli: adres, szerokość w pikselach, obcięcia i liczba uwag."""
import json
import sys


def wiersz(pozycja):
    analiza = pozycja["analiza"]
    kolumny = [pozycja.get("url") or "-"]
    for pole in ("title", "meta"):
        czesc = analiza.get(pole)
        if czesc is None:
            kolumny += ["-", "-", "-"]
            continue
        ucieta = [u for u in ("komputer", "telefon") if czesc[u]["uciety"]]
        kolumny += [str(czesc["px"]), "+".join(ucieta) or "ok", str(len(czesc["uwagi"]))]
    return kolumny


def main():
    if len(sys.argv) != 2:
        sys.exit("Użycie: streszczenie-json.py plik.json")
    with open(sys.argv[1], encoding="utf-8") as plik:
        dane = json.load(plik)
    print("\t".join(["url", "title_px", "title_obciecie", "title_uwagi", "meta_px", "meta_obciecie", "meta_uwagi"]))
    for pozycja in dane:
        print("\t".join(wiersz(pozycja)))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-serp` · danaco-id-1070 · plik `scripts/streszczenie-json.py`
