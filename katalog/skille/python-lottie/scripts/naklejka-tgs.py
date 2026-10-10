#!/usr/bin/env python-lottie
# skill: python-lottie
# danaco-id: danaco-id-1163
# program: python-lottie
# plik: scripts/naklejka-tgs.py
"""Animacja Lottie → naklejka Telegram (.tgs) zgodna z wymaganiami + kontrola.

Użycie: python-lottie naklejka-tgs.py ANIM.json WYJ.tgs [--margines 0.06]
Wymagania Telegrama (animated stickers): płótno 512×512, 30 lub 60 fps, ≤ 3 s, plik .tgs ≤ 64 KB
(Lottie JSON w gzip), bez rastrów i wyrażeń. Skrypt dopasowuje animację do kwadratu 512 z
marginesem i wyśrodkowuje ją (warstwa-rodzic null ze skalą i przesunięciem), przycina do 3 s,
zaokrągla liczby i sprawdza wynik.
"""
import argparse
import gzip
import json
import os

from lottie import objects
from lottie.importers.core import import_lottie
from lottie.nvector import NVector

ap = argparse.ArgumentParser()
ap.add_argument("plik")
ap.add_argument("wyj")
ap.add_argument("--margines", type=float, default=0.06)
a = ap.parse_args()

an = import_lottie(a.plik)
W, H = an.width, an.height
s = 512 * (1 - 2 * a.margines) / max(W, H)
rodzic = objects.NullLayer()
rodzic.name = "dopasowanie"
rodzic.transform.anchor_point.value = NVector(W / 2, H / 2)
rodzic.transform.position.value = NVector(256, 256)
rodzic.transform.scale.value = NVector(s * 100, s * 100)
indeksy = [l.index for l in an.layers if l.index is not None]
rodzic.index = (max(indeksy) + 1) if indeksy else 1000
for l in an.layers:
    if l.parent_index is None:
        l.parent_index = rodzic.index
an.add_layer(rodzic)
rodzic.in_point, rodzic.out_point = an.in_point, an.out_point
an.width = an.height = 512
fps = 60 if an.frame_rate > 30 else 30
if fps != an.frame_rate:
    print(f"UWAGA: {an.frame_rate} fps → {fps} fps (zmiana tempa; lepiej przygotować animację w {fps} fps)")
an.frame_rate = fps
maks = an.in_point + 3 * fps
if an.out_point > maks:
    print(f"UWAGA: przycięto z {(an.out_point - an.in_point) / fps:.2f} s do 3 s")
    an.out_point = maks

d = an.to_dict()


def zaokr(o):
    if isinstance(o, float):
        r = round(o, 2)
        return int(r) if r == int(r) else r
    if isinstance(o, list):
        return [zaokr(v) for v in o]
    if isinstance(o, dict):
        return {k: zaokr(v) for k, v in o.items() if k != "nm"}
    return o


d = zaokr(d)
d["tgs"] = 1
with gzip.open(a.wyj, "wt", encoding="utf-8", compresslevel=9) as f:
    json.dump(d, f, separators=(",", ":"))
r = os.path.getsize(a.wyj)
txt = json.dumps(d)
bledy = []
if r > 64 * 1024:
    bledy.append(f"plik {r} B > 65 536 B")
if '"x":"' in txt.replace(' ', ''):
    bledy.append("wyrażenia (expressions)")
if any(x.get("p", "").startswith("data:") for x in d.get("assets", []) if isinstance(x, dict)):
    bledy.append("osadzone rastry")
print(f"{a.wyj}: {r} B, 512×512, {fps} fps, {(d['op'] - d['ip']) / fps:.2f} s, skala {s:.3f}")
print("OK – spełnia wymagania naklejki" if not bledy else "BŁĘDY: " + "; ".join(bledy))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lottie` · danaco-id-1163 · plik `scripts/naklejka-tgs.py`
