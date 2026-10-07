#!/usr/bin/env python3
"""Kontrast WCAG 2.x dla palety (np. z `colormind --json`): ktore pary kolorow nadaja sie na tekst.
Uzycie: colormind '#6d5ce8' --json | python3 kontrast_palety.py
        python3 kontrast_palety.py '#12112a' '#ffffff' ...
Progi: 4.5 tekst zwykly (AA), 3.0 tekst duzy >= 24 px lub 18,66 px pogrubiony i elementy UI (AA), 7.0 AAA."""
import json, sys, itertools

def lum(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def kontrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

kol = sys.argv[1:] or json.load(sys.stdin)
kol = list(dict.fromkeys(kol + ['#ffffff', '#000000']))
for a, b in sorted(itertools.combinations(kol, 2), key=lambda p: -kontrast(*p)):
    k = kontrast(a, b)
    ocena = 'AAA' if k >= 7 else 'AA tekst' if k >= 4.5 else 'AA duzy/UI' if k >= 3 else 'tylko dekoracja'
    print(f'{a} na {b}: {k:5.2f}  {ocena}')
