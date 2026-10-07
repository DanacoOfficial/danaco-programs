# skill: argos-translate
# danaco-id: danaco-id-0374
# program: argos-translate
# plik: scripts/kontrola-liczb.py
import re
import sys

WZORZEC_LICZBY = re.compile(r"\d[\d\s.,/]*\d|\d")
SEPARATORY = re.compile(r"[\s,.]")


def liczby_w_wierszu(wiersz):
    return sorted(SEPARATORY.sub("", fragment) for fragment in WZORZEC_LICZBY.findall(wiersz))


def wczytaj_wiersze(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read().splitlines()


if len(sys.argv) != 3:
    sys.exit("użycie: kontrola-liczb.py ZRODLO TLUMACZENIE (porównuje cyfry wiersz do wiersza, bez separatorów)")

zrodlo = wczytaj_wiersze(sys.argv[1])
tlumaczenie = wczytaj_wiersze(sys.argv[2])
if len(zrodlo) != len(tlumaczenie):
    sys.exit(f"różna liczba wierszy: {len(zrodlo)} i {len(tlumaczenie)}")

rozbiezne = 0
for numer, (wiersz_zrodla, wiersz_tlumaczenia) in enumerate(zip(zrodlo, tlumaczenie), start=1):
    if liczby_w_wierszu(wiersz_zrodla) != liczby_w_wierszu(wiersz_tlumaczenia):
        rozbiezne += 1
        print(f"SPRAWDŹ wiersz {numer}: {wiersz_zrodla.strip()} -> {wiersz_tlumaczenia.strip()}")

print(f"wiersze: {len(zrodlo)}, rozbieżne: {rozbiezne}")
sys.exit(1 if rozbiezne else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `argos-translate` · danaco-id-0374 · plik `scripts/kontrola-liczb.py`
