#!/usr/bin/env python3
# skill: ocr-vlm
# danaco-id: danaco-id-0422
# program: ocr-vlm
# plik: scripts/wykryj-petle.py
"""Wykrywa zapetlenie modelu VLM (zwlaszcza dokladny) na trudnym obrazie: model
zamiast konczyc generowanie, powtarza w kolko ten sam wiersz albo fraze az
do limitu --tokeny. Objaw zaobserwowany na mocno zabrudzonych kserokopiach
(np. 77 wierszy wyniku, z czego tylko 19 unikalnych).

Uzycie:  ocr-vlm ... obraz.png | wykryj-petle.py [--prog 0.4]
albo:    wykryj-petle.py plik.txt [--prog 0.4]

--prog UDZIAL: jesli (unikalne_wiersze / wszystkie_wiersze) ponizej progu
  (domyslnie 0.4) PRZY co najmniej 12 wierszach, uznaje wynik za zapetlony.
Kod wyjscia: 0 = wyglada na OK, 1 = podejrzenie zapetlenia (nie ufaj wynikowi,
sprobuj innego modelu, --tokeny nizej albo mniejszy wycinek obrazu).
"""
import sys

PROG_DOMYSLNY = 0.4
MIN_WIERSZY = 12


def ocen(tekst: str, prog: float) -> tuple[bool, int, int]:
    wiersze = [w.strip() for w in tekst.splitlines() if w.strip()]
    n = len(wiersze)
    if n < MIN_WIERSZY:
        return False, n, len(set(wiersze))
    unikalne = len(set(wiersze))
    udzial = unikalne / n
    return udzial < prog, n, unikalne


def main() -> None:
    argi = sys.argv[1:]
    prog = PROG_DOMYSLNY
    if "--prog" in argi:
        i = argi.index("--prog")
        prog = float(argi[i + 1])
        del argi[i:i + 2]
    if argi and argi[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if argi:
        with open(argi[0], encoding="utf-8") as f:
            tekst = f.read()
    else:
        tekst = sys.stdin.read()
    zapetlone, n, unikalne = ocen(tekst, prog)
    if zapetlone:
        print(f"PODEJRZENIE ZAPETLENIA: {unikalne}/{n} wierszy unikalnych "
              f"(prog {prog:.0%}). Nie ufaj temu wynikowi.", file=sys.stderr)
        sys.exit(1)
    print(f"OK: {unikalne}/{n} wierszy unikalnych.", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocr-vlm` · danaco-id-0422 · plik `scripts/wykryj-petle.py`
