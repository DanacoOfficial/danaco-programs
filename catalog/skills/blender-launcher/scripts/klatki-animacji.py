# skill: blender-launcher
# danaco-id: danaco-id-0007
# program: blender-launcher
# plik: scripts/klatki-animacji.py
import sys

import bpy

argumenty = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argumenty:
    sys.exit("klatki-animacji: podaj przedrostek plików klatek (ścieżka bezwzględna) po --")

bpy.ops.wm.read_factory_settings(use_empty=True)
scena = bpy.context.scene

bpy.ops.mesh.primitive_cube_add()
szescian = bpy.context.object
szescian.keyframe_insert("location", frame=1)
szescian.location.z = 2
szescian.keyframe_insert("location", frame=3)

bpy.ops.object.camera_add(location=(6, -6, 4), rotation=(1.1, 0, 0.78))
scena.camera = bpy.context.object

scena.frame_start, scena.frame_end = 1, 3
scena.frame_current = scena.frame_start
scena.render.fps = 24
scena.render.use_file_extension = True
scena.render.engine = "BLENDER_WORKBENCH"
scena.render.resolution_x = scena.render.resolution_y = 64
scena.render.image_settings.file_format = "PNG"
scena.render.image_settings.color_mode = "RGB"
scena.render.filepath = argumenty[0]
bpy.ops.render.render(animation=True)
print("klatki-animacji: zapisano klatki", scena.frame_start, "-", scena.frame_end)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-launcher` · danaco-id-0007 · plik `scripts/klatki-animacji.py`
