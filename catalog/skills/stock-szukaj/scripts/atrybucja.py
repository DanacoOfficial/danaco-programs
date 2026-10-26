#!/usr/bin/env python3
# skill: stock-szukaj
# danaco-id: danaco-id-0609
# program: stock-szukaj
# plik: scripts/atrybucja.py
# Podpis TASL (tytuł, autor, źródło, licencja) i ostrzeżenia licencyjne dla wyniku stock-szukaj.
# Użycie: stock-szukaj ... | atrybucja.py [--uzycie bez-zmian|modyfikacja]   albo   atrybucja.py wynik.json
import argparse
import json
import re
import sys

CC = "https://creativecommons.org"


def adres_licencji(skrot):
    if skrot.startswith("cc0"):
        return f"{CC}/publicdomain/zero/1.0/"
    if skrot.startswith("pdm"):
        return f"{CC}/publicdomain/mark/1.0/"
    if skrot.startswith("http"):
        return skrot
    dopasowanie = re.match(r"(by(?:-nc)?(?:-sa|-nd)?)\s+([0-9.]+)", skrot)
    if dopasowanie:
        return f"{CC}/licenses/{dopasowanie.group(1)}/{dopasowanie.group(2)}/"
    return ""


def ostrzezenia(skrot, uzycie):
    wynik = []
    if not skrot:
        return ["brak licencji w wyniku: sprawdź stronę źródła przed użyciem"]
    if re.search(r"(^|[-/])by-nc|(^|[-/])nc([-/ ]|$)", skrot):
        wynik.append("NC: zakaz użycia komercyjnego")
    if "-nd" in skrot:
        wynik.append("ND: zakaz zmian (napis, kolaż, filtr)" + (": ODRZUĆ" if uzycie == "modyfikacja" else ""))
    if "-sa" in skrot:
        wynik.append("SA: przeróbka musi mieć tę samą licencję")
    if skrot.startswith(("cc0", "pdm")):
        wynik.append("bez obowiązku podpisu (podpis zalecany)")
    if skrot.startswith("nasa"):
        wynik.append("NASA: zwykle domena publiczna; bez logo NASA i wizerunków osób w reklamie")
    return wynik


def main():
    parser = argparse.ArgumentParser(description="Podpis TASL i ocena licencji wyniku stock-szukaj")
    parser.add_argument("plik", nargs="?", help="plik JSON z wynikiem (domyślnie standardowe wejście)")
    parser.add_argument("--uzycie", choices=["bez-zmian", "modyfikacja"], default="bez-zmian")
    args = parser.parse_args()
    if args.plik:
        with open(args.plik, encoding="utf-8") as plik:
            pozycje = json.load(plik)
    else:
        pozycje = json.load(sys.stdin)
    for pozycja in pozycje:
        licencja = (pozycja.get("licencja") or "").strip()
        skrot = licencja.lower()
        adres = adres_licencji(skrot)
        podpis = (f"„{pozycja.get('tytul') or 'bez tytułu'}”, aut. {pozycja.get('autor') or 'nieznany'}, "
                  f"{pozycja.get('strona') or ''}, licencja {licencja.upper() or '?'}")
        print(podpis + (f" ({adres})" if adres and adres != skrot else ""))
        for uwaga in ostrzezenia(skrot, args.uzycie):
            print("   !", uwaga)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stock-szukaj` · danaco-id-0609 · plik `scripts/atrybucja.py`
