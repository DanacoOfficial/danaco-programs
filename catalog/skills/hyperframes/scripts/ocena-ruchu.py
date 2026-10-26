#!/usr/bin/env python3
# skill: hyperframes
# danaco-id: danaco-id-1139
# program: hyperframes
# plik: scripts/ocena-ruchu.py
"""Maszynowa ocena rytmu i kadru filmu z kompozycji: krzywa aktywności, martwe odcinki, czerń, kontrast kadru.

Użycie: python-ocena ocena-ruchu.py FILM [FILM …] [--fps 10] [--krzywa]
Dla każdego filmu jedna linia TSV: plik, czas_s, aktywnosc_srednia, zmiennosc_rytmu, najdluzsza_martwa_s, czern_proc, kontrast_max, werdykt.
  aktywnosc_srednia   średnia bezwzględna różnica jasności sąsiednich klatek (0-255) w skali 160 px szerokości;
  zmiennosc_rytmu     odchylenie standardowe krzywej aktywności na sekundę podzielone przez jej średnią (zwiastun zmienia tempo, plansza nie);
  najdluzsza_martwa_s najdłuższy odcinek bez ruchu i bez czerni (różnica poniżej 0,05);
  czern_proc          udział klatek prawie czarnych (nawet najjaśniejsze 0,5% pikseli poniżej 20 z 255, czyli w kadrze nic nie widać);
  kontrast_max        największy rozstęp jasności p99-p1 w którejkolwiek klatce (0-255).
Werdykt: ok, gdy zmiennosc_rytmu >= 0,6 (filmy od 8 s), najdluzsza_martwa_s <= 3,0, czern_proc <= 35, kontrast_max >= 140.
Dla próbek 2-3 s liczy się tylko najdluzsza_martwa_s, czern_proc i kontrast_max (zmienność rytmu nie jest oceniana).
--krzywa dopisuje aktywność na sekundę. Kod wyjścia: 0 wszystkie ok, 1 któryś wymaga poprawki, 2 błąd użycia.
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

PROG_RYTM = 0.6
PROG_MARTWA = 3.0
PROG_CZERN = 35.0
PROG_KONTRAST = 140.0
PROG_RUCH = 0.05
PROG_CZARNA = 20.0


def klatki(film, fps, katalog):
    wzorzec = os.path.join(katalog, "k%05d.png")
    wynik = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", film, "-vf", f"fps={fps},scale=160:-1,format=gray", wzorzec],
        capture_output=True, text=True)
    if wynik.returncode != 0:
        raise RuntimeError(wynik.stderr.strip() or "ffmpeg nie odczytał filmu")
    pliki = sorted(os.listdir(katalog))
    return np.stack([np.asarray(Image.open(os.path.join(katalog, p)), dtype=np.float32) for p in pliki])


def ocen(film, fps, krzywa):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
        k = klatki(film, fps, katalog)
    if len(k) < 3:
        raise RuntimeError("film ma mniej niż 3 klatki po próbkowaniu")
    czas = len(k) / fps
    jasnosc = np.percentile(k.reshape(len(k), -1), 99.5, axis=1)
    roznice = np.abs(np.diff(k, axis=0)).reshape(len(k) - 1, -1).mean(axis=1)
    czarna = jasnosc < PROG_CZARNA
    sek = max(1, int(fps))
    na_sek = np.array([roznice[i:i + sek].mean() for i in range(0, len(roznice), sek)])
    zmiennosc = float(na_sek.std() / na_sek.mean()) if na_sek.mean() > 1e-6 else 0.0
    martwa = 0
    najdl = 0
    for i, r in enumerate(roznice):
        if r < PROG_RUCH and not czarna[i + 1]:
            martwa += 1
            najdl = max(najdl, martwa)
        else:
            martwa = 0
    kontrast = max(float(np.percentile(f, 99) - np.percentile(f, 1)) for f in k)
    usterki = []
    if czas >= 8 and zmiennosc < PROG_RYTM:
        usterki.append("rytm")
    if najdl / fps > PROG_MARTWA:
        usterki.append("martwy-odcinek")
    if czarna.mean() * 100 > PROG_CZERN:
        usterki.append("czern")
    if kontrast < PROG_KONTRAST:
        usterki.append("kontrast")
    wiersz = [os.path.basename(film), f"{czas:.1f}", f"{roznice.mean():.2f}", f"{zmiennosc:.2f}",
              f"{najdl / fps:.1f}", f"{czarna.mean() * 100:.0f}", f"{kontrast:.0f}",
              "ok" if not usterki else "popraw:" + ",".join(usterki)]
    print("\t".join(wiersz))
    if krzywa:
        print("krzywa\t" + " ".join(f"{x:.1f}" for x in na_sek))
    return not usterki


def main():
    arg = argparse.ArgumentParser(description="Ocena rytmu i kadru filmu z HyperFrames")
    arg.add_argument("film", nargs="+")
    arg.add_argument("--fps", type=int, default=10)
    arg.add_argument("--krzywa", action="store_true")
    a = arg.parse_args()
    print("plik\tczas_s\taktywnosc_srednia\tzmiennosc_rytmu\tnajdluzsza_martwa_s\tczern_proc\tkontrast_max\twerdykt")
    wszystkie = True
    for film in a.film:
        if not os.path.isfile(film):
            print(f"brak pliku: {film}", file=sys.stderr)
            return 2
        try:
            wszystkie = ocen(film, a.fps, a.krzywa) and wszystkie
        except RuntimeError as blad:
            print(f"{film}: {blad}", file=sys.stderr)
            return 2
    return 0 if wszystkie else 1


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hyperframes` · danaco-id-1139 · plik `scripts/ocena-ruchu.py`
