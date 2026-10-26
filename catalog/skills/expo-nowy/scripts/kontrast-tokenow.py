#!/usr/bin/env python3
# skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/kontrast-tokenow.py
"""Kontrast par kolorów z src/motyw/tokeny.ts w obu motywach (WCAG 2.x).

Użycie: python3 -I kontrast-tokenow.py <tokeny.ts>
Pary tekstowe wymagają 4,5:1, pary elementów interfejsu (granica pola) 3:1. Kod 1, gdy któraś para nie przechodzi.
"""
import re
import sys

PARY = [
    ("tekst", "tlo", 4.5), ("tekst", "powierzchnia", 4.5),
    ("tekstDrugi", "tlo", 4.5), ("tekstDrugi", "powierzchnia", 4.5),
    ("akcent", "tlo", 4.5), ("akcent", "powierzchnia", 4.5),
    ("naAkcencie", "akcent", 4.5),
    ("blad", "tlo", 4.5), ("blad", "powierzchnia", 4.5),
    ("sukces", "tlo", 4.5),
    ("granica", "tlo", 3.0), ("granica", "powierzchnia", 3.0),
]


def jasnosc(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def kontrast(a, b):
    hi, lo = sorted((jasnosc(a), jasnosc(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def main():
    tekst = open(sys.argv[1], encoding="utf-8").read()
    zle = 0
    for motyw in ("jasny", "ciemny"):
        blok = re.search(rf"{motyw}:\s*\{{(.*?)\}}", tekst, re.S).group(1)
        k = dict(re.findall(r"(\w+):\s*'(#[0-9A-Fa-f]{6})'", blok))
        for p, t, prog in PARY:
            w = kontrast(k[p], k[t])
            ok = w >= prog
            zle += not ok
            print(f"{motyw}\t{p}/{t}\t{w:.2f}\t{'ok' if ok else 'ZA NISKI (próg %.1f)' % prog}")
    print(f"par poniżej progu: {zle}")
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `expo-nowy` · danaco-id-1250 · plik `scripts/kontrast-tokenow.py`
