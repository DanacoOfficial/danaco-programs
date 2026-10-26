# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: assets/wspornik-build123d.py
"""Wspornik kątowy w build123d: podstawa z dwoma owalnymi otworami (regulacja położenia), ścianka pionowa z pogłębionymi
otworami pod wkręty M4, żebro usztywniające i zaokrąglone zagięcie. Podstawa leży na stole, ścianka stoi przy y = 0. Parametry w słowniku P albo z wiersza poleceń.
Eksport: STEP, STL i rzut z góry do DXF. Uruchamiaj przez python-3d."""
import argparse

import build123d as bd

P = {
    "szerokosc": 50.0, "podstawa": 45.0, "wysokosc": 35.0, "grubosc": 4.0,
    "promien_zagiecia": 5.0, "otwor": 4.5, "glowka": 8.4, "glebokosc_glowki": 2.0,
    "owal_dlugosc": 14.0, "zebro_grubosc": 3.0,
}
ap = argparse.ArgumentParser(description=__doc__)
for klucz, wartosc in P.items():
    ap.add_argument(f"--{klucz.replace('_', '-')}", type=float, default=wartosc)
ap.add_argument("--wyjscie", default="wspornik", help="przedrostek plików wynikowych")
a = ap.parse_args()
p = {k: getattr(a, k) for k in P}
s, g = p["szerokosc"], p["grubosc"]

nakladanie = 0.5  # żebro wnika w podstawę i ściankę, bo styczność bez nakładania daje siatkę nieszczelną
with bd.BuildPart() as wspornik:
    # profil L w płaszczyźnie YZ wyciągnięty na szerokość; wewnętrzne zagięcie zaokrąglone na szkicu
    with bd.BuildSketch(bd.Plane.YZ) as profil:
        bd.Polygon((0, 0), (p["podstawa"], 0), (p["podstawa"], g), (g, g), (g, p["wysokosc"]), (0, p["wysokosc"]), align=None)
        bd.fillet(profil.vertices().filter_by_position(bd.Axis.Y, g - 0.01, g + 0.01).filter_by_position(bd.Axis.Z, g - 0.01, g + 0.01),
                  radius=p["promien_zagiecia"])
    bd.extrude(amount=p["szerokosc"] / 2, both=True)
    with bd.BuildSketch(bd.Plane.YZ) as zebro:
        bd.Polygon((g - nakladanie, g - nakladanie), (p["podstawa"] - 10, g - nakladanie), (g - nakladanie, p["wysokosc"] - 8), align=None)
    bd.extrude(amount=p["zebro_grubosc"] / 2, both=True)
    # owalne otwory w podstawie
    with bd.BuildSketch(bd.Plane.XY.offset(g)) as owale:
        with bd.Locations((-s / 4, p["podstawa"] / 2 + 6), (s / 4, p["podstawa"] / 2 + 6)):
            bd.SlotOverall(p["owal_dlugosc"], p["otwor"], rotation=90)
    bd.extrude(amount=-g, mode=bd.Mode.SUBTRACT)
    # otwory przelotowe w ściance i pogłębienia od strony zewnętrznej (y = 0)
    with bd.BuildSketch(bd.Plane.XZ.offset(-g)) as przelotowe:
        with bd.Locations((-s / 4, p["wysokosc"] - 10), (s / 4, p["wysokosc"] - 10)):
            bd.Circle(p["otwor"] / 2)
    bd.extrude(amount=g, mode=bd.Mode.SUBTRACT)
    with bd.BuildSketch(bd.Plane.XZ) as pogleb:
        with bd.Locations((-s / 4, p["wysokosc"] - 10), (s / 4, p["wysokosc"] - 10)):
            bd.Circle(p["glowka"] / 2)
    bd.extrude(amount=-p["glebokosc_glowki"], mode=bd.Mode.SUBTRACT)

czesc = wspornik.part
bd.export_step(czesc, f"{a.wyjscie}.step")
bd.export_stl(czesc, f"{a.wyjscie}.stl", tolerance=0.02, angular_tolerance=0.1)
widoczne, _ = czesc.project_to_viewport((0, 0, 100))
dxf = bd.ExportDXF(unit=bd.Unit.MM)
dxf.add_layer("kontur", line_type=bd.LineType.CONTINUOUS)
dxf.add_shape(widoczne, layer="kontur")
dxf.write(f"{a.wyjscie}.dxf")
bb = czesc.bounding_box()
print(f"wspornik {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, objetosc {czesc.volume:.0f} mm3, brył {len(czesc.solids())}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `assets/wspornik-build123d.py`
