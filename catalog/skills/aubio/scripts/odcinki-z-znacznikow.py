# skill: aubio
# danaco-id: danaco-id-0482
# program: aubio
# plik: scripts/odcinki-z-znacznikow.py
import argparse
import sys

parser = argparse.ArgumentParser(description="Odcinki między znacznikami czasu do cięć montażowych")
parser.add_argument("znaczniki", help="plik z czasem w sekundach w pierwszej kolumnie każdego wiersza (na przykład wynik aubio beat)")
parser.add_argument("--co", type=int, default=1, help="używaj co N-tego znacznika, domyślnie każdego")
parser.add_argument("--dlugosc", type=float, help="długość materiału w sekundach; dodaje ostatni odcinek do końca materiału")
opcje = parser.parse_args()

if opcje.co < 1:
    parser.error("--co musi być dodatnie")

with open(opcje.znaczniki, encoding="utf-8") as plik:
    czasy = [float(wiersz.split()[0]) for wiersz in plik if wiersz.strip()]

if any(nastepny <= poprzedni for poprzedni, nastepny in zip(czasy, czasy[1:])):
    sys.exit("znaczniki czasu muszą rosnąć")

wybrane = czasy[::opcje.co]
granice = list(wybrane)
if opcje.dlugosc is not None:
    if wybrane and opcje.dlugosc <= wybrane[-1]:
        sys.exit("długość materiału musi być większa od ostatniego wybranego znacznika")
    granice.append(opcje.dlugosc)

if len(granice) < 2:
    sys.exit("za mało znaczników, żeby wyznaczyć choć jeden odcinek")

for poczatek, koniec in zip(granice, granice[1:]):
    print(f"{poczatek:.3f} {koniec:.3f}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `aubio` · danaco-id-0482 · plik `scripts/odcinki-z-znacznikow.py`
