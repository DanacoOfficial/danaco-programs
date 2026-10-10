#!/usr/bin/env python3
# skill: motyw-shadcn · danaco-id: danaco-id-1093 · program: motyw-shadcn · plik: scripts/kontrast-motywu.py
"""Kontrast WCAG par kolorów motywu shadcn (plik z `motyw-shadcn ... --format hex`).

  motyw-shadcn PRESET --glowny '#c08552' --format hex -o motyw.css
  python3 kontrast-motywu.py motyw.css
Sprawdza w trybie jasnym (:root) i ciemnym (.dark) pary tekst/tło używane przez komponenty shadcn.
Próg: 4.5:1 dla tekstu (WCAG 2.2 AA), 3:1 dla obramowań i pierścienia fokusu względem tła.
Kod wyjścia 1, gdy którakolwiek para tekstowa nie spełnia progu.
"""
import re
import sys

PARY_TEKST = [("foreground", "background"), ("card-foreground", "card"), ("popover-foreground", "popover"),
              ("primary-foreground", "primary"), ("secondary-foreground", "secondary"),
              ("muted-foreground", "background"), ("muted-foreground", "muted"),
              ("accent-foreground", "accent"), ("destructive-foreground", "destructive"),
              ("sidebar-foreground", "sidebar"), ("sidebar-primary-foreground", "sidebar-primary")]
PARY_UI = [("ring", "background"), ("primary", "background"), ("border", "background")]


def lum(h):
    h = h.lstrip("#")[:6]
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def kontrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def bloki(css):
    out = {}
    for nazwa, wzor in (("jasny", r":root\s*\{(.*?)\}"), ("ciemny", r"\.dark\s*\{(.*?)\}")):
        m = re.search(wzor, css, re.S)
        if m:
            out[nazwa] = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6,8})\s*;", m.group(1)))
    return out


def main():
    css = open(sys.argv[1]).read()
    zle = 0
    for tryb, z in bloki(css).items():
        if not z:
            sys.exit("brak kolorów hex - wygeneruj z --format hex")
        print(f"== {tryb}")
        for pary, prog, rodzaj in ((PARY_TEKST, 4.5, "tekst"), (PARY_UI, 3.0, "UI")):
            for fg, bg in pary:
                if fg in z and bg in z:
                    k = kontrast(z[fg], z[bg])
                    ok = k >= prog
                    zle += (not ok) and rodzaj == "tekst"
                    print(f"  {'OK ' if ok else 'ŹLE'} {rodzaj:5s} {fg:28s} {z[fg]} na {bg:18s} {z[bg]}  {k:5.2f}:1 (próg {prog})")
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `motyw-shadcn` · danaco-id-1093 · plik `scripts/kontrast-motywu.py`
