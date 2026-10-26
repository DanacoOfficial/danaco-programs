# skill: graphhopper
# danaco-id: danaco-id-0138
# program: graphhopper
# plik: scripts/pary-punktow.py
"""Uporządkowane pary punktów do macierzy odległości z serii zapytań /route.

Użycie: python3 pary-punktow.py PUNKTY.csv > pary.csv
Wejście: id,lat,lon. Wyjście: id_a,id_b,lat_a,lon_a,lat_b,lon_b. Liczba par trafia na stderr jako pary=N.
"""
import csv
import sys

if len(sys.argv) != 2:
    sys.exit(__doc__)

with open(sys.argv[1], newline="", encoding="utf-8") as plik:
    punkty = [wiersz for wiersz in csv.reader(plik) if wiersz]
if len(punkty) < 2:
    sys.exit("potrzebne co najmniej dwa punkty")
if any(len(wiersz) != 3 for wiersz in punkty):
    sys.exit("każdy wiersz musi mieć postać id,lat,lon")
for wiersz in punkty:
    try:
        float(wiersz[1])
        float(wiersz[2])
    except ValueError:
        sys.exit("niepoprawne współrzędne w wierszu: " + ",".join(wiersz))

wyjscie = csv.writer(sys.stdout, lineterminator="\n")
liczba_par = 0
for a in punkty:
    for b in punkty:
        if a[0] == b[0]:
            continue
        wyjscie.writerow([a[0], b[0], a[1], a[2], b[1], b[2]])
        liczba_par += 1
print(f"pary={liczba_par}", file=sys.stderr)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `graphhopper` · danaco-id-0138 · plik `scripts/pary-punktow.py`
