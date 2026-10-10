#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/ocena-obrazu.py
"""Ocena techniczna zdjęć i obrazów z generatora bez wzorca: NIQE, MUSIQ, CLIP-IQA, rozstęp jasności, werdykt i ranking.

Użycie: python-ocena ocena-obrazu.py OBRAZ [OBRAZ …] [--dodatkowe brisque,laion_aes] [--bez-sortowania] [--bok 640]
Obrazy dłuższe niż --bok px (domyślnie 640) są przed pomiarem zmniejszane do tej długości dłuższego boku: miary zależą od rozmiaru (references/progi.md).
Każda metryka jest wczytywana raz dla całej listy. Werdykt (progi z references/progi.md, zmierzone na 60 zdjęciach i 360 ich pogorszeniach):
  odpada  : co najmniej 2 z 3 miar gorsze od progu (NIQE > 6,6; MUSIQ < 54; CLIP-IQA < 0,54) albo rozstęp jasności < 0,38;
  uwaga   : dokładnie 1 miara gorsza;
  dobry   : żadna.
Wynik TSV na stdout, posortowany od najlepszego (liczba miar gorszych, potem MUSIQ). Kod wyjścia: 0 jest co najmniej jeden dobry, 1 brak dobrych, 2 błąd.
"""
import contextlib
import os
import sys
import tempfile

import numpy as np
import pyiqa
from PIL import Image

PROGI = {"niqe": 6.6, "musiq": 54.0, "clipiqa": 0.54}
ROZSTEP_MIN = 0.38
KIERUNEK_NISKI = {"niqe", "brisque"}


def rozstep_jasnosci(sciezka):
    szare = np.asarray(Image.open(sciezka).convert("L")).astype(float) / 255.0
    return float(np.percentile(szare, 99) - np.percentile(szare, 1))


def zmniejsz(obrazy, bok, katalog):
    wynik = {}
    for numer, sciezka in enumerate(obrazy):
        obraz = Image.open(sciezka).convert("RGB")
        if bok and max(obraz.size) > bok:
            skala = bok / max(obraz.size)
            obraz = obraz.resize((round(obraz.width * skala), round(obraz.height * skala)), Image.LANCZOS)
        wynik[sciezka] = f"{katalog}/{numer:04d}.png"
        obraz.save(wynik[sciezka])
    return wynik


def licz(nazwa, obrazy, pliki_pomiaru):
    with contextlib.redirect_stdout(sys.stderr):
        metryka = pyiqa.create_metric(nazwa, device="cpu")
        return {o: float(metryka(pliki_pomiaru[o])) for o in obrazy}


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    dodatkowe = []
    if "--dodatkowe" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--dodatkowe") + 1]
        argumenty.remove(wartosc)
        dodatkowe = [n for n in wartosc.split(",") if n]
    bok = 640
    if "--bok" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--bok") + 1]
        argumenty.remove(wartosc)
        bok = int(wartosc)
    if not argumenty:
        sys.exit("Użycie: python-ocena ocena-obrazu.py OBRAZ … [--dodatkowe brisque,laion_aes] [--bez-sortowania] [--bok 640]")
    nazwy = list(PROGI) + dodatkowe
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
        pliki_pomiaru = zmniejsz(argumenty, bok, katalog)
        wyniki = {n: licz(n, argumenty, pliki_pomiaru) for n in nazwy}
    wiersze = []
    for o in argumenty:
        gorsze = sum((wyniki[n][o] > PROGI[n]) if n in KIERUNEK_NISKI else (wyniki[n][o] < PROGI[n]) for n in PROGI)
        rozstep = rozstep_jasnosci(o)
        plaski = rozstep < ROZSTEP_MIN
        werdykt = "odpada" if gorsze >= 2 or plaski else "uwaga" if gorsze == 1 else "dobry"
        wiersze.append((gorsze + (2 if plaski else 0), -wyniki["musiq"][o], o, rozstep, gorsze, werdykt))
    if "--bez-sortowania" not in sys.argv:
        wiersze.sort()
    print("plik\t" + "\t".join(nazwy) + "\trozstep\tgorsze_z_3\twerdykt")
    for _, _, o, rozstep, gorsze, werdykt in wiersze:
        print(o + "\t" + "\t".join(f"{wyniki[n][o]:.2f}" for n in nazwy) + f"\t{rozstep:.2f}\t{gorsze}\t{werdykt}")
    sys.exit(0 if any(w[5] == "dobry" for w in wiersze) else 1)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/ocena-obrazu.py`
