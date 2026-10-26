# skill: kokoro
# danaco-id: danaco-id-0502
# program: kokoro
# plik: scripts/przeglad-wymowy.py
"""Słowa tekstu z fonemami Kokoro bez syntezy (sam G2P). Użycie: przeglad-wymowy.py TEKST.txt [--podejrzane]"""

import argparse
import re

from kokoro import KPipeline

parser = argparse.ArgumentParser()
parser.add_argument("tekst")
parser.add_argument("--jezyk", default="a", help="kod języka potoku (a, b, e, f, h, i, j, p, z)")
parser.add_argument("--podejrzane", action="store_true", help="tylko liczby, skróty wielkimi literami, znaki spoza ASCII")
arg = parser.parse_args()

wzorzec = re.compile(r"\d|^[A-Z]{2,}|[^\x00-\x7f]")
potok = KPipeline(lang_code=arg.jezyk, repo_id="hexgrad/Kokoro-82M", model=False)
with open(arg.tekst, encoding="utf-8") as plik:
    tekst = plik.read()
liczba = 0
for wynik in potok(tekst, voice=None):
    for slowo in wynik.tokens or []:
        tresc = slowo.text.strip()
        if not tresc or not slowo.phonemes:
            continue
        if arg.podejrzane and not wzorzec.search(tresc):
            continue
        liczba += 1
        print(f"{tresc}\t{slowo.phonemes}")
print(f"słów: {liczba}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kokoro` · danaco-id-0502 · plik `scripts/przeglad-wymowy.py`
