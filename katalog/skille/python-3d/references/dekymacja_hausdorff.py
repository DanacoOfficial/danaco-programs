# Pomiar jakości dekymacji (PyMeshLab) odległością Hausdorffa względem oryginału. Wejście: h.ply w katalogu bieżącym
# (np. z trimesh: trimesh.load(model.glb, force="mesh").export("h.ply")). Uruchom: python-3d dekymacja_hausdorff.py
# Sprawdzone 01.10.2026 na DamagedHelmet (15 452 trójkątów).
import pymeshlab, trimesh, time, numpy as np
m=trimesh.load('h.ply'); diag=np.linalg.norm(m.extents)
for scal, pb in ((False,True),(True,True),(True,False)):
    for frac in (0.5,0.2,0.05):
        ms=pymeshlab.MeshSet(); ms.load_new_mesh('h.ply')
        if scal: ms.meshing_merge_close_vertices()
        n0=ms.current_mesh().face_number(); t=time.time()
        ms.meshing_decimation_quadric_edge_collapse(targetperc=frac, preservenormal=True, preserveboundary=pb, qualitythr=0.3)
        dt=time.time()-t; n=ms.current_mesh().face_number()
        ms.load_new_mesh('h.ply')
        r=ms.get_hausdorff_distance(sampledmesh=1, targetmesh=0, samplenum=200000)
        print(f'scal={scal} brzegi={pb} cel {frac:.2f}: {n0}->{n} tri ({dt:.2f}s), Hausdorff max {r["max"]/diag*100:.2f}%, RMS {r["RMS"]/diag*100:.3f}% przekatnej')
