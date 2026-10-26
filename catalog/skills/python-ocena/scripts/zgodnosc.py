#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/zgodnosc.py
"""Zgodność obrazów z opisami po angielsku: ImageReward, HPSv2.1 i podobieństwo CLIP ViT-L/14, modele wczytywane po kolei.

Użycie: python-ocena zgodnosc.py PARY.tsv [--modele ir,hps,clip]
PARY.tsv: wiersze "plik<TAB>opis"; ten sam plik z różnymi opisami jest dozwolony.
Wynik TSV: plik, opis, ir (≈ −3…+3), hps (≈ 0…0,4), clip (cosinus 0…1). Progi: references/progi.md.
"""
import gc
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import torch  # noqa: E402
from PIL import Image  # noqa: E402

MODELE = "/danaco-nexus/danaco-programs/models/ocena"


def rgb(sciezka):
    return Image.open(sciezka).convert("RGB")


def policz_ir(pary):
    import ImageReward

    model = ImageReward.load(f"{MODELE}/imagereward/ImageReward.pt", med_config=f"{MODELE}/imagereward/med_config.json", device="cpu")
    wynik = []
    for plik, opis in pary:
        wynik.append(float(model.score(opis, plik)))
    del model
    return wynik


def policz_hps(pary):
    from hpsv2 import img_score

    wynik = []
    for plik, opis in pary:
        wynik.append(float(img_score.score(rgb(plik), opis, cp=f"{MODELE}/hpsv2/HPS_v2.1_compressed.pt", hps_version="v2.1")[0]))
    return wynik


def policz_clip(pary):
    import clip

    model, przygotuj = clip.load("ViT-L/14", device="cpu", download_root=f"{MODELE}/clip-vit-l-14")
    wynik = []
    for plik, opis in pary:
        with torch.no_grad():
            obraz = model.encode_image(przygotuj(rgb(plik)).unsqueeze(0)).float()
            tekst = model.encode_text(clip.tokenize([opis], truncate=True)).float()
            wynik.append(float(torch.nn.functional.cosine_similarity(obraz, tekst).item()))
    del model
    return wynik


FUNKCJE = {"ir": policz_ir, "hps": policz_hps, "clip": policz_clip}


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    nazwy = ["ir", "hps", "clip"]
    if "--modele" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--modele") + 1]
        argumenty.remove(wartosc)
        nazwy = [n for n in wartosc.split(",") if n]
    if len(argumenty) != 1 or any(n not in FUNKCJE for n in nazwy):
        sys.exit("Użycie: python-ocena zgodnosc.py PARY.tsv [--modele ir,hps,clip]")
    pary = [tuple(w.rstrip("\n").split("\t", 1)) for w in open(argumenty[0], encoding="utf-8") if "\t" in w]
    wyniki = {}
    for nazwa in nazwy:
        wyniki[nazwa] = FUNKCJE[nazwa](pary)
        gc.collect()
    print("plik\topis\t" + "\t".join(nazwy))
    for i, (plik, opis) in enumerate(pary):
        print(f"{plik}\t{opis}\t" + "\t".join(f"{wyniki[n][i]:.3f}" for n in nazwy))


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/zgodnosc.py`
