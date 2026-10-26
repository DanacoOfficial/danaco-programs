# skill: python-tekst-pl
# danaco-id: danaco-id-0442
# program: python-tekst-pl
# plik: scripts/synsety.py
"""Znaczenia słowa w Słowosieci 4.2 (pakiet wn): synonimy i definicja każdego synsetu.

Użycie: python-tekst-pl synsety.py SLOWO [--limit N]
Wyjście: dla każdego znaczenia wiersz INDEKS<TAB>lematy<TAB>definicja, w kolejności ze Słowosieci. Synsety są uporządkowane
według znaczeń, więc pierwszy nie musi być tym, o które chodzi: wybieraj znaczenie po definicji i lematach.
"""
import argparse
import sys

import wn

parser = argparse.ArgumentParser(description="Znaczenia słowa w Słowosieci")
parser.add_argument("slowo")
parser.add_argument("--limit", type=int, default=10)
opcje = parser.parse_args()

if opcje.limit < 1:
    parser.error("--limit musi być dodatni")

slowosiec = wn.Wordnet("plwn:4.2")
znaczenia = slowosiec.synsets(opcje.slowo)
if not znaczenia:
    print(f"brak znaczeń w Słowosieci dla: {opcje.slowo}", file=sys.stderr)
    sys.exit(1)

for indeks, znaczenie in enumerate(znaczenia[: opcje.limit]):
    definicja = znaczenie.definition() or "(bez definicji)"
    print(f"{indeks}\t{', '.join(znaczenie.lemmas())}\t{definicja}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-tekst-pl` · danaco-id-0442 · plik `scripts/synsety.py`
