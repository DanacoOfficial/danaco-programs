#!/usr/bin/env python3
# skill: tailwindcss
# danaco-id: danaco-id-1246
# program: tailwindcss
# plik: scripts/plynny-rozmiar.py
# Wylicza wyrażenie clamp() dla rozmiaru lub odstępu płynnie rosnącego między dwiema szerokościami okna.
# Użycie: plynny-rozmiar.py MIN_REM MAX_REM [SZEROKOSC_OD_PX SZEROKOSC_DO_PX]
import sys


def clamp_plynny(minimum, maksimum, od_px=360.0, do_px=1280.0):
    nachylenie_vw = (maksimum - minimum) * 16 * 100 / (do_px - od_px)
    wyraz_wolny_rem = minimum - (maksimum - minimum) * od_px / (do_px - od_px)
    return f"clamp({minimum:g}rem, {wyraz_wolny_rem:.3f}rem + {nachylenie_vw:.3f}vw, {maksimum:g}rem)"


def main():
    argumenty = sys.argv[1:]
    if len(argumenty) not in (2, 4):
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    liczby = [float(a.replace(",", ".")) for a in argumenty]
    print(clamp_plynny(*liczby))
    return 0


if __name__ == "__main__":
    sys.exit(main())

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss` · danaco-id-1246 · plik `scripts/plynny-rozmiar.py`
