# skill: python-kolor · danaco-id: danaco-id-0601 · program: python-kolor · plik: scripts/kontrola-palety.py
"""Kontrola palety: OKLCH każdego koloru, kontrast WCAG 2 z bielą i czernią oraz pary zbyt podobne.
Progi ΔE2000: poniżej 3 praktycznie ten sam kolor, poniżej 10 za blisko na odrębne kategorie
(wykres, statusy). WCAG: co najmniej 4,5 tekst zwykły, 3 tekst duży i elementy graficzne.
Uruchamiaj interpreterem python-kolor:  python-kolor kontrola-palety.py 2399C6 '#7c5cff' ...
"""
import itertools
import sys

import colour
import numpy as np


def na_rgb(kod):
    kod = kod.lstrip("#")
    return np.array([int(kod[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def na_lab(kod):
    return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(na_rgb(kod)))


def na_oklch(kod):
    return colour.models.Oklab_to_Oklch(colour.XYZ_to_Oklab(colour.sRGB_to_XYZ(na_rgb(kod))))


def luminancja(kod):
    c = na_rgb(kod)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def kontrast(a, b):
    jasny, ciemny = sorted((luminancja(a), luminancja(b)), reverse=True)
    return (jasny + 0.05) / (ciemny + 0.05)


kolory = [k.lstrip("#").upper() for k in sys.argv[1:]]
if not kolory:
    raise SystemExit("podaj kolory HEX")
print("kolor    OKLCH(L C h)          biel   czerń  tekst")
for kod in kolory:
    l, c, h = na_oklch(kod)
    biel, czern = kontrast(kod, "FFFFFF"), kontrast(kod, "000000")
    print(f"#{kod}  {l:.3f} {c:.3f} {h:6.1f}   {biel:5.2f}  {czern:5.2f}  {'biały' if biel >= czern else 'czarny'}")
print("pary o ΔE2000 < 10:")
zle = 0
for a, b in itertools.combinations(kolory, 2):
    roznica = float(colour.delta_E(na_lab(a), na_lab(b), method="CIE 2000"))
    if roznica < 10:
        zle += 1
        uwaga = "  (praktycznie ten sam kolor)" if roznica < 3 else ""
        print(f"  #{a} – #{b}: ΔE2000 = {roznica:.1f}{uwaga}")
print("  brak" if not zle else f"  razem {zle}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-kolor` · danaco-id-0601 · plik `scripts/kontrola-palety.py`
