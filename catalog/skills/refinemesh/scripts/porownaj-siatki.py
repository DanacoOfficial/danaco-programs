# skill: refinemesh
# danaco-id: danaco-id-0004
# program: RefineMesh
# plik: scripts/porownaj-siatki.py
"""Porównuje dwie siatki (przed i po RefineMesh): liczebność, powierzchnia, szczelność,
ostrość krawędzi i odległość kształtu w procentach przekątnej. Opcjonalnie zapisuje
obraz obu siatek obok siebie. Uruchamiaj przez python-3d."""
import argparse

import numpy as np
import trimesh
from scipy.spatial import cKDTree

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("przed", help="siatka wejściowa RefineMesh (PLY, OBJ, STL, GLB)")
p.add_argument("po", help="siatka wynikowa")
p.add_argument("--probki", type=int, default=50000, help="punkty na powierzchni do pomiaru odległości")
p.add_argument("--obraz", help="zapis PNG z obiema siatkami obok siebie")
p.add_argument("--azymut", type=float, default=30.0, help="obrót kamery wokół pionu w stopniach")
p.add_argument("--elewacja", type=float, default=20.0, help="uniesienie kamery w stopniach")
a = p.parse_args()


def wczytaj(sciezka):
    m = trimesh.load(sciezka, force="mesh", process=False)
    m.merge_vertices()
    return m


def opis(nazwa, m):
    kat = np.degrees(m.face_adjacency_angles)
    print(
        f"{nazwa}: wierzcholkow {len(m.vertices)}, trojkatow {len(m.faces)}, "
        f"pole {m.area:.4f}, szczelna {m.is_watertight}, "
        f"mediana krawedzi {np.median(m.edges_unique_length):.5f}, "
        f"kat miedzy sasiednimi sciankami: srednia {kat.mean():.2f} stopnia, p95 {np.percentile(kat, 95):.1f}"
    )


przed, po = wczytaj(a.przed), wczytaj(a.po)
opis("przed", przed)
opis("po   ", po)

przekatna = float(np.linalg.norm(przed.bounds[1] - przed.bounds[0]))
sa, _ = trimesh.sample.sample_surface(przed, a.probki, seed=1)
sb, _ = trimesh.sample.sample_surface(po, a.probki, seed=2)
# odległość punktu jednej siatki do gęstej próbki powierzchni drugiej, nie do jej wierzchołków
gestosc_po, _ = trimesh.sample.sample_surface(po, 4 * a.probki, seed=3)
gestosc_przed, _ = trimesh.sample.sample_surface(przed, 4 * a.probki, seed=4)
odl = np.concatenate([cKDTree(gestosc_po).query(sa)[0], cKDTree(gestosc_przed).query(sb)[0]])
proc = lambda x: 100 * x / przekatna
print(
    f"odleglosc w % przekatnej: srednia {proc(odl.mean()):.3f}, p95 {proc(np.percentile(odl, 95)):.3f}, "
    f"p99 {proc(np.percentile(odl, 99)):.3f}, maksymalna {proc(odl.max()):.3f}"
)
print(f"ubytek trojkatow: {100 * (1 - len(po.faces) / len(przed.faces)):.1f}%")

if a.obraz:
    import vtk

    okno = vtk.vtkRenderWindow()
    okno.SetOffScreenRendering(1)
    okno.SetSize(1200, 600)
    for i, m in enumerate((przed, po)):
        poly = vtk.vtkPolyData()
        pkt = vtk.vtkPoints()
        for v in m.vertices:
            pkt.InsertNextPoint(*v)
        kom = vtk.vtkCellArray()
        for f in m.faces:
            kom.InsertNextCell(3, [int(x) for x in f])
        poly.SetPoints(pkt)
        poly.SetPolys(kom)
        normalne = vtk.vtkPolyDataNormals()
        normalne.SetInputData(poly)
        normalne.SetFeatureAngle(60)
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(normalne.GetOutputPort())
        aktor = vtk.vtkActor()
        aktor.SetMapper(mapper)
        aktor.GetProperty().SetColor(0.78, 0.8, 0.85)
        scena = vtk.vtkRenderer()
        scena.SetViewport(i * 0.5, 0, (i + 1) * 0.5, 1)
        scena.SetBackground(1, 1, 1)
        scena.AddActor(aktor)
        scena.ResetCamera()
        scena.GetActiveCamera().Azimuth(a.azymut)
        scena.GetActiveCamera().Elevation(a.elewacja)
        scena.ResetCamera()
        okno.AddRenderer(scena)
    okno.Render()
    obraz = vtk.vtkWindowToImageFilter()
    obraz.SetInput(okno)
    zapis = vtk.vtkPNGWriter()
    zapis.SetFileName(a.obraz)
    zapis.SetInputConnection(obraz.GetOutputPort())
    zapis.Write()
    print(f"zapisano {a.obraz} (po lewej przed, po prawej po)")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `refinemesh` · danaco-id-0004 · plik `scripts/porownaj-siatki.py`
