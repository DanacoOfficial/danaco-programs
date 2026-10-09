#!/usr/bin/env python3
"""Udział klatek z pustymi (czarnymi) rogami po stabilizacji i największy pusty obszar.
Użycie: python puste-rogi.py plik.mp4 [...]   (OpenCV, np. /danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python)
Róg = kwadrat 2% szerokości kadru; pusty, gdy > 50% jego pikseli ma jasność < 8."""
import sys, cv2, numpy as np
print('plik\tklatki\tklatki_z_pustym_rogiem_%\tmax_puste_%kadru')
for p in sys.argv[1:]:
    c = cv2.VideoCapture(p); n = zle = 0; mx = 0.0
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); h, w = g.shape; r = max(4, w // 50); n += 1
        rogi = [g[:r, :r], g[:r, -r:], g[-r:, :r], g[-r:, -r:]]
        if any((x < 8).mean() > 0.5 for x in rogi): zle += 1
        mx = max(mx, float((g < 3).mean()))
    print(f'{p}\t{n}\t{100*zle/max(n,1):.1f}\t{100*mx:.2f}')
