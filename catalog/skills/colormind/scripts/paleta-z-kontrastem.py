#!/usr/bin/env python3
# skill: colormind · danaco-id: danaco-id-0542 · program: colormind · plik: scripts/paleta-z-kontrastem.py
"""Domyka paletę marki przez colormind i wybiera wariant o najlepszym kontraście tekstu.

Użycie: paleta-z-kontrastem.py KOLOR [-n 5] [-m ui] [--json]. Kolor marki wraca w wyniku dokładnie taki, jak podany
(sieć przesuwa go o kilka jednostek). Dla każdego wariantu liczy kontrast WCAG każdej barwy do bieli i czerni;
wybiera wariant z największą liczbą barw spełniających 4,5:1 z którymś z nich. Kod 1, gdy żaden wariant nie ma
barwy akcentu przechodzącej 4,5:1.
"""
import argparse
import json
import re
import subprocess
import sys

WZORZEC = re.compile(r"^#?[0-9a-fA-F]{6}$")


def luminancja(kolor):
    kanaly = [int(kolor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    kanaly = [k / 12.92 if k <= 0.04045 else ((k + 0.055) / 1.055) ** 2.4 for k in kanaly]
    return 0.2126 * kanaly[0] + 0.7152 * kanaly[1] + 0.0722 * kanaly[2]


def kontrast(a, b):
    ja, jb = sorted((luminancja(a), luminancja(b)), reverse=True)
    return (ja + 0.05) / (jb + 0.05)


def ocena(wartosc):
    if wartosc >= 7:
        return "AAA"
    if wartosc >= 4.5:
        return "AA tekst"
    if wartosc >= 3:
        return "AA duży tekst i elementy"
    return "dekoracja"


def pobierz(kolor, liczba, model):
    wynik = subprocess.run(["colormind", kolor, "-n", str(liczba), "-m", model, "--json"],
                           capture_output=True, text=True, timeout=60)
    if wynik.returncode != 0 or not wynik.stdout.strip():
        sys.exit("colormind nie zwrócił palety (sieć, model albo kolor): " + wynik.stderr.strip().splitlines()[-1:][0])
    dane = json.loads(wynik.stdout)
    return dane if isinstance(dane[0], list) else [dane]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("kolor")
    p.add_argument("-n", type=int, default=5)
    p.add_argument("-m", default="ui")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not WZORZEC.match(a.kolor):
        sys.exit(f"kolor {a.kolor!r} nie ma formatu #rrggbb")
    marka = "#" + a.kolor.lstrip("#").lower()
    warianty = []
    for paleta in pobierz(marka, a.n, a.m):
        paleta = [marka] + [k.lower() for k in paleta[1:]]
        wynik = []
        for kolor in paleta:
            na_bieli, na_czerni = kontrast(kolor, "#ffffff"), kontrast(kolor, "#000000")
            wynik.append((kolor, max(na_bieli, na_czerni), "#ffffff" if na_bieli >= na_czerni else "#000000"))
        warianty.append((sum(1 for _, k, _ in wynik if k >= 4.5), wynik))
    najlepszy = max(warianty, key=lambda w: w[0])
    if a.json:
        print(json.dumps([k for k, _, _ in najlepszy[1]]))
    else:
        for kolor, wartosc, tekst in najlepszy[1]:
            print(f"{kolor}  tekst {tekst}: {wartosc:5.2f}  {ocena(wartosc)}")
        print(f"wariant wybrany spośród {len(warianty)}: {najlepszy[0]} z 5 barw ma kontrast co najmniej 4,5:1")
    akcent = najlepszy[1][0]
    if akcent[1] < 4.5:
        print(f"UWAGA: akcent marki {marka} ma kontrast {akcent[1]:.2f} z {akcent[2]}, poniżej 4,5:1 dla tekstu", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
