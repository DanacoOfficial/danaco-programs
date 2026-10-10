#!/usr/bin/env python3
# skill: danaco-web-katalog
# danaco-id: danaco-id-0099
# program: danaco-web-katalog
# plik: scripts/blok-marki.py
"""Generuje blok @danaco:marka do tokens.css motywu Danaco Web Kit z jednego koloru marki.

Użycie: blok-marki.py KOLOR_HEX [--motyw tokens.css] [--tlo-jasne HEX] [--tlo-ciemne HEX] [--dopisz tokens.css]
Skala brand-50..950 w OKLCH (jasność 0,975 do 0,26 przy odcieniu marki), --color-primary,
--color-primary-fg i --color-primary-soft dla trybu jasnego i ciemnego. Kolor główny bywa tekstem
(linki, etykiety), więc musi mieć kontrast co najmniej 4,5:1 na --color-bg, --color-surface i
--color-surface-2 motywu (odczytywanych z --motyw; bez niego z --tlo-jasne i --tlo-ciemne), a tekst
na przycisku też 4,5:1. Kod wyjścia 1, gdy żaden stopień skali nie spełnia progów.
"""
import argparse
import math
import re
import sys

JASNOSC = {50: 0.975, 100: 0.945, 200: 0.89, 300: 0.82, 400: 0.72, 500: 0.62, 600: 0.54, 700: 0.46, 800: 0.38, 900: 0.32, 950: 0.26}


def liniowy(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gamma(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_na_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(x * 2 for x in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_na_oklch(rgb):
    r, g, b = (liniowy(x) for x in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (x ** (1 / 3) for x in (l, m, s))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_na_rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return tuple(round(gamma(x) * 255) for x in (r, g, bl))


def luminancja(rgb):
    r, g, b = (liniowy(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontrast(a, b):
    la, lb = luminancja(a), luminancja(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def zapis_hex(rgb):
    return "#%02X%02X%02X" % rgb


def wartosc_oklch(L, C, H):
    return f"oklch({L:.3f} {C:.3f} {H:.1f})"


CHROMA = {50: 0.10, 100: 0.20, 200: 0.38, 300: 0.60, 400: 0.84, 500: 1.0, 600: 0.95, 700: 0.85, 800: 0.72, 900: 0.60, 950: 0.50}


def skala(odcien, chroma):
    return {stopien: (L, chroma * CHROMA[stopien], odcien) for stopien, L in JASNOSC.items()}


def tla_motywu(sciezka):
    tekst = open(sciezka, encoding="utf8").read()
    bloki = re.split(r'\[data-theme="dark"\]', tekst)
    wynik = []
    for blok in (bloki[0], bloki[1] if len(bloki) > 1 else ""):
        tla = [hex_na_rgb(m.group(1)) for n in ("bg", "surface", "surface-2") for m in [re.search(rf"--color-{n}:\s*(#[0-9A-Fa-f]{{3,6}})", blok)] if m]
        wynik.append(tla)
    return wynik


def wybierz_przycisk(sk, tla, ciemny):
    kandydaci = [600, 700, 500, 800] if not ciemny else [400, 300, 500, 200]
    for st in kandydaci:
        rgb = oklch_na_rgb(*sk[st])
        for napis in ((255, 255, 255), (10, 10, 10)):
            if kontrast(napis, rgb) >= 4.5 and all(kontrast(rgb, t) >= 4.5 for t in tla):
                return st, rgb, napis
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kolor")
    p.add_argument("--motyw")
    p.add_argument("--tlo-jasne", default="#FFFFFF")
    p.add_argument("--tlo-ciemne", default="#0F1115")
    p.add_argument("--dopisz")
    a = p.parse_args()
    L0, C0, H0 = rgb_na_oklch(hex_na_rgb(a.kolor))
    chroma = max(C0, 0.04)
    sk = skala(H0, min(chroma, 0.22))
    tla_j, tla_c = [hex_na_rgb(a.tlo_jasne)], [hex_na_rgb(a.tlo_ciemne)]
    if a.motyw:
        z_motywu = tla_motywu(a.motyw)
        tla_j, tla_c = z_motywu[0] or tla_j, z_motywu[1] or tla_c
    jasny = wybierz_przycisk(sk, tla_j, False)
    ciemny = wybierz_przycisk(sk, tla_c, True)
    if not jasny or not ciemny:
        print("blok-marki: żaden stopień skali nie ma kontrastu 4,5:1 na tłach motywu i z tekstem przycisku; zmień kolor", file=sys.stderr)
        sys.exit(1)
    st_j, rgb_j, nap_j = jasny
    st_c, rgb_c, nap_c = ciemny
    linie = ["/* @danaco:marka — kolor wejściowy " + a.kolor.upper() + " (odcień " + f"{H0:.0f}" + "°), wygenerowany skryptem blok-marki.py */", ":root {"]
    for st, v in sk.items():
        linie.append(f"  --brand-{st}: {wartosc_oklch(*v)};")
    linie += [
        f"  --color-primary: {zapis_hex(rgb_j)};",
        f"  --color-primary-fg: {zapis_hex(nap_j)};",
        f"  --color-primary-soft: {wartosc_oklch(*sk[50])};",
        "}",
        '[data-theme="dark"] {',
        f"  --color-primary: {zapis_hex(rgb_c)};",
        f"  --color-primary-fg: {zapis_hex(nap_c)};",
        f"  --color-primary-soft: {wartosc_oklch(0.27, sk[900][1], H0)};",
        "}",
        "/* @danaco:marka-koniec */",
    ]
    blok = "\n".join(linie) + "\n"
    print(blok, end="")
    print(f"# jasny: brand-{st_j} {zapis_hex(rgb_j)}, tekst na nim {kontrast(nap_j, rgb_j):.2f}:1, na tłach najsłabiej {min(kontrast(rgb_j, t) for t in tla_j):.2f}:1", file=sys.stderr)
    print(f"# ciemny: brand-{st_c} {zapis_hex(rgb_c)}, tekst na nim {kontrast(nap_c, rgb_c):.2f}:1, na tłach najsłabiej {min(kontrast(rgb_c, t) for t in tla_c):.2f}:1", file=sys.stderr)
    if a.dopisz:
        tekst = open(a.dopisz, encoding="utf8").read()
        tekst = re.sub(r"/\* @danaco:marka —.*?@danaco:marka-koniec \*/\n?", "", tekst, flags=re.S)
        open(a.dopisz, "w", encoding="utf8").write(tekst.rstrip("\n") + "\n\n" + blok)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-web-katalog` · danaco-id-0099 · plik `scripts/blok-marki.py`
