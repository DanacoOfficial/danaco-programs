# skill: python-bpy
# danaco-id: danaco-id-0028
# program: python-bpy
# plik: scripts/scena-produktowa.py
"""Scena produktowa budowana kodem: podłoga, kula z materiałem PBR, światło obszarowe,
kamera i render Cycles na CPU. Uruchamianie: python-bpy scena-produktowa.py [opcje]"""
import argparse
import os

import bpy

KOLORY_WARIANTOW = [
    (0.8, 0.15, 0.1, 1.0),
    (0.1, 0.4, 0.8, 1.0),
    (0.1, 0.7, 0.2, 1.0),
]


def odczytaj_argumenty():
    parser = argparse.ArgumentParser(description="Render sceny produktowej silnikiem Cycles na CPU")
    parser.add_argument("--wyjscie", default="out/render.png", help="ścieżka pliku wynikowego")
    parser.add_argument("--probki", type=int, default=32, help="scene.cycles.samples")
    parser.add_argument("--szerokosc", type=int, default=320)
    parser.add_argument("--wysokosc", type=int, default=240)
    parser.add_argument("--odszumianie", action="store_true", help="scene.cycles.use_denoising = True")
    parser.add_argument("--widok", choices=("skos", "gora"), default="skos")
    parser.add_argument("--format", dest="format_pliku", choices=("PNG", "JPEG", "OPEN_EXR"), default="PNG")
    parser.add_argument("--warianty", action="store_true",
                        help="trzy renderu z różnym kolorem kuli w jednym procesie")
    return parser.parse_args()


def zbuduj_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    podloga = bpy.context.object
    material_podlogi = bpy.data.materials.new("Podloga")
    material_podlogi.diffuse_color = (0.12, 0.12, 0.12, 1.0)
    podloga.data.materials.append(material_podlogi)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 1))
    kula = bpy.context.object
    bpy.ops.object.shade_smooth()
    material_kuli = bpy.data.materials.new("Kula")
    material_kuli.use_nodes = True
    bsdf = material_kuli.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = KOLORY_WARIANTOW[0]
    bsdf.inputs["Roughness"].default_value = 0.25
    kula.data.materials.append(material_kuli)

    bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
    swiatlo = bpy.context.object
    swiatlo.data.energy = 500
    swiatlo.data.size = 3
    return scene, bsdf


def ustaw_kamere(scene, widok):
    if widok == "gora":
        bpy.ops.object.camera_add(location=(0, 0, 6), rotation=(0, 0, 0))
    else:
        bpy.ops.object.camera_add(location=(4, -5, 2.5), rotation=(1.15, 0, 0.7))
    scene.camera = bpy.context.object


def ustaw_render(scene, argumenty):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = argumenty.probki
    scene.cycles.use_denoising = argumenty.odszumianie
    scene.render.resolution_x = argumenty.szerokosc
    scene.render.resolution_y = argumenty.wysokosc
    scene.render.image_settings.file_format = argumenty.format_pliku


def renderuj(scene, sciezka):
    katalog = os.path.dirname(os.path.abspath(sciezka))
    os.makedirs(katalog, exist_ok=True)
    scene.render.filepath = sciezka
    bpy.ops.render.render(write_still=True)
    print("RENDER OK ->", scene.render.filepath)


def main():
    argumenty = odczytaj_argumenty()
    scene, bsdf = zbuduj_scene()
    ustaw_kamere(scene, argumenty.widok)
    ustaw_render(scene, argumenty)
    if argumenty.warianty:
        baza, rozszerzenie = os.path.splitext(argumenty.wyjscie)
        for numer, kolor in enumerate(KOLORY_WARIANTOW):
            bsdf.inputs["Base Color"].default_value = kolor
            renderuj(scene, f"{baza}-{numer}{rozszerzenie}")
    else:
        renderuj(scene, argumenty.wyjscie)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-bpy` · danaco-id-0028 · plik `scripts/scena-produktowa.py`
