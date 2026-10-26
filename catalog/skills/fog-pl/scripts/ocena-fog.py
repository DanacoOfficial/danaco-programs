# skill: fog-pl
# danaco-id: danaco-id-0402
# program: fog-pl
# plik: scripts/ocena-fog.py
"""Ocena wyniku FOG-PL względem odbiorcy oraz ręczne przeliczenie wskaźnika.

Użycie:
  fog-pl tekst.txt --json | python3 ocena-fog.py ocena --odbiorca klient|b2b|regulamin
  python3 ocena-fog.py licz SLOWA ZDANIA TRUDNE
ocena czyta JSON z fog-pl na standardowym wejściu i porównuje wynik z progiem odbiorcy (klient i reklama do 9, oferta B2B do
12, regulamin do 14). Kod wyjścia 0 oznacza wynik w progu, 1 przekroczenie, 2 błąd. licz oblicza wskaźnik ze wzoru
0,4 * (słowa na zdanie + 100 * odsetek słów 4+ sylabowych) z liczb: słów, zdań i słów trudnych.
"""
import argparse
import json
import sys

PROGI_ODBIORCY = {"klient": 9.0, "b2b": 12.0, "regulamin": 14.0}
MIN_SLOW_DO_OCENY = 100


def poziom(wartosc):
    if wartosc < 10:
        return "prosty"
    if wartosc < 13:
        return "średni"
    if wartosc < 17:
        return "trudny"
    return "bardzo trudny"


def fog(slowa, zdania, trudne):
    if slowa <= 0 or zdania <= 0:
        raise ValueError("liczba słów i zdań musi być dodatnia")
    return 0.4 * (slowa / zdania + 100.0 * trudne / slowa)


def ocena(odbiorca):
    try:
        dane = json.load(sys.stdin)
        wartosc = float(dane["fog_pl"])
        slowa = int(dane.get("slowa", 0))
    except (ValueError, KeyError, json.JSONDecodeError) as blad:
        sys.exit(f"wejście nie jest wynikiem fog-pl --json: {blad}")
    prog = PROGI_ODBIORCY[odbiorca]
    wynik = "OK" if wartosc <= prog else "ZA-TRUDNY"
    print(f"fog={wartosc:.1f} poziom={poziom(wartosc)} prog={prog:.0f} wynik={wynik}")
    if 0 < slowa < MIN_SLOW_DO_OCENY:
        print(f"uwaga=probka-krotka slow={slowa} (oceniaj teksty od około {MIN_SLOW_DO_OCENY} słów)")
    return 0 if wynik == "OK" else 1


parser = argparse.ArgumentParser(description="Ocena FOG-PL")
podkomendy = parser.add_subparsers(dest="komenda", required=True)
parser_ocena = podkomendy.add_parser("ocena")
parser_ocena.add_argument("--odbiorca", choices=sorted(PROGI_ODBIORCY), required=True)
parser_licz = podkomendy.add_parser("licz")
for nazwa in ("slowa", "zdania", "trudne"):
    parser_licz.add_argument(nazwa, type=int)
opcje = parser.parse_args()

if opcje.komenda == "ocena":
    sys.exit(ocena(opcje.odbiorca))
try:
    wartosc_licz = fog(opcje.slowa, opcje.zdania, opcje.trudne)
except ValueError as blad:
    sys.exit(str(blad))
print(f"FOG-PL {wartosc_licz:.1f} ({poziom(wartosc_licz)})")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fog-pl` · danaco-id-0402 · plik `scripts/ocena-fog.py`
