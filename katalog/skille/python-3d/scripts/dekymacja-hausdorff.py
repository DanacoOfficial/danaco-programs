# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/dekymacja-hausdorff.py
import argparse
import sys

import numpy as np
import pymeshlab
import trimesh

p = argparse.ArgumentParser(description="Dekymacja PyMeshLab z pomiarem odległości Hausdorffa względem oryginału.")
p.add_argument("wejscie", help="siatka (STL, OBJ, PLY, GLB)")
p.add_argument("--cele", default="0.5,0.2,0.05", help="ułamki trójkątów do zachowania, po przecinku")
p.add_argument("--bez-scalania", action="store_true", help="nie scalaj bliskich wierzchołków (zachowuje UV)")
p.add_argument("--zapisz", help="zapisz siatkę dla ostatniego celu do tego pliku")
a = p.parse_args()

siatka = trimesh.load(a.wejscie, force="mesh")
siatka.export("_oryginal.ply")
przekatna = float(np.linalg.norm(siatka.extents))
for cel in (float(x) for x in a.cele.split(",")):
    ms = pymeshlab.MeshSet()
    ms.load_new_mesh("_oryginal.ply")
    if not a.bez_scalania:
        ms.meshing_merge_close_vertices()
    przed = ms.current_mesh().face_number()
    ms.meshing_decimation_quadric_edge_collapse(targetperc=cel, preservenormal=True, qualitythr=0.3)
    po = ms.current_mesh().face_number()
    if a.zapisz:
        ms.save_current_mesh(a.zapisz)
    ms.load_new_mesh("_oryginal.ply")
    r = ms.get_hausdorff_distance(sampledmesh=1, targetmesh=0, samplenum=200000)
    print(f"cel {cel:.2f}: {przed} -> {po} trojkatow, Hausdorff max {r['max'] / przekatna * 100:.2f}%, "
          f"RMS {r['RMS'] / przekatna * 100:.3f}% przekatnej")
sys.stdout.flush()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/dekymacja-hausdorff.py`
