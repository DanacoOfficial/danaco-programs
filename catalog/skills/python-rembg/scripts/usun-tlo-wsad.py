#!/usr/bin/env python3
# skill: python-rembg
# danaco-id: danaco-id-0986
# program: python-rembg
# plik: scripts/usun-tlo-wsad.py
"""Usuwa tło ze wszystkich obrazów katalogu jedną sesją modelu (model wczytany raz).

Użycie: python-rembg usun-tlo-wsad.py KATALOG_WE KATALOG_WY [MODEL] [--maska] [--tlo R,G,B]
Domyślny model: isnet-general-use. Wynik: PNG z alfą (albo maska L, albo JPEG na kolorze tła).
"""
import argparse
import pathlib
import sys
import time

from PIL import Image
from rembg import new_session, remove

p = argparse.ArgumentParser()
p.add_argument("we")
p.add_argument("wy")
p.add_argument("model", nargs="?", default="isnet-general-use")
p.add_argument("--maska", action="store_true")
p.add_argument("--tlo", help="kolor tła R,G,B zamiast przezroczystości")
a = p.parse_args()

pliki = sorted(f for f in pathlib.Path(a.we).iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
if not pliki:
    sys.exit(f"brak obrazów w {a.we}")
wy = pathlib.Path(a.wy)
wy.mkdir(parents=True, exist_ok=True)
sesja = new_session(a.model)
tlo = tuple(int(x) for x in a.tlo.split(",")) + (255,) if a.tlo else None
for f in pliki:
    t = time.time()
    obraz = remove(Image.open(f), session=sesja, only_mask=a.maska, bgcolor=tlo)
    if tlo:
        cel = wy / (f.stem + ".jpg")
        obraz.convert("RGB").save(cel, quality=92)
    else:
        cel = wy / (f.stem + ".png")
        obraz.save(cel)
    print(f"{f.name}\t{cel.name}\t{time.time() - t:.2f} s")
print(f"gotowe: {len(pliki)} plików, model {a.model}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-rembg` · danaco-id-0986 · plik `scripts/usun-tlo-wsad.py`
