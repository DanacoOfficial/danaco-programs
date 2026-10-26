#!/usr/bin/env python3
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/kontrast-tokenow.py
# Kontrast WCAG par tokenów motywu shadcn w src/index.css (:root i .dark), bezpośrednio z zapisu oklch.
# Pary tekstowe: każde NAZWA i NAZWA-foreground (także NAZWA-soft i NAZWA-soft-foreground) oraz tekst
# na tle strony, karty i wyciszonym. Elementy interfejsu (pole formularza, fokus): próg 3:1.
# Użycie: kontrast-tokenow.py index.css [--tryb jasny|ciemny]
# Kod wyjścia: 0 wszystkie pary w normie, 1 jest para poniżej progu, 2 błąd odczytu.
import math
import re
import sys

PROG_TEKSTU = 4.5
PROG_INTERFEJSU = 3.0


def oklch_na_srgb(l, c, h):
    a = c * math.cos(math.radians(h))
    b = c * math.sin(math.radians(h))
    l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    liniowe = (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    )
    return tuple(min(1.0, max(0.0, v)) for v in liniowe)


def wartosc_na_liniowe(tekst):
    tekst = tekst.strip()
    m = re.fullmatch(r"oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?\s*(?:/\s*([\d.]+)(%?))?\s*\)", tekst)
    if m:
        l = float(m.group(1)) / (100 if m.group(2) else 1)
        alfa = 1.0
        if m.group(5):
            alfa = float(m.group(5)) / (100 if m.group(6) else 1)
        return oklch_na_srgb(l, float(m.group(3)), float(m.group(4))), alfa
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", tekst)
    if m:
        kanaly = [int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return tuple(k / 12.92 if k <= 0.04045 else ((k + 0.055) / 1.055) ** 2.4 for k in kanaly), 1.0
    raise ValueError(f"nieobsługiwany zapis koloru: {tekst}")


def luminancja(liniowe):
    return 0.2126 * liniowe[0] + 0.7152 * liniowe[1] + 0.0722 * liniowe[2]


def kontrast(a, b):
    la, lb = luminancja(a), luminancja(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def nalozony(kolor, tlo):
    (rgb, alfa) = kolor
    return tuple(rgb[i] * alfa + tlo[i] * (1 - alfa) for i in range(3))


def zmienne(blok):
    return {n: w.strip() for n, w in re.findall(r"--([\w-]+)\s*:\s*([^;]+);", blok)}


def wczytaj_bloki(tekst):
    bloki = {}
    for nazwa, selektor in (("jasny", r":root"), ("ciemny", r"\.dark")):
        m = re.search(selektor + r"\s*\{(.*?)\n\}", tekst, re.S)
        if m:
            bloki[nazwa] = zmienne(m.group(1))
    return bloki


def pary_tekstu(zm):
    pary = []
    for nazwa in zm:
        if nazwa.endswith("-foreground"):
            baza = nazwa[: -len("-foreground")]
            if baza in zm:
                pary.append((nazwa, baza))
    for tekst in ("muted-foreground", "destructive", "primary"):
        for tlo in ("background", "card", "muted"):
            if tekst in zm and tlo in zm and (tekst, tlo) not in pary:
                if tekst == "primary" and tlo == "muted":
                    continue
                pary.append((tekst, tlo))
    return pary


def main():
    if len(sys.argv) < 2:
        print("Użycie: kontrast-tokenow.py index.css [--tryb jasny|ciemny]", file=sys.stderr)
        return 2
    try:
        tekst = open(sys.argv[1], encoding="utf-8").read()
    except OSError as blad:
        print(f"Nie można odczytać pliku: {blad}", file=sys.stderr)
        return 2
    tryby = [sys.argv[sys.argv.index("--tryb") + 1]] if "--tryb" in sys.argv else ["jasny", "ciemny"]
    bloki = wczytaj_bloki(tekst)
    if not bloki:
        print("Nie znaleziono bloków :root ani .dark", file=sys.stderr)
        return 2
    zle = 0
    for tryb in tryby:
        zm = bloki.get(tryb)
        if zm is None:
            continue
        print(f"== tryb {tryb}")
        try:
            tlo_strony = wartosc_na_liniowe(zm["background"])[0]
            for nazwa_tekstu, nazwa_tla in pary_tekstu(zm):
                tlo = nalozony(wartosc_na_liniowe(zm[nazwa_tla]), tlo_strony)
                znak = nalozony(wartosc_na_liniowe(zm[nazwa_tekstu]), tlo)
                wynik = kontrast(znak, tlo)
                dobry = wynik >= PROG_TEKSTU
                zle += 0 if dobry else 1
                print(f"  {'OK  ' if dobry else 'ŹLE'} tekst {nazwa_tekstu} na {nazwa_tla}: {wynik:.2f}:1 (próg {PROG_TEKSTU})")
            for nazwa_elementu in ("input", "ring"):
                if nazwa_elementu not in zm:
                    continue
                for nazwa_tla in ("background", "card"):
                    tlo = nalozony(wartosc_na_liniowe(zm[nazwa_tla]), tlo_strony)
                    znak = nalozony(wartosc_na_liniowe(zm[nazwa_elementu]), tlo)
                    wynik = kontrast(znak, tlo)
                    dobry = wynik >= PROG_INTERFEJSU
                    zle += 0 if dobry else 1
                    print(f"  {'OK  ' if dobry else 'ŹLE'} element {nazwa_elementu} na {nazwa_tla}: {wynik:.2f}:1 (próg {PROG_INTERFEJSU})")
        except (KeyError, ValueError) as blad:
            print(f"Błąd odczytu motywu ({tryb}): {blad}", file=sys.stderr)
            return 2
    print(f"Razem par poniżej progu: {zle}")
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/kontrast-tokenow.py`
