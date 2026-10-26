# skill: blender-thumbnailer
# danaco-id: danaco-id-0010
# program: blender-thumbnailer
# plik: scripts/buduj-plik-blend.py
import argparse
import sys

import bpy


def wczytaj_argumenty():
    reszta = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(
        prog="blender -b -P buduj-plik-blend.py --",
        description="Zapisuje plik .blend do prób z blender-thumbnailer.",
    )
    podpolecenia = parser.add_subparsers(dest="rodzaj", required=True)

    pusta = podpolecenia.add_parser("pusta", help="pusta scena z miniaturą ogólną")
    pusta.add_argument("wyjscie", help="ścieżka zapisywanego pliku .blend")
    pusta.add_argument(
        "kompresja",
        nargs="?",
        choices=("zwykly", "zstd"),
        help="zwykly: bez kompresji, zstd: kompresja zstd; domyślnie wybiera Blender",
    )

    biblioteka = podpolecenia.add_parser(
        "biblioteka", help="biblioteka obiektów z jednym sześcianem, bez miniatury"
    )
    biblioteka.add_argument("wyjscie", help="ścieżka zapisywanego pliku .blend")
    return parser.parse_args(reszta)


def zapisz_pusta_scene(wyjscie, kompresja):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kompresja == "zwykly":
        bpy.ops.wm.save_as_mainfile(filepath=wyjscie, compress=False)
    elif kompresja == "zstd":
        bpy.ops.wm.save_as_mainfile(filepath=wyjscie, compress=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=wyjscie)


def zapisz_biblioteke(wyjscie):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add()
    bpy.data.libraries.write(wyjscie, {bpy.data.objects[0]})


def main():
    argumenty = wczytaj_argumenty()
    if argumenty.rodzaj == "pusta":
        zapisz_pusta_scene(argumenty.wyjscie, argumenty.kompresja)
    else:
        zapisz_biblioteke(argumenty.wyjscie)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-thumbnailer` · danaco-id-0010 · plik `scripts/buduj-plik-blend.py`
