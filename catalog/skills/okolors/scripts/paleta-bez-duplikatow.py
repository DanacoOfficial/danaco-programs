# skill: okolors · danaco-id: danaco-id-0586 · program: okolors · plik: scripts/paleta-bez-duplikatow.py
"""Odrzuca z palety kolory zbyt podobne (ΔE2000) i podaje kontrast WCAG z bielą i czernią.

Kolory przyjmuje w kolejności ważności (okolors -s n): kolor zostaje, jeśli różni się od każdego
zostawionego wcześniej o co najmniej próg ΔE2000 (domyślnie 10 — granica odrębnych kategorii).
Uruchamiaj interpreterem python-kolor (colour-science):
    python-kolor paleta-bez-duplikatow.py [--prog 10] 2399C6 3BA2CC 4B7F8D ...
"""
import argparse

import colour
import numpy as np


def na_rgb(kod):
    kod = kod.lstrip("#")
    if len(kod) != 6:
        raise SystemExit(f"nieprawidłowy kolor: {kod}")
    return np.array([int(kod[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def na_lab(kod):
    return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(na_rgb(kod)))


def luminancja(kod):
    c = na_rgb(kod)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def kontrast(a, b):
    jasny, ciemny = sorted((luminancja(a), luminancja(b)), reverse=True)
    return (jasny + 0.05) / (ciemny + 0.05)


parser = argparse.ArgumentParser()
parser.add_argument("--prog", type=float, default=10.0, help="minimalne ΔE2000 między kolorami")
parser.add_argument("kolory", nargs="+")
args = parser.parse_args()

zostaja = []
for kod in (k.lstrip("#").upper() for k in args.kolory):
    odleglosci = [float(colour.delta_E(na_lab(kod), na_lab(z), method="CIE 2000")) for z in zostaja]
    if odleglosci and min(odleglosci) < args.prog:
        blizszy = zostaja[int(np.argmin(odleglosci))]
        print(f"odrzucony #{kod}: ΔE2000 {min(odleglosci):.1f} od #{blizszy}")
        continue
    zostaja.append(kod)

print("kolor    biel   czerń  tekst")
for kod in zostaja:
    biel, czern = kontrast(kod, "FFFFFF"), kontrast(kod, "000000")
    print(f"#{kod}  {biel:5.2f}  {czern:5.2f}  {'biały' if biel >= czern else 'czarny'}")
print("paleta:", " ".join("#" + k for k in zostaja))
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `okolors` · danaco-id-0586 · plik `scripts/paleta-bez-duplikatow.py`
