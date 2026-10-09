#!/usr/bin/env python3
"""Pomiar drgań kamery w pliku wideo: ruch między kolejnymi klatkami (obrót w stopniach,
przesunięcie w pikselach) z dopasowania punktów ORB + estimateAffinePartial2D.
Użycie: python drgania.py plik.mp4 [plik2.mp4 ...] [--co N]  (N = analizuj co N-tą parę klatek)
Wymaga OpenCV – np. /danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python."""
import sys, math
import cv2, numpy as np

def pomiar(sciezka, co=1, szer=640):
    cap = cv2.VideoCapture(sciezka)
    orb = cv2.ORB_create(1500)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    prev = None; kat = []; prz = []; i = 0
    while True:
        ok, kl = cap.read()
        if not ok: break
        i += 1
        if (i - 1) % co: continue
        g = cv2.cvtColor(kl, cv2.COLOR_BGR2GRAY)
        s = szer / g.shape[1]; g = cv2.resize(g, None, fx=s, fy=s)
        kp, de = orb.detectAndCompute(g, None)
        if prev is not None and de is not None and prev[1] is not None:
            m = bf.match(prev[1], de)
            if len(m) >= 12:
                a = np.float32([prev[0][x.queryIdx].pt for x in m])
                b = np.float32([kp[x.trainIdx].pt for x in m])
                M, _ = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC)
                if M is not None:
                    kat.append(math.degrees(math.atan2(M[1, 0], M[0, 0])))
                    cx, cy = g.shape[1] / 2, g.shape[0] / 2   # przesunięcie środka kadru
                    dx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
                    dy = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
                    prz.append(math.hypot(dx, dy) / s)
        prev = (kp, de)
    if not kat:
        return 0, float('nan'), float('nan'), float('nan'), float('nan')
    k = np.abs(np.array(kat)); p = np.array(prz)
    return len(kat), float(np.sqrt((k**2).mean())), float(k.max()), float(np.sqrt((p**2).mean())), float(p.max())

if __name__ == '__main__':
    arg = sys.argv[1:]; co = 1
    if '--co' in arg:
        j = arg.index('--co'); co = int(arg[j + 1]); del arg[j:j + 2]
    print('plik\tpary\tobrot_rms_st\tobrot_max_st\tprzes_rms_px\tprzes_max_px')
    for f in arg:
        n, kr, km, pr, pm = pomiar(f, co)
        print(f'{f}\t{n}\t{kr:.3f}\t{km:.3f}\t{pr:.2f}\t{pm:.2f}')
