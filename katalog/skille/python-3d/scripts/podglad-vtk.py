# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/podglad-vtk.py
import argparse

import trimesh
import vtk

p = argparse.ArgumentParser(description="Podgląd siatki 3D do PNG przez VTK bez okna.")
p.add_argument("wejscie", help="siatka STL, OBJ, PLY albo GLB")
p.add_argument("wyjscie", help="plik PNG")
p.add_argument("--rozmiar", default="640x480", help="SZERxWYS")
p.add_argument("--azymut", type=float, default=30.0)
p.add_argument("--elewacja", type=float, default=25.0)
a = p.parse_args()
szer, wys = (int(x) for x in a.rozmiar.split("x"))

trimesh.load(a.wejscie, force="mesh").export("_podglad.stl")
czytnik = vtk.vtkSTLReader()
czytnik.SetFileName("_podglad.stl")
mapper = vtk.vtkPolyDataMapper()
mapper.SetInputConnection(czytnik.GetOutputPort())
aktor = vtk.vtkActor()
aktor.SetMapper(mapper)
aktor.GetProperty().SetColor(0.75, 0.78, 0.85)
scena = vtk.vtkRenderer()
scena.AddActor(aktor)
scena.SetBackground(1, 1, 1)
okno = vtk.vtkRenderWindow()
okno.SetOffScreenRendering(1)
okno.AddRenderer(scena)
okno.SetSize(szer, wys)
scena.ResetCamera()
scena.GetActiveCamera().Azimuth(a.azymut)
scena.GetActiveCamera().Elevation(a.elewacja)
scena.ResetCamera()
okno.Render()
obraz = vtk.vtkWindowToImageFilter()
obraz.SetInput(okno)
zapis = vtk.vtkPNGWriter()
zapis.SetFileName(a.wyjscie)
zapis.SetInputConnection(obraz.GetOutputPort())
zapis.Write()
print(f"zapisano {a.wyjscie} {szer}x{wys} ({okno.GetClassName()})")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/podglad-vtk.py`
