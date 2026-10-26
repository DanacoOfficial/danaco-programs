#!/usr/bin/env python3
# skill: copy-konkurencja
# danaco-id: danaco-id-1068
# program: copy-konkurencja
# plik: scripts/tabela-konkurencji.py
"""Zamienia wynik `copy-konkurencja --json` na tabelę CSV do briefu: jeden wiersz na stronę."""
import csv
import json
import sys

KOLUMNY = ["url", "h1", "hero", "cta", "slow", "fog_pl", "ty_do_my", "claimy", "ceny", "dowody", "json_ld"]


def wiersz(strona):
    perspektywa = strona["perspektywa"]
    return [
        strona["url"],
        " | ".join(strona["h1"]),
        strona["hero_podtytul"],
        " | ".join(strona["cta"][:5]),
        strona["slow_tresci_glownej"],
        strona["fog_pl"],
        f'{perspektywa["ty"]}:{perspektywa["my"]}',
        ", ".join(strona["claimy"]),
        ", ".join(strona["ceny"]),
        " · ".join(strona["dowody_spoleczne"][:3]),
        ", ".join(strona["json_ld"]),
    ]


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: tabela-konkurencji.py wynik.json tabela.csv")
    with open(sys.argv[1], encoding="utf-8") as plik:
        dane = json.load(plik)
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as wyjscie:
        zapis = csv.writer(wyjscie)
        zapis.writerow(KOLUMNY)
        for strona in dane["strony"]:
            if "blad" in strona:
                zapis.writerow([strona["url"], f'BŁĄD: {strona["blad"]}'] + [""] * (len(KOLUMNY) - 2))
                continue
            zapis.writerow(wiersz(strona))
    wspolne = (dane.get("porownanie") or {}).get("wspolne_slownictwo", [])
    print(f"stron: {len(dane['strony'])}, wspólnych fraz: {len(wspolne)}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-konkurencja` · danaco-id-1068 · plik `scripts/tabela-konkurencji.py`
