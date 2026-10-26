#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/test-znaku.py
"""Test znaku (sygnetu) w małych rozmiarach: zgodność sylwetki w 16 i 32 px z wzorcem 128 px (IoU), liczba kolorów, kontrast brzegu znaku z tłem, liczba elementów.

Użycie: python-ocena test-znaku.py ZNAK.svg|ZNAK.png [ZNAK2 …] [--tlo "#ffffff"]
SVG jest renderowany przez resvg do 512 px na przezroczystym tle; PNG z kanałem alfa bywa wejściem wprost, PNG bez alfa
traktuje piksel narożnika jako tło. Wynik TSV: zajetosc, iou_16, iou_32, kolory, kontrast, elementy, zgubione_32, werdykt.
Progi: references/progi.md. Kod wyjścia: 0 wszystkie znaki zaliczone, 1 któryś odpada, 2 błąd.
"""
import os
import subprocess
import sys
import tempfile

import colour
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.metrics import structural_similarity

ROZMIAR = 512
PROGI = {"iou_16": 0.80, "kontrast": 3.0, "elementy": 6, "zgubione_32": 0, "kolory": 4}


def wczytaj(sciezka, tlo):
    if sciezka.lower().endswith(".svg"):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
            plik = f"{katalog}/z.png"
            przebieg = subprocess.run(["resvg", "-w", str(ROZMIAR), "--sans-serif-family", "Noto Sans", sciezka, plik],
                                      capture_output=True, text=True)
            if przebieg.returncode != 0:
                sys.exit(f"resvg: {przebieg.stderr[-300:]}")
            obraz = Image.open(plik).convert("RGBA")
    else:
        obraz = Image.open(sciezka).convert("RGBA")
    obraz = obraz.resize((ROZMIAR, int(obraz.height * ROZMIAR / obraz.width)), Image.LANCZOS)
    a = np.asarray(obraz).astype(float)
    if a[..., 3].min() < 250:
        maska = a[..., 3] / 255.0
        kolor_tla = np.array(tlo, dtype=float)
        rgb = a[..., :3] * maska[..., None] + kolor_tla * (1 - maska[..., None])
    else:
        rgb = a[..., :3]
        kolor_tla = np.median(np.concatenate([rgb[:4, :4].reshape(-1, 3), rgb[-4:, -4:].reshape(-1, 3)]), axis=0)
        maska = (np.abs(rgb - kolor_tla).max(axis=2) > 24).astype(float)
    return rgb, maska, kolor_tla


def luminancja(c):
    c = np.asarray(c, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def pokrycie(maska, n):
    h, w = maska.shape
    k = (h // n) * n, (w // n) * n
    return maska[:k[0], :k[1]].reshape(n, k[0] // n, n, k[1] // n).mean(axis=(1, 3)) if h == w else \
        np.asarray(Image.fromarray((maska * 255).astype(np.uint8)).resize((n, max(1, round(n * h / w))), Image.BOX)) / 255.0


def kolory(rgb, maska):
    piksele = rgb[maska > 0.5]
    if len(piksele) < 10:
        return 0
    lab = colour.XYZ_to_Lab(colour.sRGB_to_XYZ(piksele[::7] / 255.0))
    klucze = np.round(lab / 14).astype(int)
    _, liczby = np.unique(klucze, axis=0, return_counts=True)
    return int((liczby / len(klucze) >= 0.03).sum())


def mierz(sciezka, tlo):
    rgb, maska, kolor_tla = wczytaj(sciezka, tlo)
    pole = maska.sum()
    w = {"zajetosc": float(pole / maska.size)}
    wzor = np.asarray(Image.fromarray((maska * 255).astype(np.uint8)).resize((128, 128), Image.BOX)) / 255.0 > 0.5
    kwadrat = maska[:maska.shape[1]] if maska.shape[0] > maska.shape[1] else maska
    for n in (16, 32):
        mala = pokrycie(kwadrat, n)
        powiekszona = np.asarray(Image.fromarray((mala * 255).astype(np.uint8)).resize((128, 128), Image.NEAREST)) / 255.0 > 0.5
        suma = (powiekszona | wzor).sum()
        w[f"iou_{n}"] = float((powiekszona & wzor).sum() / suma) if suma else 0.0
    w["kolory"] = kolory(rgb, maska)
    sylwetka = maska > 0.5
    brzeg = sylwetka & ~ndimage.binary_erosion(sylwetka, iterations=3)
    kolor_znaku = np.median(rgb[brzeg], axis=0) if brzeg.any() else kolor_tla
    jasny, ciemny = sorted([luminancja(kolor_znaku), luminancja(kolor_tla)], reverse=True)
    w["kontrast"] = float((jasny + 0.05) / (ciemny + 0.05))
    etykiety, _ = ndimage.label(maska > 0.5)
    pola = np.bincount(etykiety.ravel())[1:]
    w["elementy"] = int((pola >= 0.005 * pole).sum())
    zgubione = 0
    for numer in np.where(pola >= 0.0002 * maska.size)[0] + 1:
        czesc = (etykiety[:kwadrat.shape[0]] == numer).astype(float)
        if pokrycie(czesc, 32).max() <= 0.5:
            zgubione += 1
    w["zgubione_32"] = zgubione
    zalicza = w["iou_16"] >= PROGI["iou_16"] and w["kontrast"] >= PROGI["kontrast"] and w["elementy"] <= PROGI["elementy"] and w["zgubione_32"] <= PROGI["zgubione_32"]
    w["werdykt"] = "odpada" if not zalicza else "zalicza z uwagą" if w["kolory"] > PROGI["kolory"] else "zalicza"
    return w


def main():
    pliki = [a for a in sys.argv[1:] if not a.startswith("--")]
    tlo = (255, 255, 255)
    if "--tlo" in sys.argv:
        t = sys.argv[sys.argv.index("--tlo") + 1]
        pliki.remove(t)
        tlo = tuple(int(t.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    if not pliki:
        sys.exit("Użycie: python-ocena test-znaku.py ZNAK.svg|png … [--tlo '#rrggbb']")
    kolumny = ["plik", "zajetosc", "iou_16", "iou_32", "kolory", "kontrast", "elementy", "zgubione_32", "werdykt"]
    print("\t".join(kolumny))
    kod = 0
    for p in pliki:
        w = mierz(p, tlo)
        kod = 1 if w["werdykt"] == "odpada" else kod
        print(os.path.basename(p) + "\t" + "\t".join(f"{w[k]:.2f}" if isinstance(w[k], float) else str(w[k]) for k in kolumny[1:]))
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/test-znaku.py`
