# skill: blender-launcher
# danaco-id: danaco-id-0007
# program: blender-launcher
# plik: scripts/scena-kula.py
import sys

import bpy

argumenty = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argumenty:
    sys.exit("scena-kula: podaj bezwzględną ścieżkę pliku wynikowego po --")

bpy.ops.wm.read_factory_settings(use_empty=True)
scena = bpy.context.scene

bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0)
kula = bpy.context.object
material = bpy.data.materials.new("material-kuli")
material.use_nodes = True
bsdf = material.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.29, 0.35, 0.95, 1)
bsdf.inputs["Roughness"].default_value = 0.25
kula.data.materials.append(material)

bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
bpy.context.object.data.energy = 500
bpy.ops.object.camera_add(location=(4, -4, 3), rotation=(1.1, 0, 0.78))
scena.camera = bpy.context.object

scena.render.engine = "CYCLES"
scena.cycles.device = "CPU"
scena.cycles.samples = 16
scena.cycles.use_denoising = True
scena.render.resolution_x, scena.render.resolution_y = 480, 360
scena.render.image_settings.file_format = "PNG"
scena.render.filepath = argumenty[0]
bpy.ops.render.render(write_still=True)
print("scena-kula: zapisano", scena.render.filepath)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-launcher` · danaco-id-0007 · plik `scripts/scena-kula.py`
