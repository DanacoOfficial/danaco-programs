# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/poziomy-probek.py
#
# Renderuje wczytaną scenę .blend kilka razy w jednym procesie, z rosnącą liczbą próbek, i mierzy czas
# każdego poziomu. Ostatni poziom z odszumianiem to wzorzec, a pozostałe porównuje porownaj-probki.py.
# Użycie: b8.sh scena.blend -P poziomy-probek.py -- KATALOG 8,16,32,64,128 [bez-odszumiania]
import sys
import time

import bpy

arg = sys.argv[sys.argv.index("--") + 1:]
katalog, poziomy = arg[0], [int(x) for x in arg[1].split(",")]
sc = bpy.context.scene
c = sc.cycles
c.use_adaptive_sampling = False
sc.render.image_settings.file_format = "PNG"
zadania = [(p, True) for p in poziomy]
if "bez-odszumiania" in arg[2:]:
    zadania += [(p, False) for p in poziomy[:3]]
for p, odszum in zadania:
    c.samples = p
    c.use_denoising = odszum
    nazwa = f"{katalog}/p{p:04d}-{'odszum' if odszum else 'surowy'}.png"
    sc.render.filepath = nazwa
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"POMIAR\t{p}\t{'odszum' if odszum else 'surowy'}\t{time.time() - t:.1f}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/poziomy-probek.py`
