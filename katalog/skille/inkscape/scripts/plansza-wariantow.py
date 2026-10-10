#!/usr/bin/env python3
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/plansza-wariantow.py
"""Plansza porównawcza wariantów znaku (128, 64, 32 i 16 px na tle ciemnym i jasnym) z pomiarem najcieńszej kreski po zmniejszeniu do 16 px.

Użycie: python-ocena plansza-wariantow.py PLANSZA.png WARIANT1.svg WARIANT2.svg … [--min-kreska 1.5]
Każdy wariant to SVG ze znakiem (tło własne albo przezroczyste). Wynik TSV: wariant, kreska_16 (najcieńszy element po
zmniejszeniu do 16 px, w px), werdykt; plansza ma 16 px powiększone 4 razy bez wygładzania. Zgodność sylwetki (iou_16), kontrast
i liczbę elementów mierzy osobno `test-znaku.py` z paczki `python-ocena` — uruchom go na tych samych plikach.
Próg: kreska_16 co najmniej 1,5 px (poniżej znak zamienia się w szarą plamę).
Kod wyjścia: 0 wszystkie warianty zaliczone, 1 któryś odpada, 2 błąd użycia. Uruchamiaj przez `python-ocena` (środowisko z PIL i skimage).
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage.morphology import skeletonize

TLA = {"ciemne": (14, 17, 26, 255), "jasne": (244, 241, 234, 255)}


def renderuj(svg, szerokosc, katalog):
    wyjscie = f"{katalog}/r{szerokosc}-{abs(hash(svg))}.png"
    przebieg = subprocess.run(["resvg", "-w", str(szerokosc), svg, wyjscie], capture_output=True, text=True)
    if przebieg.returncode != 0:
        sys.exit(f"resvg {svg}: {przebieg.stderr[-300:]}")
    return Image.open(wyjscie).convert("RGBA")


def kreska_w_16(svg, katalog):
    """Najcieńszy element znaku po zmniejszeniu do 16 px: 5. percentyl grubości wzdłuż szkieletu (końce kresek pomijane)."""
    obraz = renderuj(svg, 512, katalog)
    alfa = np.asarray(obraz)[..., 3] > 128
    if alfa.mean() > 0.97:
        t = np.asarray(obraz.convert("RGB")).astype(int)
        alfa = np.abs(t - t[0, 0]).sum(axis=2) > 60
    odleglosc = ndimage.distance_transform_edt(alfa)
    szkielet = skeletonize(alfa)
    grubosci = 2 * odleglosc[szkielet]
    if grubosci.size == 0:
        return 0.0
    return float(np.percentile(grubosci, 5)) * 16 / 512


def plansza(sciezki, wyjscie, katalog):
    """Każdy wariant w osobnej kolumnie: 128, 64 i 32 px w skali 1:1 oraz 16 px powiększone 4 razy, na tle ciemnym i jasnym."""
    odstep, podpis, wysokosc_rzedu = 10, 22, 148
    szerokosc_kolumny = 128 + 64 + 32 + 64 + 5 * odstep
    uklad = Image.new("RGBA", (len(sciezki) * (szerokosc_kolumny + odstep) + odstep, podpis + 2 * (wysokosc_rzedu + odstep)),
                      (30, 30, 36, 255))
    rys = ImageDraw.Draw(uklad)
    x0 = odstep
    for svg in sciezki:
        rys.text((x0, 6), os.path.basename(svg), fill=(230, 230, 230, 255))
        for rzad, tlo in enumerate(TLA.values()):
            pole = Image.new("RGBA", (szerokosc_kolumny, wysokosc_rzedu), tlo)
            x = odstep
            for r in (128, 64, 32, 16):
                kafel = renderuj(svg, r, katalog)
                if r == 16:
                    kafel = kafel.resize((64, 64), Image.NEAREST)
                pole.alpha_composite(kafel, (x, odstep))
                x += kafel.width + odstep
            uklad.alpha_composite(pole, (x0, podpis + rzad * (wysokosc_rzedu + odstep)))
        x0 += szerokosc_kolumny + odstep
    uklad.convert("RGB").save(wyjscie)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("plansza")
    p.add_argument("warianty", nargs="+")
    p.add_argument("--min-kreska", type=float, default=1.5)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
        plansza(a.warianty, a.plansza, katalog)
        print("wariant\tkreska_16\twerdykt")
        odpada = 0
        for svg in a.warianty:
            k = kreska_w_16(svg, katalog)
            werdykt = "zalicza" if k >= a.min_kreska else "za cienki"
            odpada += werdykt != "zalicza"
            print(f"{os.path.basename(svg)}\t{k:.2f}\t{werdykt}")
    print(f"plansza: {a.plansza}")
    return 1 if odpada else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
