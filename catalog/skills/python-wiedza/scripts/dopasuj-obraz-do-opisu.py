# skill: python-wiedza
# danaco-id: danaco-id-0046
# program: python-wiedza
# plik: scripts/dopasuj-obraz-do-opisu.py
"""Oś obrazu CLIP: dopasowuje każdy obraz do najlepszego opisu tekstowego.

Użycie: python-wiedza dopasuj-obraz-do-opisu.py --obrazy A.png B.png --opisy "opis 1" "opis 2"
Wypisuje po wierszu na obraz: „plik<TAB>najlepszy opis<TAB>prawdopodobieństwo”.
Model: openai/clip-vit-large-patch14 w katalogu modeli, ładowany z dysku (tryb offline).
"""
import argparse

import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

KATALOG_MODELU = "/danaco-nexus/danaco-programs/models/obraz/clip-vit-large-patch14"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--obrazy", nargs="+", required=True)
    parser.add_argument("--opisy", nargs="+", required=True)
    argumenty = parser.parse_args()

    torch.set_num_threads(8)
    model = CLIPModel.from_pretrained(KATALOG_MODELU, local_files_only=True).eval()
    procesor = CLIPProcessor.from_pretrained(KATALOG_MODELU, local_files_only=True)

    obrazy = [Image.open(sciezka).convert("RGB") for sciezka in argumenty.obrazy]
    wejscie = procesor(text=argumenty.opisy, images=obrazy, return_tensors="pt", padding=True)
    with torch.no_grad():
        prawdopodobienstwa = model(**wejscie).logits_per_image.softmax(dim=1)

    for sciezka, wiersz in zip(argumenty.obrazy, prawdopodobienstwa):
        indeks = int(wiersz.argmax())
        print(f"{sciezka}\t{argumenty.opisy[indeks]}\t{float(wiersz[indeks]):.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wiedza` · danaco-id-0046 · plik `scripts/dopasuj-obraz-do-opisu.py`
