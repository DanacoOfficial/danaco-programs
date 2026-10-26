# skill: blender-system-info-sh
# danaco-id: danaco-id-0009
# program: blender-system-info.sh
# plik: scripts/dane-srodowiska.py
import os
import platform
import sys

import bpy

scena = bpy.context.scene
silnik_startowy = scena.render.engine
dostepne_silniki = []
for nazwa in ("CYCLES", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        scena.render.engine = nazwa
        dostepne_silniki.append(nazwa)
    except TypeError:
        pass
scena.render.engine = silnik_startowy
wersja_liczbowa = ".".join(str(czesc) for czesc in bpy.app.version)

dane = [
    ("wersja", bpy.app.version_string),
    ("wersja-liczbowa", wersja_liczbowa),
    ("python", sys.version.split()[0]),
    ("system", platform.system()),
    ("architektura", platform.machine()),
    ("jadro", platform.release()),
    ("silniki", ", ".join(dostepne_silniki)),
    ("silnik-sceny", scena.render.engine),
    ("urzadzenie-cycles", scena.cycles.device),
    ("watki-procesora", str(os.cpu_count())),
    ("tryb-bez-okna", str(bpy.app.background)),
    ("jednostki-sceny", scena.unit_settings.system),
    ("skala-jednostek", str(scena.unit_settings.scale_length)),
    ("rozdzielczosc-sceny", f"{scena.render.resolution_x}x{scena.render.resolution_y}"),
    ("zakres-klatek", f"{scena.frame_start}-{scena.frame_end}"),
    ("format-obrazu", scena.render.image_settings.file_format),
]

if "CYCLES" not in dostepne_silniki:
    print("ostrzezenie: brak silnika CYCLES na liście silników")

for nazwa, wartosc in dane:
    print(f"{nazwa}: {wartosc}")

print(f"liczba-danych: {len(dane)}")
print(f"sciezka-programu: {bpy.app.binary_path}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-system-info-sh` · danaco-id-0009 · plik `scripts/dane-srodowiska.py`
