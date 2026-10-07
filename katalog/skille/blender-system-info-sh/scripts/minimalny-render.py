# skill: blender-system-info-sh
# danaco-id: danaco-id-0009
# program: blender-system-info.sh
# plik: scripts/minimalny-render.py
import sys

import bpy

argumenty = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argumenty) != 2:
    sys.exit("minimalny-render: podaj nazwę silnika i bezwzględną ścieżkę pliku wynikowego po --")
nazwa_silnika, plik_wynikowy = argumenty

bpy.ops.wm.read_factory_settings(use_empty=True)
scena = bpy.context.scene

bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0)
bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
bpy.context.object.data.energy = 500
bpy.ops.object.camera_add(location=(4, -4, 3), rotation=(1.1, 0, 0.78))
scena.camera = bpy.context.object

scena.render.engine = nazwa_silnika
if nazwa_silnika == "CYCLES":
    scena.cycles.device = "CPU"
    scena.cycles.samples = 8
    scena.cycles.use_denoising = True

scena.render.resolution_x = 160
scena.render.resolution_y = 120
scena.render.resolution_percentage = 100
scena.frame_current = 1
scena.render.use_file_extension = True
scena.render.film_transparent = False
scena.render.image_settings.file_format = "PNG"
scena.render.image_settings.color_mode = "RGB"
scena.render.filepath = plik_wynikowy

bpy.ops.render.render(write_still=True)
print("minimalny-render: silnik", scena.render.engine, "zapisano", scena.render.filepath)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-system-info-sh` · danaco-id-0009 · plik `scripts/minimalny-render.py`
