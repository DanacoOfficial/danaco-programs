# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: assets/obudowa-parametryczna.py
"""Wzorzec obudowy parametrycznej CadQuery: dno z zaokrąglonymi narożnikami, ścianki, słupki
śrub i pokrywa z luzem. Zmień parametry w słowniku P albo przez argumenty i uruchom przez python-3d."""
import argparse

import cadquery as cq

P = {
    "dlugosc": 80.0, "szerokosc": 50.0, "wysokosc": 25.0,
    "scianka": 2.0, "promien": 4.0,
    "otwor_sruby": 2.8, "slupek": 6.0,
    "luz_pokrywy": 0.3,
}

ap = argparse.ArgumentParser(description=__doc__)
for klucz, wartosc in P.items():
    ap.add_argument(f"--{klucz.replace('_', '-')}", type=float, default=wartosc)
ap.add_argument("--wyjscie", default="obudowa", help="przedrostek plików STEP i STL")
a = ap.parse_args()
p = {k: getattr(a, k) for k in P}

# korpus: bryła pełna pomniejszona o wnękę, krawędzie pionowe zaokrąglone zanim powstanie wnęka
korpus = (cq.Workplane("XY").box(p["dlugosc"], p["szerokosc"], p["wysokosc"], centered=(True, True, False))
          .edges("|Z").fillet(p["promien"]))
wneka = (cq.Workplane("XY").workplane(offset=p["scianka"])
         .rect(p["dlugosc"] - 2 * p["scianka"], p["szerokosc"] - 2 * p["scianka"])
         .extrude(p["wysokosc"]).edges("|Z").fillet(max(p["promien"] - p["scianka"], 0.1)))
korpus = korpus.cut(wneka)

# słupek wnika w ściankę o 0,5 mm: styczność bez nakładania daje krawędź nieróżnorodną i siatkę nieszczelną
zakladka = 0.5
dx = p["dlugosc"] / 2 - p["scianka"] - p["slupek"] / 2 + zakladka
dy = p["szerokosc"] / 2 - p["scianka"] - p["slupek"] / 2 + zakladka
slupki = (cq.Workplane("XY").workplane(offset=p["scianka"])
          .pushPoints([(dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)])
          .circle(p["slupek"] / 2).extrude(p["wysokosc"] - p["scianka"] - 2.0))
slupki = slupki.faces(">Z").workplane().pushPoints([(dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)]).hole(p["otwor_sruby"], 8)
korpus = korpus.union(slupki)

# pokrywa: płyta o wymiarze wnęki pomniejszonym o luz, wpuszczona do korpusu
pokrywa = (cq.Workplane("XY").box(p["dlugosc"], p["szerokosc"], p["scianka"], centered=(True, True, False))
           .edges("|Z").fillet(p["promien"]))
wpust = (cq.Workplane("XY").workplane(offset=p["scianka"])
         .rect(p["dlugosc"] - 2 * p["scianka"] - 2 * p["luz_pokrywy"], p["szerokosc"] - 2 * p["scianka"] - 2 * p["luz_pokrywy"])
         .extrude(1.5))
pokrywa = pokrywa.union(wpust)

cq.exporters.export(korpus, f"{a.wyjscie}-korpus.step")
cq.exporters.export(korpus, f"{a.wyjscie}-korpus.stl")
cq.exporters.export(pokrywa, f"{a.wyjscie}-pokrywa.stl")
print(f"korpus {korpus.val().Volume():.0f} mm3, pokrywa {pokrywa.val().Volume():.0f} mm3")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `assets/obudowa-parametryczna.py`
