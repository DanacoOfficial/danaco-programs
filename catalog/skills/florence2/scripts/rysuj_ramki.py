#!/usr/bin/env python3
# skill: florence2
# danaco-id: danaco-id-0034
# program: florence2
# plik: scripts/rysuj_ramki.py
"""Rysuje ramki z wyniku florence2 (od, fraza, regiony, ocr-ramki) na obrazie - podglad do kontroli.

  florence2 zdjecie.jpg --zadanie od > od.json
  /danaco-nexus/danaco-programs/images/python-obrazy/srodowisko/bin/python rysuj_ramki.py zdjecie.jpg od.json podglad.png

Obsluguje oba ksztalty wyniku: {"bboxes": [[x1,y1,x2,y2]], "labels": [...]}
oraz {"quad_boxes": [[x1,y1,...,x4,y4]], "labels": [...]} (ocr-ramki).
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

obraz, plik_json, wyjscie = sys.argv[1:4]
d = json.loads(open(plik_json, encoding="utf-8").read().strip().splitlines()[-1])
img = Image.open(obraz).convert("RGB")
rys = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(11, img.width // 45))
except OSError:
    font = ImageFont.load_default()
etykiety = d.get("labels", [])
ramki = d.get("bboxes") or d.get("quad_boxes") or []
for i, r in enumerate(ramki):
    et = (etykiety[i] if i < len(etykiety) else "").replace("</s>", "").strip()
    if len(r) == 4:
        rys.rectangle(r, outline=(255, 40, 40), width=2)
        x, y = r[0], r[1]
    else:
        pts = list(zip(r[0::2], r[1::2]))
        rys.polygon(pts, outline=(255, 40, 40))
        x, y = pts[0]
    if et:
        rys.text((x + 2, max(0, y - font.size - 2)), et, fill=(255, 40, 40), font=font)
img.save(wyjscie)
print(f"{len(ramki)} ramek -> {wyjscie}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `florence2` · danaco-id-0034 · plik `scripts/rysuj_ramki.py`
