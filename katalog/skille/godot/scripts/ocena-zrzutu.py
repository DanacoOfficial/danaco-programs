#!/usr/bin/env python3
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/ocena-zrzutu.py
"""Pomiar zrzutu sceny: udział tła, jasność, kontrast regionów (WCAG) i różnica dwóch zrzutów.

Użycie (przez python-ocena):
  ocena-zrzutu.py zrzut.png [--region nazwa=x,y,szer,wys ...] [--porownaj inny.png]
Dla regionu: tło = mediana koloru, pierwszy plan = średnia 2% pikseli najdalszych od tła;
wypisuje współczynnik kontrastu WCAG i udział pikseli różnych od tła.
Kod wyjścia 1, gdy kontrast regionu jest poniżej 4,5 albo zrzut jest prawie pusty (poniżej 0,5% pikseli różnych od tła).
"""
import argparse
import sys

import numpy as np
from PIL import Image


def luminancja(rgb: np.ndarray) -> np.ndarray:
    liniowe = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return liniowe @ np.array([0.2126, 0.7152, 0.0722])


def kontrast(a: np.ndarray, b: np.ndarray) -> float:
    la, lb = float(luminancja(a)), float(luminancja(b))
    jasny, ciemny = max(la, lb), min(la, lb)
    return (jasny + 0.05) / (ciemny + 0.05)


def ocen_obszar(piksele: np.ndarray) -> dict:
    plaskie = piksele.reshape(-1, 3)
    tlo = np.median(plaskie, axis=0)
    odleglosc = np.linalg.norm(plaskie - tlo, axis=1)
    k = max(1, int(len(plaskie) * 0.02))
    najdalsze = plaskie[np.argsort(odleglosc)[-k:]]
    pierwszy_plan = najdalsze.mean(axis=0)
    return {
        "kontrast": kontrast(pierwszy_plan, tlo),
        "udzial_tresci": float((odleglosc > 0.08).mean()),
        "jasnosc": float(luminancja(plaskie).mean()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("zrzut")
    parser.add_argument("--region", action="append", default=[])
    parser.add_argument("--porownaj")
    args = parser.parse_args()
    obraz = np.asarray(Image.open(args.zrzut).convert("RGB"), dtype=np.float64) / 255.0
    wysokosc, szerokosc, _ = obraz.shape
    kod = 0
    print("obszar\tkontrast\tudzial_tresci\tjasnosc\tuwagi")
    caly = ocen_obszar(obraz)
    uwagi = "pusty" if caly["udzial_tresci"] < 0.005 else "ok"
    if uwagi == "pusty":
        kod = 1
    print(f"caly {szerokosc}x{wysokosc}\t{caly['kontrast']:.2f}\t{caly['udzial_tresci']:.3f}\t{caly['jasnosc']:.3f}\t{uwagi}")
    for opis in args.region:
        nazwa, _, wspolrzedne = opis.partition("=")
        x, y, w, h = (int(v) for v in wspolrzedne.split(","))
        wynik = ocen_obszar(obraz[y:y + h, x:x + w])
        uwaga = "ok" if wynik["kontrast"] >= 4.5 else "kontrast poniżej 4,5"
        if uwaga != "ok":
            kod = 1
        print(f"{nazwa}\t{wynik['kontrast']:.2f}\t{wynik['udzial_tresci']:.3f}\t{wynik['jasnosc']:.3f}\t{uwaga}")
    if args.porownaj:
        inny = np.asarray(Image.open(args.porownaj).convert("RGB"), dtype=np.float64) / 255.0
        if inny.shape != obraz.shape:
            print("różnica\twymiary różne", file=sys.stderr)
            return 1
        print(f"roznica_srednia\t{float(np.abs(obraz - inny).mean()):.4f}")
    return kod


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/ocena-zrzutu.py`
