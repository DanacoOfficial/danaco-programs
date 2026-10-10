#!/usr/bin/env python3
# skill: flutter
# danaco-id: danaco-id-0940
# program: flutter
# plik: scripts/arkusz-zrzutow.py
"""Składa złote zrzuty w jeden arkusz z podpisami, żeby obejrzeć cały zestaw jednym Read.

Uruchamiaj przez python-ocena (ma Pillow): python-ocena arkusz-zrzutow.py KATALOG_PNG WYNIK.png [--kolumn 4] [--wys 700]
Zrzuty ułożone są według nazw plików; wszystkie skalowane do tej samej wysokości.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    arg = sys.argv[1:]
    if len(arg) < 2:
        print(__doc__)
        return 2
    kat, wynik = Path(arg[0]), Path(arg[1])
    kolumn = int(arg[arg.index("--kolumn") + 1]) if "--kolumn" in arg else 4
    wys = int(arg[arg.index("--wys") + 1]) if "--wys" in arg else 700
    pliki = sorted(kat.glob("*.png"))
    if not pliki:
        print(f"brak PNG w {kat}", file=sys.stderr)
        return 2
    miniatury = []
    for p in pliki:
        im = Image.open(p).convert("RGB")
        szer = max(1, round(im.width * wys / im.height))
        miniatury.append((p.stem, im.resize((szer, wys), Image.LANCZOS)))
    margines, podpis = 24, 34
    wiersze = [miniatury[i:i + kolumn] for i in range(0, len(miniatury), kolumn)]
    szer_arkusza = max(sum(m.width + margines for _, m in w) + margines for w in wiersze)
    arkusz = Image.new("RGB", (szer_arkusza, len(wiersze) * (wys + podpis + margines) + margines), (128, 128, 128))
    rys = ImageDraw.Draw(arkusz)
    try:
        kroj_pisma = ImageFont.truetype("/danaco-nexus/danaco-programs/zasoby/kroje/Inter[opsz,wght].ttf", 20)
    except OSError:
        kroj_pisma = ImageFont.load_default()
    y = margines
    for w in wiersze:
        x = margines
        for nazwa, m in w:
            rys.text((x, y), nazwa, fill=(255, 255, 255), font=kroj_pisma)
            arkusz.paste(m, (x, y + podpis))
            x += m.width + margines
        y += wys + podpis + margines
    arkusz.save(wynik)
    print(f"{wynik} {arkusz.width}x{arkusz.height} ({len(pliki)} zrzutów)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter` · danaco-id-0940 · plik `scripts/arkusz-zrzutow.py`
