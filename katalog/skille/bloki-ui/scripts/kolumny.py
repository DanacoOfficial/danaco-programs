#!/usr/bin/env python3
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/kolumny.py
"""Składa zrzuty obok siebie w jeden arkusz: kolumny.py WYJSCIE.png SZEROKOSC_KOLUMNY ZRZUT.png...

Każdy zrzut jest skalowany do podanej szerokości z zachowaniem proporcji; kolumny są wyrównane do góry, z numerem w rogu.
Używa porownaj-bloki.sh; wymaga Pillow (środowisko kod/python/srodowiska/dane).
"""
import sys

from PIL import Image, ImageDraw

if len(sys.argv) < 4:
    sys.exit(__doc__)
wyjscie, szerokosc, pliki = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
obrazy = []
for p in pliki:
    i = Image.open(p).convert("RGB")
    obrazy.append(i.resize((szerokosc, max(1, round(i.height * szerokosc / i.width))), Image.LANCZOS))
wysokosc = max(i.height for i in obrazy)
arkusz = Image.new("RGB", (len(obrazy) * (szerokosc + 12) + 12, wysokosc + 24), (226, 225, 221))
rys = ImageDraw.Draw(arkusz)
for n, i in enumerate(obrazy):
    x = 12 + n * (szerokosc + 12)
    arkusz.paste(i, (x, 12))
    rys.rectangle((x, 12, x + 26, 34), fill=(25, 27, 37))
    rys.text((x + 8, 17), str(n + 1), fill=(255, 255, 255))
arkusz.save(wyjscie)
print(wyjscie, arkusz.size)
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/kolumny.py`
