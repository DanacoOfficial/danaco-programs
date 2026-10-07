# skill: evidence-nowy
# danaco-id: danaco-id-0131
# program: evidence-nowy
# plik: scripts/format-pl.py
"""Liczby po polsku: spacja jako separator tysięcy, przecinek dziesiętny, opcjonalna jednostka."""
import argparse
import sys


def format_pl(wartosc, miejsca):
    tekst = f"{wartosc:,.{miejsca}f}"
    return tekst.replace(",", " ").replace(".", ",")


def liczby_z_wejscia(argumenty):
    if argumenty:
        return argumenty
    return [wiersz.strip() for wiersz in sys.stdin if wiersz.strip()]


parser = argparse.ArgumentParser(description="Formatowanie liczb po polsku")
parser.add_argument("liczby", nargs="*", help="liczby do sformatowania; bez argumentów czytane ze standardowego wejścia")
parser.add_argument("--jednostka", default="", help="jednostka dopisywana po liczbie, na przykład zł")
parser.add_argument("--miejsca", type=int, default=2, help="liczba miejsc po przecinku")
opcje = parser.parse_args()

if opcje.miejsca < 0:
    parser.error("--miejsca nie może być ujemne")

kod_wyjscia = 0
for surowa in liczby_z_wejscia(opcje.liczby):
    try:
        wartosc = float(surowa)
    except ValueError:
        print(f"nie jest liczbą: {surowa}", file=sys.stderr)
        kod_wyjscia = 1
        continue
    print(f"{format_pl(wartosc, opcje.miejsca)} {opcje.jednostka}".strip())
sys.exit(kod_wyjscia)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `evidence-nowy` · danaco-id-0131 · plik `scripts/format-pl.py`
