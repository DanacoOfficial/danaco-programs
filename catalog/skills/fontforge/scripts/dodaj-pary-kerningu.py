# skill: fontforge · danaco-id: danaco-id-0557 · program: fontforge · plik: scripts/dodaj-pary-kerningu.py
"""Dodaje pary kerningu do kroju w nowej tabeli GPOS (cecha kern) i zapisuje krój pod nową nazwą.

Użycie: fontforge -lang=py -script dodaj-pary-kerningu.py WEJSCIE.otf WYJSCIE.otf PARA [PARA ...]
PARA ma postać LEWY,PRAWY,WARTOSC, gdzie LEWY i PRAWY to nazwy glifów, a WARTOSC to zmiana odstępu w jednostkach
kroju (ujemna zbliża litery), np. T,y,-70. Kod wyjścia 1 przy nieznanym glifie.
"""
import sys

import fontforge

if len(sys.argv) < 4:
    sys.exit("użycie: dodaj-pary-kerningu.py WEJSCIE WYJSCIE LEWY,PRAWY,WARTOSC ...")
kroj = fontforge.open(sys.argv[1])
kroj.addLookup("pary_dodatkowe", "gpos_pair", (), (("kern", (("latn", ("dflt",)),)),))
kroj.addLookupSubtable("pary_dodatkowe", "pary_dodatkowe_1")
for zapis in sys.argv[3:]:
    lewy, prawy, wartosc = zapis.split(",")
    for nazwa in (lewy, prawy):
        if nazwa not in [g.glyphname for g in kroj.glyphs()]:
            sys.exit(f"brak glifu {nazwa}")
    kroj[lewy].addPosSub("pary_dodatkowe_1", prawy, 0, 0, int(wartosc), 0, 0, 0, 0, 0)
kroj.generate(sys.argv[2])
print(f"zapisano {sys.argv[2]}: par {len(sys.argv) - 3}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
