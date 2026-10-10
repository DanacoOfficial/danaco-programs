# skill: python-tlumacz
# danaco-id: danaco-id-0443
# program: python-tlumacz
# plik: scripts/tlumacz-wsadowo.py
import argparse
import sys
import time

import argostranslate.translate as translate

parser = argparse.ArgumentParser(description="Tłumaczenie pliku wiersz po wierszu w jednym procesie, model ładowany raz")
parser.add_argument("wejscie", help="plik UTF-8 z jednym zdaniem lub akapitem w wierszu albo - dla standardowego wejścia")
parser.add_argument("--od", required=True, help="kod języka źródłowego, na przykład pl")
parser.add_argument("--do", required=True, dest="docelowy", help="kod języka docelowego, na przykład en")
parser.add_argument("-o", "--wyjscie", help="plik wynikowy; bez tej opcji wynik trafia na standardowe wyjście")
opcje = parser.parse_args()

jezyk_zrodlowy = translate.get_language_from_code(opcje.od)
jezyk_docelowy = translate.get_language_from_code(opcje.docelowy)
for kod, jezyk in ((opcje.od, jezyk_zrodlowy), (opcje.docelowy, jezyk_docelowy)):
    if jezyk is None:
        sys.exit(f"język '{kod}' nie jest zainstalowany")

tlumaczenie = jezyk_zrodlowy.get_translation(jezyk_docelowy)
if tlumaczenie is None:
    sys.exit(f"brak tłumaczenia z '{opcje.od}' na '{opcje.docelowy}'")

if opcje.wejscie == "-":
    tekst = sys.stdin.read()
else:
    with open(opcje.wejscie, encoding="utf-8") as plik:
        tekst = plik.read()

wiersze = tekst.splitlines()
przetlumaczone = {}
wyniki = []
start = time.perf_counter()
for wiersz in wiersze:
    if not wiersz.strip():
        wyniki.append("")
        continue
    if wiersz not in przetlumaczone:
        przetlumaczone[wiersz] = tlumaczenie.translate(wiersz)
    wyniki.append(przetlumaczone[wiersz])
czas = time.perf_counter() - start

wynik = "\n".join(wyniki) + "\n"
if opcje.wyjscie:
    with open(opcje.wyjscie, "w", encoding="utf-8") as plik:
        plik.write(wynik)
else:
    sys.stdout.write(wynik)

print(f"wiersze: {len(wiersze)}, unikalne: {len(przetlumaczone)}, czas: {czas:.1f} s", file=sys.stderr)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-tlumacz` · danaco-id-0443 · plik `scripts/tlumacz-wsadowo.py`
