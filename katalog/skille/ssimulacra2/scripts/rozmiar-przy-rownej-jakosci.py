#!/usr/bin/env python3
# skill: ssimulacra2
# danaco-id: danaco-id-0994
# program: ssimulacra2
# plik: scripts/rozmiar-przy-rownej-jakosci.py
"""Porównuje koderów obrazu przy równej jakości.

Dla każdego kodera szuka bisekcją najniższego parametru jakości, przy którym
ssimulacra2 względem oryginału wynosi co najmniej PROG, i sumuje rozmiary plików.
Użycie: rozmiar-przy-rownej-jakosci.py PROG obraz.png [obraz.png ...]
Pliki robocze powstają w bieżącym katalogu (uruchamiaj w $TMPDIR).
"""
import glob
import os
import subprocess
import sys

KODERY = {
    "magick-jpeg": ("magick {i} -quality {q} -sampling-factor 4:2:0 {o}.jpg", None, (30, 98), "jpg"),
    "mozjpeg": ("mozjpeg-cjpeg -quality {q} -outfile {o}.jpg {i}", None, (30, 98), "jpg"),
    "cjpegli": ("cjpegli {i} {o}.jpg -q {q}", None, (30, 98), "jpg"),
    "cwebp": ("cwebp -quiet -q {q} -m 6 -sharp_yuv {i} -o {o}.webp", "dwebp -quiet {o}.webp -o {o}.d.png", (30, 98), "webp"),
    "avifenc": ("avifenc -q {q} -s 6 -j 8 {i} {o}.avif", "avifdec {o}.avif {o}.d.png", (20, 95), "avif"),
    "cjxl": ("cjxl {i} {o}.jxl -q {q} -e 7", "djxl {o}.jxl {o}.d.png", (30, 98), "jxl"),
}


def uruchom(polecenie):
    subprocess.run(polecenie, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def ocena(oryginal, wynik):
    odpowiedz = subprocess.run(["ssimulacra2", oryginal, wynik], capture_output=True, text=True, check=True)
    return float(odpowiedz.stdout.replace(",", "."))


def najnizsza_jakosc(obraz, nazwa, prog):
    kodowanie, dekodowanie, (dolna, gorna), rozszerzenie = KODERY[nazwa]
    prefiks = f"w_{nazwa}"
    najlepszy = None
    while dolna <= gorna:
        q = (dolna + gorna) // 2
        uruchom(kodowanie.format(i=obraz, o=prefiks, q=q))
        porownywany = f"{prefiks}.{rozszerzenie}"
        if dekodowanie:
            uruchom(dekodowanie.format(o=prefiks))
            porownywany = f"{prefiks}.d.png"
        if ocena(obraz, porownywany) >= prog:
            najlepszy = (q, os.path.getsize(f"{prefiks}.{rozszerzenie}"))
            gorna = q - 1
        else:
            dolna = q + 1
    return najlepszy


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    prog = float(sys.argv[1])
    obrazy = sys.argv[2:]
    wyniki = {nazwa: [] for nazwa in KODERY}
    for obraz in obrazy:
        for nazwa in KODERY:
            wynik = najnizsza_jakosc(obraz, nazwa, prog)
            wyniki[nazwa].append(wynik)
            print(obraz, nazwa, wynik, flush=True)
    print(f"\nSuma dla ssimulacra2 >= {prog}")
    for nazwa, lista in wyniki.items():
        if None in lista:
            print(f"{nazwa:12} prog nieosiągnięty na {lista.count(None)} z {len(lista)} obrazów")
            continue
        print(f"{nazwa:12} {sum(r for _, r in lista) / 1024:8.0f} KB  q: {[q for q, _ in lista]}")
    for plik in glob.glob("w_*"):
        os.remove(plik)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ssimulacra2` · danaco-id-0994 · plik `scripts/rozmiar-przy-rownej-jakosci.py`
