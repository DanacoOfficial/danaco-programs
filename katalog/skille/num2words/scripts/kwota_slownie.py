#!/usr/bin/env python3
# skill: num2words
# danaco-id: danaco-id-0421
# program: num2words
# plik: scripts/kwota_slownie.py
"""Kwota słownie w złotych (albo EUR, USD) przez API num2words, bo wiersz poleceń zna tylko euro.

Użycie (interpreter środowiska głosu, w którym jest num2words):
  /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python kwota_slownie.py 1234,56 [--faktura] [--waluta PLN]
Bez opcji: „tysiąc dwieście trzydzieści cztery złote, pięćdziesiąt sześć groszy”.
--faktura: „tysiąc dwieście trzydzieści cztery złote 56/100” (zapis spotykany na fakturach).
Kwota zawsze przechodzi przez Decimal z dwoma miejscami: liczba całkowita podana wprost do num2words
z to='currency' byłaby liczona w groszach, a float zaokrągla 1,005 do 1,00.
"""
import argparse
from decimal import ROUND_HALF_UP, Decimal

from num2words import num2words


def slownie(kwota, waluta, faktura):
    znak = "minus " if kwota < 0 else ""
    kwota = abs(kwota)
    if faktura:
        calosc = int(kwota)
        grosze = int((kwota - calosc) * 100)
        slowa = num2words(Decimal(calosc), lang="pl", to="currency", currency=waluta).split(",")[0]
        return f"{znak}{slowa} {grosze:02d}/100"
    return znak + num2words(kwota, lang="pl", to="currency", currency=waluta)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kwota", help="kwota z przecinkiem albo kropką, spacje dozwolone, np. '1 234,56'")
    parser.add_argument("--faktura", action="store_true", help="grosze jako ułamek NN/100")
    parser.add_argument("--waluta", default="PLN", choices=["PLN", "EUR", "USD"], help="waluta (domyślnie PLN)")
    opcje = parser.parse_args()
    tekst = "".join(z for z in opcje.kwota if z not in " \u00a0\u202f").replace(",", ".")
    kwota = Decimal(tekst).quantize(Decimal("0.01"), ROUND_HALF_UP)
    print(slownie(kwota, opcje.waluta, opcje.faktura))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `num2words` · danaco-id-0421 · plik `scripts/kwota_slownie.py`
