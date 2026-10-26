#!/usr/bin/env python3
# skill: hunyuan3d
# danaco-id: danaco-id-1272
# program: hunyuan3d
# plik: scripts/kontrola-siatki.py
"""Kontrola siatki 3D po generowaniu: python-3d kontrola-siatki.py SIATKA.glb [SIATKA2.glb ...]

Kolumny: plik, wierzcholki, sciany, szczelna, skladowe, wymiary, werdykt.
Werdykt: USZKODZONY (plik pusty albo nieczytelny), ROZPROSZONY (kilka dużych składowych: kawałki obiektu,
pływające fragmenty), OTWARTA (siatka z dziurami: nie nadaje się do druku i operacji logicznych), OK.
"""
import sys

import numpy as np
import trimesh

DUZA_SKLADOWA = 0.05


def ocen(sciezka):
    try:
        scena = trimesh.load(sciezka, force="mesh")
    except Exception as blad:
        return [sciezka, 0, 0, "-", 0, "-", f"USZKODZONY ({type(blad).__name__})"]
    if len(scena.faces) == 0:
        return [sciezka, 0, 0, "-", 0, "-", "USZKODZONY (brak ścian)"]
    # Szwy UV rozdzielają wierzchołki o tym samym położeniu; łączymy je, żeby ocenić samą geometrię.
    scena = trimesh.Trimesh(scena.vertices, scena.faces, process=True)
    skladowe = trimesh.graph.connected_components(scena.face_adjacency, nodes=np.arange(len(scena.faces)), min_len=1)
    udzialy = sorted((len(s) / len(scena.faces) for s in skladowe), reverse=True)
    duze = sum(1 for u in udzialy if u >= DUZA_SKLADOWA)
    wymiary = "x".join(f"{d:.3f}" for d in scena.extents)
    if duze > 1:
        werdykt = "ROZPROSZONY"
    elif not scena.is_watertight:
        werdykt = "OTWARTA"
    else:
        werdykt = "OK"
    return [sciezka, len(scena.vertices), len(scena.faces), "tak" if scena.is_watertight else "nie", len(skladowe), wymiary, werdykt]


def main():
    if len(sys.argv) < 2:
        sys.exit("użycie: kontrola-siatki.py SIATKA.glb [...]")
    print("\t".join(["plik", "wierzcholki", "sciany", "szczelna", "skladowe", "wymiary", "werdykt"]))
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
# Skill `hunyuan3d` · danaco-id-1272 · plik `scripts/kontrola-siatki.py`
