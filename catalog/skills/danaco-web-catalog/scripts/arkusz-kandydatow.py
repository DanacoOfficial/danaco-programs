#!/usr/bin/env python3
# skill: danaco-web-catalog
# danaco-id: danaco-id-0099
# program: danaco-web-catalog
# plik: scripts/arkusz-kandydatow.py
"""Składa arkusz zrzutów z wyniku `danaco-web-catalog szukaj ... --json`, żeby kandydatów ocenić wzrokiem.

Użycie: danaco-web-catalog szukaj hero --json --limit 12 | arkusz-kandydatow.py arkusz.png [--kolumny 4] [--tryb dark] [--urzadzenie desktop]
Każdy kafelek ma numer i identyfikator; legenda trafia na standardowe wyjście. Kod wyjścia 1, gdy żaden wynik nie ma zrzutu.
Wymaga Pillow: /danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python -I
"""
import argparse
import json
import sys

from PIL import Image, ImageDraw, ImageFont

KAFELEK = (480, 300)
PODPIS = 34


def wybierz(wynik, tryb, urzadzenie):
    zrzuty = wynik.get("zrzuty") or []
    for kryterium in ((tryb, urzadzenie), (None, urzadzenie), (None, None)):
        for z in zrzuty:
            if (kryterium[0] is None or z.get("tryb") == kryterium[0]) and (kryterium[1] is None or z.get("urzadzenie") == kryterium[1]):
                return z["plik"]
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wyjscie")
    p.add_argument("--kolumny", type=int, default=4)
    p.add_argument("--tryb", default="light")
    p.add_argument("--urzadzenie", default="desktop")
    a = p.parse_args()
    dane = json.load(sys.stdin)
    kafelki = []
    for w in dane["wyniki"]:
        plik = wybierz(w, a.tryb, a.urzadzenie)
        if plik:
            kafelki.append((w["id"], plik))
    if not kafelki:
        print("arkusz-kandydatow: żaden wynik nie ma zrzutu", file=sys.stderr)
        sys.exit(1)
    wiersze = (len(kafelki) + a.kolumny - 1) // a.kolumny
    arkusz = Image.new("RGB", (a.kolumny * KAFELEK[0], wiersze * (KAFELEK[1] + PODPIS)), "#f4f4f2")
    d = ImageDraw.Draw(arkusz)
    czcionka = ImageFont.load_default()
    for i, (identyfikator, plik) in enumerate(kafelki):
        obraz = Image.open(plik).convert("RGB")
        obraz.thumbnail((KAFELEK[0] - 8, KAFELEK[1] - 8))
        x, y = (i % a.kolumny) * KAFELEK[0], (i // a.kolumny) * (KAFELEK[1] + PODPIS)
        arkusz.paste(obraz, (x + 4, y + PODPIS))
        d.rectangle((x + 4, y + 4, x + 28, y + 26), fill="#111111")
        d.text((x + 10, y + 10), str(i + 1), fill="white", font=czcionka)
        d.text((x + 36, y + 10), identyfikator[:56], fill="#111111", font=czcionka)
        print(f"{i + 1}\t{identyfikator}")
    arkusz.save(a.wyjscie)
    print(a.wyjscie)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/arkusz-kandydatow.py`
