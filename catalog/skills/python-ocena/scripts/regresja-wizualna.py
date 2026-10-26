#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/regresja-wizualna.py
"""Porównanie dwóch zrzutów tej samej strony: udział zmienionych pikseli, ramka zmiany, SSIM i SSIMULACRA 2.

Użycie: python-ocena regresja-wizualna.py WZORZEC.png NOWY.png [--mapa MAPA.png]
Wynik TSV: zmienione, ramka_zmiany, ssim, ssimulacra2, werdykt. Progi: references/progi.md.
Kod wyjścia: 0 identyczne lub zmiana drobna, 1 zmiana wyraźna lub zmiana układu, 2 błąd (inne wymiary, brak pliku).
"""
import subprocess
import sys

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

PROG_PIKSELA = 24
DROBNA = 0.002
UKLAD = 0.05


def wczytaj(sciezka):
    return np.asarray(Image.open(sciezka).convert("RGB")).astype(int)


def ssimulacra2(a, b):
    wynik = subprocess.run(["ssimulacra2", a, b], capture_output=True, text=True)
    return float(wynik.stdout.strip()) if wynik.returncode == 0 else float("nan")


def main():
    argumenty = [x for x in sys.argv[1:] if not x.startswith("--")]
    mapa = sys.argv[sys.argv.index("--mapa") + 1] if "--mapa" in sys.argv else None
    if mapa:
        argumenty.remove(mapa)
    if len(argumenty) != 2:
        sys.exit("Użycie: python-ocena regresja-wizualna.py WZORZEC.png NOWY.png [--mapa MAPA.png]")
    a, b = wczytaj(argumenty[0]), wczytaj(argumenty[1])
    if a.shape != b.shape:
        print(f"błąd\twymiary {a.shape[1]}x{a.shape[0]} i {b.shape[1]}x{b.shape[0]} różne", file=sys.stderr)
        sys.exit(2)
    roznica = np.abs(a - b).max(axis=2) > PROG_PIKSELA
    udzial = float(roznica.mean())
    if roznica.any():
        wiersze, kolumny = np.where(roznica)
        ramka = f"{kolumny.min()},{wiersze.min()},{kolumny.max() - kolumny.min() + 1},{wiersze.max() - wiersze.min() + 1}"
    else:
        ramka = "-"
    ssim = structural_similarity(a.mean(axis=2), b.mean(axis=2), data_range=255)
    s2 = ssimulacra2(argumenty[0], argumenty[1])
    if udzial == 0:
        werdykt = "identyczne"
    elif udzial < DROBNA:
        werdykt = "drobna"
    elif udzial < UKLAD:
        werdykt = "wyraźna"
    else:
        werdykt = "układ"
    if mapa:
        wyjscie = np.asarray(Image.open(argumenty[1]).convert("RGB")).copy()
        wyjscie[roznica] = (wyjscie[roznica] * 0.3 + np.array([255, 0, 60]) * 0.7).astype(np.uint8)
        Image.fromarray(wyjscie).save(mapa)
    print("zmienione\tramka_zmiany\tssim\tssimulacra2\twerdykt")
    print(f"{udzial:.4f}\t{ramka}\t{ssim:.3f}\t{s2:.1f}\t{werdykt}")
    sys.exit(0 if werdykt in ("identyczne", "drobna") else 1)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/regresja-wizualna.py`
