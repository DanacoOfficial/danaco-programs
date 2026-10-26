#!/usr/bin/env python3
# skill: designlang
# danaco-id: danaco-id-1075
# program: designlang
# plik: scripts/kontrast.py
"""Kontrast WCAG 2.2 dla par kolorów podanych jako tekst/tło. Kod wyjścia 1, gdy któraś para nie spełnia progu.
Użycie: kontrast.py [--duzy] '#59636e/#ffffff' '#ffffff/#0b5fff'
--duzy: próg 3:1 (tekst duży od 24 px albo 19 px pogrubiony, elementy interfejsu); domyślnie 4,5:1."""
import sys


def luminancja(hex_koloru):
    h = hex_koloru.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    kanaly = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    kanaly = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in kanaly]
    return 0.2126 * kanaly[0] + 0.7152 * kanaly[1] + 0.0722 * kanaly[2]


def kontrast(a, b):
    jasny, ciemny = sorted((luminancja(a), luminancja(b)), reverse=True)
    return (jasny + 0.05) / (ciemny + 0.05)


def main():
    argumenty = sys.argv[1:]
    prog = 4.5
    if argumenty and argumenty[0] == "--duzy":
        prog = 3.0
        argumenty = argumenty[1:]
    if not argumenty:
        sys.exit("użycie: kontrast.py [--duzy] tekst/tlo ...")
    bledy = 0
    for para in argumenty:
        tekst, tlo = para.split("/")
        wartosc = kontrast(tekst, tlo)
        zaliczone = wartosc >= prog
        bledy += not zaliczone
        print(f"{tekst} na {tlo}: {wartosc:.2f}:1 {'tak' if zaliczone else 'NIE'} (próg {prog}:1)")
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `designlang` · danaco-id-1075 · plik `scripts/kontrast.py`
