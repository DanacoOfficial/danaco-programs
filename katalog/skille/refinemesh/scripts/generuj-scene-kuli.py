#!/usr/bin/env python3
# skill: refinemesh
# danaco-id: danaco-id-0004
# program: RefineMesh
# plik: scripts/generuj-scene-kuli.py
"""Generuje syntetyczną serię zdjęć kuli z teksturą proceduralną i model COLMAP w formacie tekstowym.

Wynik w katalogu wyjściowym ma układ, który czyta InterfaceCOLMAP: images/*.png oraz
sparse/{cameras,images,points3D}.txt. Pozycje kamer są dokładne, więc potok OpenMVS
można sprawdzić bez COLMAP i bez zdjęć z aparatu. Uruchomienie: python-3d generuj-scene-kuli.py KATALOG
[liczba_azymutow] [szerokosc] [wysokosc].
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROMIEN_KULI = 1.0
ODLEGLOSC_KAMERY = 2.8
OGNISKOWA_DO_SZEROKOSCI = 0.875
ELEWACJE_STOPNIE = (-15.0, 20.0, 50.0)
LICZBA_PUNKTOW_RZADKICH = 3000
KIERUNEK_SWIATLA = np.array([0.4, -0.5, 0.77])
KIERUNEK_SWIATLA = KIERUNEK_SWIATLA / np.linalg.norm(KIERUNEK_SWIATLA)

generator = np.random.default_rng(17)
CZESTOTLIWOSCI = generator.uniform(2.0, 14.0, (3, 10, 3))
FAZY = generator.uniform(0.0, 2.0 * math.pi, (3, 10))


def tekstura(punkty):
    """Kolor RGB (0..1) powierzchni kuli w punktach (N, 3)."""
    kanaly = []
    for k in range(3):
        suma = np.sin(punkty @ CZESTOTLIWOSCI[k].T + FAZY[k]).sum(axis=1) / math.sqrt(10.0)
        kanaly.append(0.5 + 0.38 * np.tanh(1.4 * suma))
    kolor = np.stack(kanaly, axis=1)
    szachownica = (np.floor(8.0 * punkty).sum(axis=1) % 2.0)[:, None]
    return np.clip(kolor + 0.10 * (szachownica - 0.5), 0.0, 1.0)


def macierz_kamery(srodek):
    """Macierz obrotu świat -> kamera (x w prawo, y w dół, z do przodu) dla kamery patrzącej na początek układu."""
    przod = -srodek / np.linalg.norm(srodek)
    prawo = np.cross(przod, np.array([0.0, 0.0, 1.0]))
    prawo /= np.linalg.norm(prawo)
    dol = np.cross(przod, prawo)
    return np.stack([prawo, dol, przod])


def kwaternion(r):
    """Kwaternion (w, x, y, z) z macierzy obrotu 3x3."""
    slad = np.trace(r)
    if slad > 0.0:
        s = 2.0 * math.sqrt(slad + 1.0)
        return np.array([0.25 * s, (r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s])
    i = int(np.argmax(np.diag(r)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = 2.0 * math.sqrt(1.0 + r[i, i] - r[j, j] - r[k, k])
    q = np.zeros(4)
    q[1 + i] = 0.25 * s
    q[0] = (r[k, j] - r[j, k]) / s
    q[1 + j] = (r[j, i] + r[i, j]) / s
    q[1 + k] = (r[k, i] + r[i, k]) / s
    return q


def renderuj(srodek, r, szerokosc, wysokosc):
    """Obraz uint8 (wysokosc, szerokosc, 3) kuli widzianej z kamery."""
    ogniskowa = OGNISKOWA_DO_SZEROKOSCI * szerokosc
    u, v = np.meshgrid(np.arange(szerokosc) + 0.5, np.arange(wysokosc) + 0.5)
    kierunki_kamery = np.stack(
        [(u - szerokosc / 2.0) / ogniskowa, (v - wysokosc / 2.0) / ogniskowa, np.ones_like(u)], axis=-1
    ).reshape(-1, 3)
    kierunki = kierunki_kamery @ r
    kierunki /= np.linalg.norm(kierunki, axis=1, keepdims=True)
    b = kierunki @ srodek
    wyznacznik = b * b - (srodek @ srodek - PROMIEN_KULI**2)
    trafienie = wyznacznik > 0.0
    t = -b - np.sqrt(np.where(trafienie, wyznacznik, 0.0))
    punkty = srodek + t[:, None] * kierunki
    obraz = np.full((kierunki.shape[0], 3), 0.5)
    kolor = tekstura(punkty[trafienie])
    swiatlo = 0.7 + 0.3 * np.clip(punkty[trafienie] @ KIERUNEK_SWIATLA, 0.0, 1.0)
    obraz[trafienie] = kolor * swiatlo[:, None]
    return (obraz.reshape(wysokosc, szerokosc, 3) * 255.0 + 0.5).astype(np.uint8)


def punkty_rzadkie():
    """Punkty kuli rozmieszczone spiralą Fibonacciego."""
    i = np.arange(LICZBA_PUNKTOW_RZADKICH) + 0.5
    z = 1.0 - 2.0 * i / LICZBA_PUNKTOW_RZADKICH
    promien_xy = np.sqrt(1.0 - z * z)
    kat = math.pi * (1.0 + 5.0**0.5) * i
    return PROMIEN_KULI * np.stack([promien_xy * np.cos(kat), promien_xy * np.sin(kat), z], axis=1)


def main():
    if len(sys.argv) < 2:
        sys.exit("użycie: generuj-scene-kuli.py KATALOG [liczba_azymutow] [szerokosc] [wysokosc]")
    wyjscie = Path(sys.argv[1])
    liczba_azymutow = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    szerokosc = int(sys.argv[3]) if len(sys.argv) > 3 else 480
    wysokosc = int(sys.argv[4]) if len(sys.argv) > 4 else 360
    ogniskowa = OGNISKOWA_DO_SZEROKOSCI * szerokosc
    (wyjscie / "images").mkdir(parents=True, exist_ok=True)
    (wyjscie / "sparse").mkdir(parents=True, exist_ok=True)

    punkty = punkty_rzadkie()
    kolory = (tekstura(punkty) * 255.0 + 0.5).astype(int)
    widziane = [[] for _ in punkty]
    wiersze_obrazow = []
    numer = 0
    for elewacja in ELEWACJE_STOPNIE:
        for k in range(liczba_azymutow):
            azymut = 2.0 * math.pi * k / liczba_azymutow + math.radians(elewacja)
            el = math.radians(elewacja)
            srodek = ODLEGLOSC_KAMERY * np.array(
                [math.cos(el) * math.cos(azymut), math.cos(el) * math.sin(azymut), math.sin(el)]
            )
            r = macierz_kamery(srodek)
            nazwa = f"{numer:03d}.png"
            Image.fromarray(renderuj(srodek, r, szerokosc, wysokosc)).save(wyjscie / "images" / nazwa)
            numer += 1

            q = kwaternion(r)
            t = -r @ srodek
            w_kamerze = (punkty - srodek) @ r.T
            do_kamery = srodek - punkty
            zwrocone = np.einsum("ij,ij->i", punkty, do_kamery) > 0.2 * np.linalg.norm(do_kamery, axis=1)
            px = ogniskowa * w_kamerze[:, 0] / w_kamerze[:, 2] + szerokosc / 2.0
            py = ogniskowa * w_kamerze[:, 1] / w_kamerze[:, 2] + wysokosc / 2.0
            w_kadrze = (px > 2) & (px < szerokosc - 2) & (py > 2) & (py < wysokosc - 2)
            punkty_obrazu = []
            for indeks in np.flatnonzero(zwrocone & w_kadrze):
                widziane[indeks].append((numer, len(punkty_obrazu)))
                punkty_obrazu.append((px[indeks], py[indeks], indeks + 1))
            wiersze_obrazow.append((numer, q, t, nazwa, punkty_obrazu))

    with open(wyjscie / "sparse" / "cameras.txt", "w") as plik:
        plik.write("# CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]\n")
        plik.write(f"1 PINHOLE {szerokosc} {wysokosc} {ogniskowa} {ogniskowa} {szerokosc / 2.0} {wysokosc / 2.0}\n")
    with open(wyjscie / "sparse" / "images.txt", "w") as plik:
        plik.write("# IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME\n# POINTS2D[] as (X, Y, POINT3D_ID)\n")
        for numer_obrazu, q, t, nazwa, punkty_obrazu in wiersze_obrazow:
            plik.write(f"{numer_obrazu} " + " ".join(f"{x:.9f}" for x in (*q, *t)) + f" 1 {nazwa}\n")
            plik.write(" ".join(f"{x:.4f} {y:.4f} {i}" for x, y, i in punkty_obrazu) + "\n")
    with open(wyjscie / "sparse" / "points3D.txt", "w") as plik:
        plik.write("# POINT3D_ID, X, Y, Z, R, G, B, ERROR, TRACK[] as (IMAGE_ID, POINT2D_IDX)\n")
        for indeks, slad in enumerate(widziane):
            if len(slad) < 2:
                continue
            x, y, z = punkty[indeks]
            r_, g_, b_ = kolory[indeks]
            plik.write(f"{indeks + 1} {x:.6f} {y:.6f} {z:.6f} {r_} {g_} {b_} 0.5 " + " ".join(f"{a} {b}" for a, b in slad) + "\n")
    print(f"obrazy: {numer}, rozmiar: {szerokosc}x{wysokosc}, punkty rzadkie: {sum(len(s) >= 2 for s in widziane)}")


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `refinemesh` · danaco-id-0004 · plik `scripts/generuj-scene-kuli.py`
