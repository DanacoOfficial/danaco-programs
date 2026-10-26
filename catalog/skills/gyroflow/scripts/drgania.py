#!/usr/bin/env python3
# skill: gyroflow
# danaco-id: danaco-id-1138
# program: gyroflow
# plik: scripts/drgania.py
"""Pomiar drgań kamery: obrót (stopnie) i przesunięcie środka kadru (px) między kolejnymi klatkami.

Użycie: drgania.py PLIK.mp4 [PLIK2.mp4 ...] [--co N]   (N = co N-ta para klatek)
Dopasowanie punktów ORB i estimateAffinePartial2D; wymaga tekstury w kadrze (gładki obraz daje nan).
Uruchamiaj interpreterem z OpenCV: /danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python.
"""
import argparse
import math

import cv2
import numpy as np

SZEROKOSC_ANALIZY = 640
MIN_DOPASOWAN = 12


def pomiar(sciezka, co):
    cap = cv2.VideoCapture(sciezka)
    orb = cv2.ORB_create(1500)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    poprzednia, katy, przesuniecia, i = None, [], [], 0
    while True:
        ok, klatka = cap.read()
        if not ok:
            break
        i += 1
        if (i - 1) % co:
            continue
        szara = cv2.cvtColor(klatka, cv2.COLOR_BGR2GRAY)
        s = SZEROKOSC_ANALIZY / szara.shape[1]
        szara = cv2.resize(szara, None, fx=s, fy=s)
        kp, de = orb.detectAndCompute(szara, None)
        if poprzednia is not None and de is not None and poprzednia[1] is not None:
            m = bf.match(poprzednia[1], de)
            if len(m) >= MIN_DOPASOWAN:
                a = np.float32([poprzednia[0][x.queryIdx].pt for x in m])
                b = np.float32([kp[x.trainIdx].pt for x in m])
                macierz, _ = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC)
                if macierz is not None:
                    katy.append(math.degrees(math.atan2(macierz[1, 0], macierz[0, 0])))
                    cx, cy = szara.shape[1] / 2, szara.shape[0] / 2
                    dx = macierz[0, 0] * cx + macierz[0, 1] * cy + macierz[0, 2] - cx
                    dy = macierz[1, 0] * cx + macierz[1, 1] * cy + macierz[1, 2] - cy
                    przesuniecia.append(math.hypot(dx, dy) / s)
        poprzednia = (kp, de)
    if not katy:
        return 0, float("nan"), float("nan"), float("nan"), float("nan")
    k, p = np.abs(np.array(katy)), np.array(przesuniecia)
    return (len(katy), float(np.sqrt((k ** 2).mean())), float(k.max()),
            float(np.sqrt((p ** 2).mean())), float(p.max()))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("pliki", nargs="+")
    p.add_argument("--co", type=int, default=1)
    a = p.parse_args()
    print("plik\tpary\tobrot_rms_st\tobrot_max_st\tprzes_rms_px\tprzes_max_px")
    for f in a.pliki:
        n, kr, km, pr, pm = pomiar(f, a.co)
        print(f"{f}\t{n}\t{kr:.3f}\t{km:.3f}\t{pr:.2f}\t{pm:.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gyroflow` · danaco-id-1138 · plik `scripts/drgania.py`
