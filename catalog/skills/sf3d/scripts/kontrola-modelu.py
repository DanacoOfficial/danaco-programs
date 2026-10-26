#!/usr/bin/env python3
# skill: sf3d
# danaco-id: danaco-id-1277
# program: sf3d
# plik: scripts/kontrola-modelu.py
"""Kontrola modelu GLB z sf3d: python-3d kontrola-modelu.py MODEL.glb [MODEL2.glb ...]

Kolumny: plik, wierzcholki, sciany, szczelna, tekstura, wymiary, werdykt.
Werdykt: USZKODZONY (plik pusty albo nieczytelny), BEZ_TEKSTURY (brak mapy koloru w materiale), ROZPROSZONY (kilka dużych składowych), OK.
"""
import sys

import numpy as np
import trimesh

DUZA_SKLADOWA = 0.05


def tekstura(siatka):
    materialy = getattr(siatka.visual, "material", None)
    obraz = getattr(materialy, "baseColorTexture", None) or getattr(materialy, "image", None)
    return f"{obraz.size[0]}x{obraz.size[1]}" if obraz is not None else "brak"


def ocen(sciezka):
    try:
        scena = trimesh.load(sciezka, force="mesh")
    except Exception as blad:
        return [sciezka, 0, 0, "-", "-", "-", f"USZKODZONY ({type(blad).__name__})"]
    if len(scena.faces) == 0:
        return [sciezka, 0, 0, "-", "-", "-", "USZKODZONY (brak ścian)"]
    mapa = tekstura(scena)
    geometria = trimesh.Trimesh(scena.vertices, scena.faces, process=True)
    skladowe = trimesh.graph.connected_components(geometria.face_adjacency, nodes=np.arange(len(geometria.faces)), min_len=1)
    duze = sum(1 for s in skladowe if len(s) / len(geometria.faces) >= DUZA_SKLADOWA)
    wymiary = "x".join(f"{d:.3f}" for d in geometria.extents)
    if duze > 1:
        werdykt = "ROZPROSZONY"
    elif mapa == "brak":
        werdykt = "BEZ_TEKSTURY"
    else:
        werdykt = "OK"
    return [sciezka, len(geometria.vertices), len(geometria.faces), "tak" if geometria.is_watertight else "nie", mapa, wymiary, werdykt]


def main():
    if len(sys.argv) < 2:
        sys.exit("użycie: kontrola-modelu.py MODEL.glb [...]")
    print("\t".join(["plik", "wierzcholki", "sciany", "szczelna", "tekstura", "wymiary", "werdykt"]))
    kod = 0
    for sciezka in sys.argv[1:]:
        wiersz = ocen(sciezka)
        print("\t".join(str(x) for x in wiersz))
        if wiersz[-1] != "OK":
            kod = 1
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sf3d` · danaco-id-1277 · plik `scripts/kontrola-modelu.py`
