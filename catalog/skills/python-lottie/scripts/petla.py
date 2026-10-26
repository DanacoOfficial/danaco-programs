#!/usr/bin/env python-lottie
# skill: python-lottie
# danaco-id: danaco-id-1163
# program: python-lottie
# plik: scripts/petla.py
"""Porównuje pierwszą i ostatnią klatkę animacji Lottie (renderer cairo biblioteki lottie).

Użycie: python-lottie petla.py ANIM.json
Wypisuje różnicę RMS w procentach najbardziej różniącego się kanału RGBA. Pętla bez szwu: poniżej 1%.
Animacja wejścia (intro) ma tu wartości kilkudziesięciu procent — to normalne.
Kod wyjścia 0 zawsze, gdy render się udał; 2, gdy plik nie da się wyrenderować.
"""
import os
import sys
import tempfile

from PIL import Image, ImageChops, ImageStat
from lottie.exporters.cairo import export_png
from lottie.importers.core import import_lottie

an = import_lottie(sys.argv[1])
with tempfile.TemporaryDirectory() as kat:
    a, b = os.path.join(kat, "a.png"), os.path.join(kat, "b.png")
    try:
        export_png(an, a, an.in_point)
        export_png(an, b, an.out_point - 1)
    except (AttributeError, ValueError) as blad:
        print(f"render niemożliwy: {blad}", file=sys.stderr)
        sys.exit(2)
    roznica = ImageChops.difference(Image.open(a).convert("RGBA"), Image.open(b).convert("RGBA"))
    rms = max(ImageStat.Stat(roznica).rms)
print(f"pierwsza vs ostatnia klatka: {100 * rms / 255:.2f}%")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lottie` · danaco-id-1163 · plik `scripts/petla.py`
