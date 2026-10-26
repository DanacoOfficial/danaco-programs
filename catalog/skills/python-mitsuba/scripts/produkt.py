# skill: python-mitsuba
# danaco-id: danaco-id-0029
# program: python-mitsuba
# plik: scripts/produkt.py
import argparse
import time

import drjit as dr
import mitsuba as mi
import numpy as np

mi.set_variant("llvm_ad_rgb")

SCIEZKA_HDRI = "/danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr"
GLEBOKOSC_SCIEZKI = 12
DOMYSLNY_ALPHA = 0.1
DOMYSLNY_IOR_SZKLA = 1.5


def srgb_na_liniowy(kolor_hex):
    skladowe = np.array([int(kolor_hex.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(skladowe <= 0.04045, skladowe / 12.92, ((skladowe + 0.055) / 1.055) ** 2.4).tolist()


def zbuduj_bsdf(opis_materialu):
    czesci = opis_materialu.split(":")
    rodzaj = czesci[0]
    if rodzaj == "szklo":
        ior = float(czesci[1]) if len(czesci) > 1 else DOMYSLNY_IOR_SZKLA
        return {"type": "dielectric", "int_ior": ior, "ext_ior": 1.0}
    if rodzaj == "metal":
        alpha = float(czesci[2]) if len(czesci) > 2 else DOMYSLNY_ALPHA
        return {"type": "roughconductor", "material": czesci[1], "alpha": alpha}
    if rodzaj == "plastik":
        alpha = float(czesci[2]) if len(czesci) > 2 else DOMYSLNY_ALPHA
        kolor = {"type": "rgb", "value": srgb_na_liniowy(czesci[1])}
        return {"type": "roughplastic", "diffuse_reflectance": kolor, "alpha": alpha}
    if rodzaj == "mat":
        return {"type": "diffuse", "reflectance": {"type": "rgb", "value": srgb_na_liniowy(czesci[1])}}
    raise ValueError("nieznany materiał: %s" % opis_materialu)


def zbuduj_scene(bsdf, argumenty):
    if argumenty.obj:
        obiekt = {"type": "obj", "filename": argumenty.obj, "bsdf": bsdf}
    else:
        obiekt = {"type": "sphere", "center": [0, 0.6, 0], "radius": 0.6, "bsdf": bsdf}
    kamera = mi.ScalarTransform4f().look_at(origin=[0, 1.2, 5], target=[0, 0.6, 0], up=[0, 1, 0])
    podloga = mi.ScalarTransform4f().rotate([1, 0, 0], -90).scale(4)
    return mi.load_dict({
        "type": "scene",
        "integrator": {"type": "path", "max_depth": GLEBOKOSC_SCIEZKI},
        "sensor": {
            "type": "perspective",
            "fov": 28,
            "to_world": kamera,
            "film": {"type": "hdrfilm", "width": argumenty.szer, "height": argumenty.wys},
            "sampler": {"type": "independent", "sample_count": argumenty.spp},
        },
        "env": {"type": "envmap", "filename": argumenty.hdri},
        "obiekt": obiekt,
        "podloga": {
            "type": "rectangle",
            "to_world": podloga,
            "bsdf": {"type": "diffuse", "reflectance": {"type": "rgb", "value": 0.5}},
        },
    })


def wczytaj_argumenty():
    parser = argparse.ArgumentParser(
        description="Kula albo model OBJ na szarej podłodze w oświetleniu HDRI: szybka próba materiału.",
        epilog="MATERIAL: szklo | szklo:IOR | metal:Au|Ag|Cu|Al|Cr[:alpha] | plastik:#RRGGBB[:alpha] | mat:#RRGGBB",
    )
    parser.add_argument("material", nargs="?")
    parser.add_argument("wyjscie", nargs="?", help="plik wynikowy, format wg rozszerzenia (png, exr)")
    parser.add_argument("--spp", type=int, default=256)
    parser.add_argument("--szer", type=int, default=800)
    parser.add_argument("--wys", type=int, default=600)
    parser.add_argument("--hdri", default=SCIEZKA_HDRI)
    parser.add_argument("--obj")
    parser.add_argument("--watki", type=int, default=8)
    parser.add_argument("--kolor-liniowy", metavar="HEX", help="wypisz liniowe RGB koloru #RRGGBB i zakończ")
    argumenty = parser.parse_args()
    if not argumenty.kolor_liniowy and not (argumenty.material and argumenty.wyjscie):
        parser.error("podaj MATERIAL i WYJSCIE albo --kolor-liniowy")
    return argumenty


def main():
    argumenty = wczytaj_argumenty()
    if argumenty.kolor_liniowy:
        print("%.3f %.3f %.3f" % tuple(srgb_na_liniowy(argumenty.kolor_liniowy)))
        return
    dr.set_thread_count(argumenty.watki)
    scena = zbuduj_scene(zbuduj_bsdf(argumenty.material), argumenty)
    start = time.time()
    obraz = mi.render(scena)
    np.array(obraz)
    mi.util.write_bitmap(argumenty.wyjscie, obraz)
    czas = time.time() - start
    print("%s: %dx%d, %d spp, %.1f s" % (argumenty.wyjscie, argumenty.szer, argumenty.wys, argumenty.spp, czas))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-mitsuba` · danaco-id-0029 · plik `scripts/produkt.py`
