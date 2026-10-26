# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/pomiar-bryly.py
"""Pomiar bryły STEP (dokładny B-rep) albo siatki: objętość, pole powierzchni, wymiary, środek masy, liczba brył,
poprawność topologii i masa dla wybranej gęstości. Wynik do porównania z założeniami koncepcji."""
import argparse

import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("wejscie", help="plik STEP albo siatka STL, OBJ, PLY, GLB (mm)")
p.add_argument("--gestosc", type=float, default=1.24, help="gęstość w g/cm3 (PLA 1,24; PETG 1,27; ABS 1,04; aluminium 2,70; stal 7,85)")
a = p.parse_args()

if a.wejscie.lower().endswith((".step", ".stp")):
    import cadquery as cq
    sztuka = cq.importers.importStep(a.wejscie)
    bryly = sztuka.solids().vals()
    razem = sztuka.val()
    bb = razem.BoundingBox()
    objetosc = sum(b.Volume() for b in bryly)
    pole = sum(b.Area() for b in bryly)
    srodek = razem.Center()
    print(f"zrodlo STEP: brył {len(bryly)}, poprawna topologia {all(b.isValid() for b in bryly)}")
    print(f"wymiary {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
    print(f"srodek masy {srodek.x:.2f} {srodek.y:.2f} {srodek.z:.2f}")
else:
    import trimesh
    m = trimesh.load(a.wejscie, force="mesh")
    objetosc, pole = float(m.volume), float(m.area)
    print(f"zrodlo siatka: czesci {len(m.split(only_watertight=False))}, szczelna {m.is_watertight}")
    print(f"wymiary {m.extents[0]:.2f} x {m.extents[1]:.2f} x {m.extents[2]:.2f} mm")
    print(f"srodek masy {m.center_mass[0]:.2f} {m.center_mass[1]:.2f} {m.center_mass[2]:.2f}")
print(f"objetosc {objetosc:.1f} mm3 ({objetosc / 1000:.2f} cm3), powierzchnia {pole:.1f} mm2")
print(f"masa przy {a.gestosc} g/cm3: {objetosc / 1000 * a.gestosc:.1f} g (pelna bryla; wydruk z wypelnieniem 15-25% wazy ok. polowe)")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/pomiar-bryly.py`
