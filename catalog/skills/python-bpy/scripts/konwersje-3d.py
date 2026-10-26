# skill: python-bpy
# danaco-id: danaco-id-0028
# program: python-bpy
# plik: scripts/konwersje-3d.py
"""Eksport, konwersja, kontrola i render modeli 3D przez bpy.
Podpolecenia: eksport, konwersja, kontrola, render.
Uruchamianie: python-bpy konwersje-3d.py <podpolecenie> [opcje]"""
import argparse
import os

import bpy


def pusta_scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def przygotuj_katalog(sciezka):
    os.makedirs(os.path.dirname(os.path.abspath(sciezka)), exist_ok=True)


def eksport(argumenty):
    pusta_scena()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0)
    glb = os.path.join(argumenty.katalog, "kula.glb")
    stl = os.path.join(argumenty.katalog, "kula.stl")
    przygotuj_katalog(glb)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB")
    bpy.ops.wm.stl_export(filepath=stl)
    print("EKSPORT OK ->", glb, stl)


def konwersja(argumenty):
    pusta_scena()
    bpy.ops.wm.stl_import(filepath=argumenty.wejscie)
    przygotuj_katalog(argumenty.wyjscie)
    bpy.ops.export_scene.gltf(filepath=argumenty.wyjscie, export_format="GLB")
    print("KONWERSJA OK ->", argumenty.wyjscie)


def kontrola(argumenty):
    pusta_scena()
    bpy.ops.import_scene.gltf(filepath=argumenty.model)
    for obiekt in bpy.data.objects:
        wierzcholki = len(obiekt.data.vertices) if obiekt.type == "MESH" else "-"
        print("OBIEKT PO REIMPORCIE:", obiekt.name, obiekt.type, wierzcholki)


def render(argumenty):
    scene = pusta_scena()
    bpy.ops.import_scene.gltf(filepath=argumenty.model)
    print("PO IMPORCIE:", [(o.name, o.type) for o in bpy.data.objects])
    bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
    bpy.context.object.data.energy = 500
    bpy.ops.object.camera_add(location=(4, -5, 2.5), rotation=(1.15, 0, 0.7))
    scene.camera = bpy.context.object
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = argumenty.probki
    scene.render.resolution_x = 240
    scene.render.resolution_y = 180
    przygotuj_katalog(argumenty.wyjscie)
    scene.render.filepath = argumenty.wyjscie
    bpy.ops.render.render(write_still=True)
    print("RENDER OK ->", scene.render.filepath)


def main():
    parser = argparse.ArgumentParser(description="Operacje na modelach 3D przez bpy")
    podpolecenia = parser.add_subparsers(dest="polecenie", required=True)

    p_eksport = podpolecenia.add_parser("eksport", help="kula UV do kula.glb i kula.stl")
    p_eksport.add_argument("--katalog", default="out")
    p_eksport.set_defaults(funkcja=eksport)

    p_konwersja = podpolecenia.add_parser("konwersja", help="STL do GLB")
    p_konwersja.add_argument("--wejscie", required=True)
    p_konwersja.add_argument("--wyjscie", required=True)
    p_konwersja.set_defaults(funkcja=konwersja)

    p_kontrola = podpolecenia.add_parser("kontrola", help="import glTF i liczba wierzchołków")
    p_kontrola.add_argument("--model", required=True)
    p_kontrola.set_defaults(funkcja=kontrola)

    p_render = podpolecenia.add_parser("render", help="import glTF, światło, kamera, render Cycles")
    p_render.add_argument("--model", required=True)
    p_render.add_argument("--wyjscie", default="out/model.png")
    p_render.add_argument("--probki", type=int, default=24)
    p_render.set_defaults(funkcja=render)

    argumenty = parser.parse_args()
    argumenty.funkcja(argumenty)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-bpy` · danaco-id-0028 · plik `scripts/konwersje-3d.py`
