# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: assets/gwint-sruba-nakretka.py
"""Śruba z łbem walcowym i nakrętka sześciokątna z prawdziwym gwintem ISO (bd_warehouse.thread.IsoThread), M3–M6.

Wymiary łba i nakrętki wg ISO 4762 i ISO 4032. Gwint zewnętrzny jest łączony z rdzeniem o promieniu mniejszym
o 0,05 mm od promienia dna bruzdy (przy równych promieniach boolean daje bryłę pustą), otwór nakrętki jest mniejszy o tyle samo (przy kompensacji 0 boolean też
daje błąd). Kompensacja druku FDM: --luz przesuwa gwint nakrętki promieniowo na zewnątrz, --luz-sruby gwint śruby do
wewnątrz. Pomiar pasowania: objętość wspólna śruby wkręconej w nakrętkę (powinna być bliska zera)."""
import argparse
import time

import build123d as bd
from bd_warehouse.thread import IsoThread

OD_DOLU = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
NAKLADKA_RDZENIA = 0.05

WYMIARY = {
    # gwint: (skok, średnica łba, wysokość łba, klucz imbusowy, klucz nakrętki, wysokość nakrętki)
    "M3": (0.5, 5.5, 3.0, 2.5, 5.5, 2.4),
    "M4": (0.7, 7.0, 4.0, 3.0, 7.0, 3.2),
    "M5": (0.8, 8.5, 5.0, 4.0, 8.0, 4.7),
    "M6": (1.0, 10.0, 6.0, 5.0, 10.0, 5.2),
}


def zbuduj_srube(gwint, dlugosc, kompensacja, prosty):
    skok, dk, k, klucz_imbusowy, _, _ = WYMIARY[gwint]
    d = float(gwint[1:])
    gwint_zewnetrzny = IsoThread(d, skok, dlugosc, external=True, end_finishes=("fade", "square"),
                                 manufacturing_compensation=kompensacja)
    promien_rdzenia = d / 2 - 0.8 * skok if prosty else gwint_zewnetrzny.min_radius - NAKLADKA_RDZENIA
    rdzen = bd.Cylinder(promien_rdzenia, dlugosc, align=OD_DOLU)
    leb = bd.Pos(0, 0, dlugosc) * bd.Cylinder(dk / 2, k, align=OD_DOLU)
    leb = bd.chamfer(leb.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1], 0.3)
    gniazdo = bd.Pos(0, 0, dlugosc + k * 0.4) * bd.extrude(bd.RegularPolygon(klucz_imbusowy / 3 ** 0.5, 6), k)
    srubka = leb - gniazdo + rdzen
    return srubka if prosty else srubka + gwint_zewnetrzny


def zbuduj_nakretke(gwint, kompensacja, prosty):
    skok, _, _, _, klucz, m = WYMIARY[gwint]
    d = float(gwint[1:])
    promien_otworu = d / 2 + kompensacja if prosty else d / 2 + kompensacja - NAKLADKA_RDZENIA
    korpus = bd.extrude(bd.RegularPolygon(klucz / 3 ** 0.5, 6), m) - bd.Cylinder(promien_otworu, m, align=OD_DOLU)
    if prosty:
        return korpus
    gwint_wewnetrzny = IsoThread(d, skok, m, external=False, end_finishes=("chamfer", "square"),
                                 manufacturing_compensation=kompensacja)
    return korpus + gwint_wewnetrzny


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gwint", default="M4", choices=sorted(WYMIARY))
    ap.add_argument("--dlugosc", type=float, default=16.0, help="długość części gwintowanej śruby, mm")
    ap.add_argument("--luz", type=float, default=0.15, help="kompensacja promieniowa gwintu nakrętki, mm")
    ap.add_argument("--luz-sruby", type=float, default=0.0, help="kompensacja promieniowa gwintu śruby, mm")
    ap.add_argument("--prosty", action="store_true", help="bez gwintu (walec zastępczy)")
    ap.add_argument("--pasowanie", action="store_true", help="zmierz objętość wspólną śruby wkręconej w nakrętkę")
    ap.add_argument("--wyjscie", default="srubka")
    a = ap.parse_args()
    t0 = time.time()
    srubka = zbuduj_srube(a.gwint, a.dlugosc, a.luz_sruby, a.prosty)
    nakretka = zbuduj_nakretke(a.gwint, a.luz, a.prosty)
    for nazwa, bryla in (("srubka", srubka), ("nakretka", nakretka)):
        bd.export_step(bryla, f"{a.wyjscie}-{nazwa}.step")
        bd.export_stl(bryla, f"{a.wyjscie}-{nazwa}.stl", tolerance=0.01, angular_tolerance=0.1)
        print(f"{nazwa}: objetosc {bryla.volume:.1f} mm3, brył {len(bryla.solids())}")
    print(f"czas budowy {time.time() - t0:.1f} s")
    if a.pasowanie and not a.prosty:
        t1 = time.time()
        # gwint jest śrubowy: dopasowanie zależy od fazy, więc nakrętkę przesuwamy o ułamki skoku (8 położeń)
        skok = WYMIARY[a.gwint][0]
        objetosci = []
        for i in range(8):
            wspolna = srubka.intersect(bd.Pos(0, 0, 2.0 + skok * i / 8) * nakretka)
            objetosci.append(sum(b.volume for b in wspolna) if wspolna else 0.0)  # None = brak części wspólnej
        print(f"objetosc wspolna sruby i nakretki: najmniejsza {min(objetosci):.2f}, "
              f"największa {max(objetosci):.2f} mm3 w 8 fazach, bez kolizji {sum(v < 0.01 for v in objetosci)} z 8 "
              f"(czas {time.time() - t1:.1f} s)")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `assets/gwint-sruba-nakretka.py`
