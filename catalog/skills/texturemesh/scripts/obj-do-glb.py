# skill: texturemesh | danaco-id: danaco-id-0005 | program: TextureMesh | plik: scripts/obj-do-glb.py
"""OBJ z TextureMesh do GLB z osadzoną teksturą (blender -b --python obj-do-glb.py -- we.obj wy.glb).

Scena startuje z ustawień fabrycznych bez obiektów, więc w GLB jest tylko zaimportowany model z teksturą
wskazaną w pliku MTL. Bez dokładnie dwóch ścieżek po "--" skrypt kończy się komunikatem użycia i kodem 1.
"""
import sys

import bpy

argumenty = sys.argv[sys.argv.index("--") + 1:]
if len(argumenty) != 2:
    sys.exit("użycie: blender -b --python obj-do-glb.py -- model.obj model.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=argumenty[0])
bpy.ops.export_scene.gltf(filepath=argumenty[1], export_format="GLB")
print("GLB zapisany:", argumenty[1])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
