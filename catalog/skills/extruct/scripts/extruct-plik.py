#!/danaco-nexus/danaco-programs/web/python-web/srodowisko/bin/python
# skill: extruct · danaco-id: danaco-id-1078 · program: extruct · plik: scripts/extruct-plik.py
# CLI extruct przyjmuje tylko adres URL.
import argparse
import json
import sys

import extruct

SKLADNIE = ["json-ld", "microdata", "opengraph", "microformat", "rdfa", "dublincore"]

parser = argparse.ArgumentParser(description="Dane strukturalne z pliku HTML (biblioteka extruct).")
parser.add_argument("plik", help="plik HTML albo - dla standardowego wejścia")
parser.add_argument("--adres", default="https://example.com/", help="adres bazowy strony (dla względnych @id i RDFa)")
parser.add_argument("--skladnie", nargs="+", choices=SKLADNIE, default=SKLADNIE)
parser.add_argument("--jednolity", action="store_true", help="każda składnia jako lista słowników z @type")
parser.add_argument("--scisle", action="store_true", help="błąd składni danych kończy program kodem 1")
args = parser.parse_args()

html = sys.stdin.read() if args.plik == "-" else open(args.plik, encoding="utf-8").read()
try:
    dane = extruct.extract(html, base_url=args.adres, syntaxes=args.skladnie, uniform=args.jednolity,
                           errors="strict" if args.scisle else "ignore")
except ValueError as blad:
    sys.exit(f"błąd danych strukturalnych: {blad}")
print(json.dumps(dane, ensure_ascii=False, indent=2, sort_keys=True))
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
