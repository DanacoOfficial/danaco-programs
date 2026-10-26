#!/usr/bin/env python3
# skill: gyroflow
# danaco-id: danaco-id-1138
# program: gyroflow
# plik: scripts/puste-rogi.py
"""Udział klatek z pustymi (czarnymi) rogami po stabilizacji i największy pusty obszar kadru.

Użycie: puste-rogi.py PLIK.mp4 [...]
Róg to kwadrat 2% szerokości kadru; jest pusty, gdy ponad połowa jego pikseli ma jasność < 8.
Uruchamiaj interpreterem z OpenCV: /danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python.
"""
import sys

import cv2

PROG_CZERNI_ROGU = 8
PROG_CZERNI_KADRU = 3


def ocena(sciezka):
    cap = cv2.VideoCapture(sciezka)
    klatki = zle = 0
    najwiecej = 0.0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        h, w = g.shape
        r = max(4, w // 50)
        klatki += 1
        rogi = [g[:r, :r], g[:r, -r:], g[-r:, :r], g[-r:, -r:]]
        if any((x < PROG_CZERNI_ROGU).mean() > 0.5 for x in rogi):
            zle += 1
        najwiecej = max(najwiecej, float((g < PROG_CZERNI_KADRU).mean()))
    return klatki, 100 * zle / max(klatki, 1), 100 * najwiecej


if __name__ == "__main__":
    print("plik\tklatki\tklatki_z_pustym_rogiem_%\tmax_puste_%kadru")
    for plik in sys.argv[1:]:
        n, proc, mx = ocena(plik)
        print(f"{plik}\t{n}\t{proc:.1f}\t{mx:.2f}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gyroflow` · danaco-id-1138 · plik `scripts/puste-rogi.py`
