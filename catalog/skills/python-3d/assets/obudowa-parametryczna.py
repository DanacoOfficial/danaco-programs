# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: assets/obudowa-parametryczna.py
"""Obudowa płytki elektronicznej w CadQuery: wymiary wynikają z płytki (długość, szerokość, rozstaw otworów),
a nie z domysłu. Korpus ma podstawki pod płytkę z kołkami ustalającymi, dwa słupki pod wkręty pokrywy,
opcjonalne wycięcie na złącze i szczeliny wentylacyjne; pokrywa ma zakładkę z luzem i otwory przelotowe
z pogłębieniem. Eksport: korpus i pokrywa jako STEP i STL. Uruchamiaj przez python-3d."""
import argparse

import cadquery as cq

PARAMETRY = {
    "plytka_dl": 70.0, "plytka_szer": 45.0, "plytka_grub": 1.6,
    "otwor_plytki_wciecie": 3.5, "otwor_plytki_srednica": 3.0,
    "podstawka_wys": 5.0, "nad_plytka": 12.0,
    "scianka": 2.4, "promien": 3.0, "luz_plytki": 1.0,
    "wkret_otwor": 2.8, "wkret_przelotowy": 3.4, "wkret_glowka": 6.2, "slupek": 7.0,
    "luz_pokrywy": 0.3, "pokrywa_grub": 2.4, "zakladka": 1.6,
    "wyciecie_szer": 0.0, "wyciecie_wys": 7.0, "wyciecie_przesuniecie": 0.0,
    "wentylacja": 0.0,
}

ap = argparse.ArgumentParser(description=__doc__)
for klucz, wartosc in PARAMETRY.items():
    ap.add_argument(f"--{klucz.replace('_', '-')}", type=float, default=wartosc)
ap.add_argument("--wyjscie", default="obudowa", help="przedrostek plików wynikowych")
a = ap.parse_args()
p = {k: getattr(a, k) for k in PARAMETRY}

nakladanie = 0.5  # słupki i podstawki wnikają w ściankę i dno, bo styczność bez nakładania daje siatkę nieszczelną
dl_wew = p["plytka_dl"] + 2 * p["luz_plytki"] + 2 * p["slupek"]
szer_wew = p["plytka_szer"] + 2 * p["luz_plytki"]
wys_wew = p["podstawka_wys"] + p["plytka_grub"] + p["nad_plytka"]
dl, szer, wys = dl_wew + 2 * p["scianka"], szer_wew + 2 * p["scianka"], wys_wew + p["scianka"]

# krawędzie zaokrąglamy na pełnej bryle, zanim powstanie wnęka
korpus = cq.Workplane("XY").box(dl, szer, wys, centered=(True, True, False)).edges("|Z").fillet(p["promien"])
wneka = (cq.Workplane("XY").workplane(offset=p["scianka"]).rect(dl_wew, szer_wew).extrude(wys)
         .edges("|Z").fillet(max(p["promien"] - p["scianka"], 0.2)))
korpus = korpus.cut(wneka)

# podstawki pod płytkę z kołkami ustalającymi (średnica kołka mniejsza od otworu płytki o 0,4 mm)
wc = p["otwor_plytki_wciecie"]
punkty_plytki = [(sx * (p["plytka_dl"] / 2 - wc), sy * (p["plytka_szer"] / 2 - wc)) for sx in (1, -1) for sy in (1, -1)]
podstawki = (cq.Workplane("XY").workplane(offset=p["scianka"] - nakladanie).pushPoints(punkty_plytki)
             .circle(3.0).extrude(p["podstawka_wys"] + nakladanie))
kolki = (cq.Workplane("XY").workplane(offset=p["scianka"] + p["podstawka_wys"] - nakladanie).pushPoints(punkty_plytki)
         .circle((p["otwor_plytki_srednica"] - 0.4) / 2).extrude(p["plytka_grub"] + 1.0 + nakladanie))
korpus = korpus.union(podstawki).union(kolki)

# słupki pod wkręty pokrywy przy krótkich ściankach, poza obrysem płytki
x_slupka = dl_wew / 2 - p["slupek"] / 2 + nakladanie
punkty_slupkow = [(x_slupka, 0), (-x_slupka, 0)]
slupki = (cq.Workplane("XY").workplane(offset=p["scianka"] - nakladanie).pushPoints(punkty_slupkow)
          .circle(p["slupek"] / 2).extrude(wys_wew + nakladanie))
slupki = slupki.faces(">Z").workplane().pushPoints([(x, 0) for x in (x_slupka, -x_slupka)]).hole(p["wkret_otwor"], 10)
korpus = korpus.union(slupki)

# wycięcie na złącze w długiej ściance, nad płytką
if p["wyciecie_szer"] > 0:
    z0 = p["scianka"] + p["podstawka_wys"] + p["plytka_grub"]
    wyciecie = (cq.Workplane("XY").box(p["wyciecie_szer"], p["scianka"] * 3, p["wyciecie_wys"], centered=(True, True, False))
                .translate((p["wyciecie_przesuniecie"], szer / 2, z0)))
    korpus = korpus.cut(wyciecie)

# pokrywa leży płytą na stole, zakładka do góry; po montażu płyta (z=0) jest stroną zewnętrzną z pogłębieniem pod łeb wkrętu
pokrywa = cq.Workplane("XY").box(dl, szer, p["pokrywa_grub"], centered=(True, True, False)).edges("|Z").fillet(p["promien"])
luz = p["luz_pokrywy"]
zakladka = (cq.Workplane("XY").workplane(offset=p["pokrywa_grub"] - nakladanie)
            .rect(dl_wew - 2 * luz, szer_wew - 2 * luz).extrude(p["zakladka"] + nakladanie))
for xs in (x_slupka, -x_slupka):
    zakladka = zakladka.cut(cq.Workplane("XY").workplane(offset=p["pokrywa_grub"] - nakladanie).center(xs, 0)
                            .circle(p["slupek"] / 2 + luz).extrude(p["zakladka"] + nakladanie + 1))
pokrywa = pokrywa.union(zakladka)
otwory_pokrywy = cq.Workplane("XY").workplane(offset=p["pokrywa_grub"]).pushPoints(punkty_slupkow).circle(p["wkret_przelotowy"] / 2).extrude(-p["pokrywa_grub"])
pogleb = cq.Workplane("XY").pushPoints(punkty_slupkow).circle(p["wkret_glowka"] / 2).extrude(1.2)
pokrywa = pokrywa.cut(otwory_pokrywy).cut(pogleb)
if p["wentylacja"] > 0:
    ile = int(p["wentylacja"])
    szczeliny = (cq.Workplane("XY").pushPoints([(0, (i - (ile - 1) / 2) * 5.0) for i in range(ile)])
                 .rect(min(dl_wew - 4 * p["slupek"], 30.0), 1.6).extrude(p["pokrywa_grub"]))
    pokrywa = pokrywa.cut(szczeliny)

for nazwa, bryla in (("korpus", korpus), ("pokrywa", pokrywa)):
    cq.exporters.export(bryla, f"{a.wyjscie}-{nazwa}.step")
    cq.exporters.export(bryla, f"{a.wyjscie}-{nazwa}.stl", tolerance=0.02, angularTolerance=0.1)
print(f"obrys {dl:.1f} x {szer:.1f} x {wys:.1f} mm; korpus {korpus.val().Volume():.0f} mm3, pokrywa {pokrywa.val().Volume():.0f} mm3")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `assets/obudowa-parametryczna.py`
