# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: assets/miasta.csv.py
"""Ładowarka danych Observable Framework: sumuje kwoty z zamowienia.csv według miast i wypisuje CSV na wyjście."""
import csv
import os
import sys
from collections import defaultdict

KOLUMNY_WYMAGANE = ("miasto", "kwota")


def wczytaj_sumy(sciezka):
    sumy = defaultdict(float)
    with open(sciezka, newline="", encoding="utf-8") as plik:
        czytnik = csv.DictReader(plik)
        brakujace = [nazwa for nazwa in KOLUMNY_WYMAGANE if nazwa not in (czytnik.fieldnames or [])]
        if brakujace:
            sys.exit("W pliku zamowienia.csv brakuje kolumn: " + ", ".join(brakujace))
        for numer, wiersz in enumerate(czytnik, start=2):
            try:
                sumy[wiersz["miasto"]] += float(wiersz["kwota"])
            except ValueError:
                sys.exit(f"Wiersz {numer}: kwota nie jest liczbą: {wiersz['kwota']}")
    if not sumy:
        sys.exit("Plik zamowienia.csv nie zawiera danych")
    return sumy


katalog = os.path.dirname(os.path.abspath(__file__))
sumy = wczytaj_sumy(os.path.join(katalog, "zamowienia.csv"))

sys.stdout.reconfigure(encoding="utf-8")
wyjscie = csv.writer(sys.stdout, lineterminator="\n")
wyjscie.writerow(["miasto", "przychod"])
for miasto, suma in sorted(sumy.items(), key=lambda para: (-para[1], para[0])):
    wyjscie.writerow([miasto, f"{suma:.2f}"])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `assets/miasta.csv.py`
