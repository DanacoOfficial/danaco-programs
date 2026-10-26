# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: assets/probnik-pasowan.py
"""Próbnik pasowań pod druk FDM: płytka z otworami o rosnącym luzie i komplet kołków o średnicy nominalnej.
Wydrukuj, sprawdź który otwór daje pasowanie wciskane, przesuwne i luźne na Twojej drukarce i filamencie,
a wynik wpisz jako luz w parametrach części. Zapisuje STEP i STL płytki oraz kołków."""
import argparse

import cadquery as cq

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--srednica", type=float, default=8.0, help="średnica nominalna kołka w mm")
ap.add_argument("--luzy", default="0.0,0.1,0.2,0.3,0.4,0.5", help="luzy na średnicy dla kolejnych otworów, mm")
ap.add_argument("--wyjscie", default="probnik", help="przedrostek plików")
a = ap.parse_args()
luzy = [float(x) for x in a.luzy.split(",")]

rozstaw = a.srednica + 6.0
plyta = cq.Workplane("XY").box(rozstaw * len(luzy) + 4, a.srednica + 10, 4, centered=(False, True, False)).edges("|Z").fillet(2)
punkty = [(2 + rozstaw / 2 + i * rozstaw, 0) for i in range(len(luzy))]
for (x, y), luz in zip(punkty, luzy):
    plyta = plyta.cut(cq.Workplane("XY").center(x, y).circle((a.srednica + luz) / 2).extrude(4))
# luz zapisany obok otworu rowkiem o liczbie nacięć: jedno nacięcie na każdą 0,1 mm
for (x, y), luz in zip(punkty, luzy):
    for k in range(round(luz * 10)):
        plyta = plyta.cut(cq.Workplane("XY").box(0.8, 1.6, 1.0, centered=(True, True, False)).translate((x - 1.2 * (round(luz * 10) - 1) / 2 + 1.2 * k, a.srednica / 2 + 3.0, 3.0)))
kolki = cq.Workplane("XY").pushPoints([(i * (a.srednica + 3), 0) for i in range(3)]).circle(a.srednica / 2).extrude(12)
cq.exporters.export(plyta, f"{a.wyjscie}-plytka.step")
cq.exporters.export(plyta, f"{a.wyjscie}-plytka.stl", tolerance=0.01, angularTolerance=0.05)
cq.exporters.export(kolki, f"{a.wyjscie}-kolki.stl", tolerance=0.01, angularTolerance=0.05)
print(f"plytka {len(luzy)} otworow, srednice {', '.join(f'{a.srednica + l:.2f}' for l in luzy)} mm; 3 kolki o srednicy {a.srednica} mm")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `assets/probnik-pasowan.py`
