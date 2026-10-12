#!/usr/bin/env python3
# skill: refinemesh
# danaco-id: danaco-id-0004
# program: RefineMesh
# plik: scripts/sprawdz-stabilnosc.py
"""Sprawdza, czy RefineMesh nie rozbiegł się numerycznie: porównuje pole powierzchni i względną długość krawędzi.

Użycie: python-3d sprawdz-stabilnosc.py PRZED.ply PO.ply [--prog 1.5]
Względna długość krawędzi to mediana krawędzi podzielona przez pierwiastek ze średniego pola ściany, więc
decymacja jej nie zmienia. Kod wyjścia 0, gdy stosunki pola i względnej długości po/przed mieszczą się w przedziale od 1/prog do prog,
1 przy rozbiegu (wynik do odrzucenia), 2 przy błędnym wywołaniu lub nieczytelnym pliku.
"""
import argparse
import sys

import numpy as np
import trimesh


def miary(sciezka):
    siatka = trimesh.load(sciezka, force="mesh", process=False)
    krawedzie = siatka.vertices[siatka.edges_unique]
    dlugosci = np.linalg.norm(krawedzie[:, 0] - krawedzie[:, 1], axis=1)
    wzgledna = float(np.median(dlugosci)) / np.sqrt(float(siatka.area) / len(siatka.faces)) if siatka.area > 0 else float("inf")
    return float(siatka.area), wzgledna, len(siatka.vertices), len(siatka.faces)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("przed")
    parser.add_argument("po")
    parser.add_argument("--prog", type=float, default=1.5)
    argumenty = parser.parse_args()
    try:
        przed, po = miary(argumenty.przed), miary(argumenty.po)
    except (OSError, ValueError) as blad:
        print(f"BŁĄD: {blad}", file=sys.stderr)
        return 2
    pole = po[0] / przed[0] if przed[0] else float("inf")
    krawedz = po[1] / przed[1] if przed[1] else float("inf")
    print(f"pole po/przed {pole:.3g}, względna krawędź po/przed {krawedz:.3g}, wierzchołki {przed[2]} -> {po[2]}")
    if np.isfinite(pole) and all(1 / argumenty.prog <= w <= argumenty.prog for w in (pole, krawedz)):
        print("wynik: stabilny")
        return 0
    print("wynik: ROZBIEG — odrzuć siatkę, obniż --regularity-weight")
    return 1


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `refinemesh` · danaco-id-0004 · plik `scripts/sprawdz-stabilnosc.py`
