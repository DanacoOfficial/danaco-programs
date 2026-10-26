# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/kontrola-siatki.py
"""Kontrola siatki przed drukiem lub operacją logiczną: szczelność, spójność orientacji, objętość,
wymiary, liczba części, ścianki zdegenerowane. Opcja --napraw zapisuje poprawioną siatkę.
Kod wyjścia 0 = siatka nadaje się do druku, 1 = nie nadaje się."""
import argparse
import sys

import numpy as np
import trimesh

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("wejscie", help="siatka STL, OBJ, PLY albo GLB")
p.add_argument("--napraw", help="zapisz siatkę po naprawie (scalenie wierzchołków, normalne, dziury) do tego pliku")
a = p.parse_args()

m = trimesh.load(a.wejscie, force="mesh")
if a.napraw:
    m.merge_vertices(merge_tex=True, merge_norm=True)
    m.update_faces(m.nondegenerate_faces())
    trimesh.repair.fix_normals(m)
    trimesh.repair.fill_holes(m)
    m.export(a.napraw)
    print(f"zapisano {a.napraw}")

# szwy UV i normalnych dublują wierzchołki, więc analizujemy kopię ze scalonymi wierzchołkami; plik zostaje nietknięty
m = m.copy()
m.merge_vertices(merge_tex=True, merge_norm=True)
czesci = m.split(only_watertight=False)
zdegenerowane = int((~m.nondegenerate_faces()).sum())
wymiary = np.round(m.extents, 2)
usterki = []
if not m.is_watertight:
    usterki.append("siatka nieszczelna")
if not m.is_winding_consistent:
    usterki.append("niespójna orientacja ścianek")
if m.is_watertight and m.volume <= 0:
    usterki.append("ujemna objętość (odwrócone normalne)")
if zdegenerowane:
    usterki.append(f"{zdegenerowane} ścianek zdegenerowanych")

print(f"trojkatow {len(m.faces)}, wierzcholkow {len(m.vertices)}, czesci {len(czesci)}")
print(f"wymiary {wymiary[0]} x {wymiary[1]} x {wymiary[2]}, objetosc {m.volume:.1f}")
print(f"szczelna {m.is_watertight}, spojna orientacja {m.is_winding_consistent}")
if usterki:
    print("wynik: nie nadaje sie do druku: " + "; ".join(usterki))
    sys.exit(1)
print("wynik: nadaje sie do druku")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/kontrola-siatki.py`
