#!/usr/bin/env python3
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/generuj-skany-proby.py
#
# Trzy strony A4 z tekstu wzorcowego (strony rozdzielone wierszem =====; wiersze zaczynające się od „# ” są pomijane), zdegradowane do poziomu słabego skanu:
# rozmycie, szum, obrót, spadek kontrastu, kompresja JPEG. Zapisuje strona-N.png, wzorzec-N.txt i skan.pdf.
# Użycie: generuj-skany-proby.py TEKST.txt KATALOG [--dpi 200] [--bez-degradacji]
# Wymaga Pillow i numpy (python-dokumenty-2) oraz kroju DejaVu Serif.
import argparse
import io
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KROJ = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
STOPNIE = [
    {"rozmycie": 0.8, "szum": 10, "obrot": 0.8, "kontrast": 0.95, "jpeg": 70},
    {"rozmycie": 1.5, "szum": 24, "obrot": -2.5, "kontrast": 0.75, "jpeg": 50},
    {"rozmycie": 2.2, "szum": 38, "obrot": 4.0, "kontrast": 0.6, "jpeg": 35},
]


def renderuj(strona: str, dpi: int) -> Image.Image:
    szerokosc, wysokosc = round(8.27 * dpi), round(11.69 * dpi)
    obraz = Image.new("L", (szerokosc, wysokosc), 255)
    rysunek = ImageDraw.Draw(obraz)
    krój = ImageFont.truetype(KROJ, round(12 * dpi / 72))
    margines = round(20 / 25.4 * dpi)
    odstep = round(krój.size * 1.7)
    znaki_w_wierszu = 62
    y = margines
    for wiersz in strona.strip().splitlines():
        for czesc in textwrap.wrap(wiersz, znaki_w_wierszu) or [""]:
            rysunek.text((margines, y), czesc, font=krój, fill=0)
            y += odstep
        y += odstep // 3
    return obraz


def degraduj(obraz: Image.Image, stopien: dict, ziarno: int) -> Image.Image:
    generator = np.random.default_rng(ziarno)
    obraz = obraz.filter(ImageFilter.GaussianBlur(stopien["rozmycie"]))
    tablica = np.asarray(obraz, dtype=np.float32)
    tablica = 255 - (255 - tablica) * stopien["kontrast"]
    tablica += generator.normal(0, stopien["szum"], tablica.shape)
    obraz = Image.fromarray(np.clip(tablica, 0, 255).astype(np.uint8))
    obraz = obraz.rotate(stopien["obrot"], resample=Image.BICUBIC, fillcolor=235)
    bufor = io.BytesIO()
    obraz.save(bufor, "JPEG", quality=stopien["jpeg"])
    return Image.open(io.BytesIO(bufor.getvalue())).convert("L")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tekst")
    parser.add_argument("katalog")
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--bez-degradacji", action="store_true")
    argumenty = parser.parse_args()
    wyjscie = Path(argumenty.katalog)
    wyjscie.mkdir(parents=True, exist_ok=True)
    tekst = "\n".join(w for w in Path(argumenty.tekst).read_text(encoding="utf-8").splitlines() if not w.startswith("# "))
    strony = [s for s in tekst.split("=====") if s.strip()]
    obrazy = []
    for numer, strona in enumerate(strony, 1):
        obraz = renderuj(strona, argumenty.dpi)
        if not argumenty.bez_degradacji:
            obraz = degraduj(obraz, STOPNIE[min(numer - 1, len(STOPNIE) - 1)], ziarno=numer)
        obraz.save(wyjscie / f"strona-{numer}.png", dpi=(argumenty.dpi, argumenty.dpi))
        (wyjscie / f"wzorzec-{numer}.txt").write_text(" ".join(strona.split()) + "\n", encoding="utf-8")
        obrazy.append(obraz)
    obrazy[0].save(wyjscie / "skan.pdf", save_all=True, append_images=obrazy[1:], resolution=argumenty.dpi)
    print(f"skan: {len(obrazy)} strony, {argumenty.dpi} dpi, {wyjscie}/skan.pdf")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/generuj-skany-proby.py`
