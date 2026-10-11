# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/podglad-vtk.py
"""Podgląd siatek 3D do PNG przez VTK bez okna (STL, OBJ, PLY, GLB; kolor wierzchołków i tekstura z GLB są zachowane).
Jeden plik: plansza 2x2 (izometria, front, bok, góra) z wymiarami w podpisie. Kilka plików: rząd widoków izometrycznych
z podpisem (nazwa, trójkąty, szczelność) — do porównania wariantów. Zawsze obejrzyj wynik narzędziem Read."""
import argparse
import os

import numpy as np
import trimesh
import vtk
from vtk.util import numpy_support
from PIL import Image

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("wejscie", nargs="+", help="jedna albo kilka siatek; przyrostek :y (np. model.glb:y) obraca plik z osią Y do góry do osi Z")
p.add_argument("-o", "--wyjscie", required=True, help="plik PNG")
p.add_argument("--rozmiar", default="480x360", help="SZERxWYS jednego widoku")
p.add_argument("--widok", choices=["plansza", "izometria", "front", "bok", "gora"], help="jeden widok zamiast planszy 2x2")
p.add_argument("--azymut", type=float, default=35.0)
p.add_argument("--elewacja", type=float, default=25.0)
p.add_argument("--krawedzie", action="store_true", help="pokaż krawędzie trójkątów (kontrola gęstości siatki)")
a = p.parse_args()
vtk.vtkObject.GlobalWarningDisplayOff()
szer, wys = (int(x) for x in a.rozmiar.split("x"))


def wczytaj(sciezka):
    # przyrostek :y oznacza plik z osią Y do góry (glTF, GLB) — obracamy go do osi Z
    y_do_gory = sciezka.endswith(":y")
    m = trimesh.load(sciezka[:-2] if y_do_gory else sciezka, force="mesh")
    if y_do_gory:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    dane = vtk.vtkPolyData()
    pkt = vtk.vtkPoints()
    pkt.SetData(numpy_support.numpy_to_vtk(np.asarray(m.vertices, dtype=np.float64), deep=True))
    dane.SetPoints(pkt)
    kom = vtk.vtkCellArray()
    f = np.asarray(m.faces, dtype=np.int64)
    kom.ImportLegacyFormat(numpy_support.numpy_to_vtkIdTypeArray(np.hstack([np.full((len(f), 1), 3), f]).ravel()))
    dane.SetPolys(kom)
    try:
        kolor = m.visual.to_color().vertex_colors[:, :3] if m.visual.kind in ("vertex", "texture") else None
    except Exception:
        kolor = None
    if kolor is not None:
        dane.GetPointData().SetScalars(numpy_support.numpy_to_vtk(np.ascontiguousarray(kolor, dtype=np.uint8), deep=True))
    normalne = vtk.vtkPolyDataNormals()
    normalne.SetInputData(dane)
    normalne.SetFeatureAngle(40)
    normalne.SplittingOn()
    normalne.Update()
    return m, normalne.GetOutput(), kolor is not None


def zrob_obraz(dane, ma_kolor, kierunek, gora=(0, 0, 1)):
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(dane)
    mapper.SetScalarVisibility(1 if ma_kolor else 0)
    aktor = vtk.vtkActor()
    aktor.SetMapper(mapper)
    wl = aktor.GetProperty()
    wl.SetColor(0.62, 0.68, 0.78)
    wl.SetAmbient(0.25)
    wl.SetDiffuse(0.75)
    wl.SetSpecular(0.25)
    wl.SetSpecularPower(30)
    if a.krawedzie:
        wl.EdgeVisibilityOn()
        wl.SetEdgeColor(0.1, 0.1, 0.15)
    scena = vtk.vtkRenderer()
    scena.AddActor(aktor)
    scena.SetBackground(0.97, 0.97, 0.96)
    scena.SetBackground2(0.82, 0.84, 0.88)
    scena.GradientBackgroundOn()
    scena.AutomaticLightCreationOff()
    for kier, nat in (((1, 1, 1.4), 0.9), ((-1, -0.6, 0.5), 0.45), ((0, 0.5, -1), 0.25)):
        s = vtk.vtkLight()
        s.SetLightTypeToCameraLight()
        s.SetPosition(*kier)
        s.SetIntensity(nat)
        scena.AddLight(s)
    okno = vtk.vtkRenderWindow()
    okno.SetOffScreenRendering(1)
    okno.SetMultiSamples(8)
    okno.AddRenderer(scena)
    okno.SetSize(szer, wys)
    kam = scena.GetActiveCamera()
    srodek = np.array(dane.GetCenter())
    kam.SetFocalPoint(*srodek)
    kam.SetPosition(*(srodek + np.array(kierunek) * 1000.0))
    kam.SetViewUp(*gora)
    scena.ResetCamera()
    kam.Zoom(1.05)
    okno.Render()
    f = vtk.vtkWindowToImageFilter()
    f.SetInput(okno)
    f.Update()
    w = f.GetOutput()
    tab = numpy_support.vtk_to_numpy(w.GetPointData().GetScalars()).reshape(w.GetDimensions()[1], w.GetDimensions()[0], -1)
    return Image.fromarray(np.flipud(tab[:, :, :3]).copy())


def podpisz(obraz, tekst):
    from PIL import ImageDraw
    d = ImageDraw.Draw(obraz)
    d.rectangle([0, obraz.height - 22, obraz.width, obraz.height], fill=(30, 33, 40))
    d.text((8, obraz.height - 18), tekst, fill=(235, 235, 235))


# kierunek to wektor od obiektu do kamery: front patrzy z -Y, bok z +X, góra z +Z
az, el = np.radians(a.azymut), np.radians(a.elewacja)
WIDOKI = {
    "izometria": ((np.cos(el) * np.sin(az), -np.cos(el) * np.cos(az), np.sin(el)), (0, 0, 1)),
    "front": ((0, -1, 0), (0, 0, 1)),
    "bok": ((1, 0, 0), (0, 0, 1)),
    "gora": ((0, 0, 1), (0, 1, 0)),
}

if len(a.wejscie) == 1:
    m, dane, kolor = wczytaj(a.wejscie[0])
    wym = f"{m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm"
    if a.widok and a.widok != "plansza":
        obraz = zrob_obraz(dane, kolor, *WIDOKI[a.widok])
        podpisz(obraz, f"{os.path.basename(a.wejscie[0]).split(':')[0]}  {a.widok}  {wym}")
    else:
        kafle = []
        for nazwa in ("izometria", "front", "bok", "gora"):
            k = zrob_obraz(dane, kolor, *WIDOKI[nazwa])
            podpisz(k, f"{nazwa}  {wym}")
            kafle.append(k)
        obraz = Image.new("RGB", (2 * szer, 2 * wys))
        for i, k in enumerate(kafle):
            obraz.paste(k, ((i % 2) * szer, (i // 2) * wys))
else:
    kafle = []
    for sciezka in a.wejscie:
        m, dane, kolor = wczytaj(sciezka)
        k = zrob_obraz(dane, kolor, *WIDOKI["izometria"])
        scalona = m.copy()
        scalona.merge_vertices(merge_tex=True, merge_norm=True)
        podpisz(k, f"{os.path.basename(sciezka).split(':')[0][:24]}  tr {len(m.faces)}  szczelna {'tak' if scalona.is_watertight else 'NIE'}")
        kafle.append(k)
    obraz = Image.new("RGB", (len(kafle) * szer, wys))
    for i, k in enumerate(kafle):
        obraz.paste(k, (i * szer, 0))
obraz.save(a.wyjscie)
print(f"zapisano {a.wyjscie} {obraz.width}x{obraz.height}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/podglad-vtk.py`
