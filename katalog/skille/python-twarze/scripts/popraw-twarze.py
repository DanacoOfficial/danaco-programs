#!/usr/bin/env python3
# skill: python-twarze
# danaco-id: danaco-id-0987
# program: python-twarze
# plik: scripts/popraw-twarze.py
"""Poprawia rozmyte twarze GFPGAN 1.4 (wagi lokalne) i wkleja je w zdjęcie; tło bez zmian."""
import sys

import cv2
from gfpgan import GFPGANer

WAGI = "/danaco-nexus/danaco-programs/modele/twarze/GFPGANv1.4.pth"


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit("Użycie: python-twarze popraw-twarze.py WEJŚCIE WYJŚCIE [SKALA=1]")
    img = cv2.imread(sys.argv[1])
    if img is None:
        sys.exit(f"nie można wczytać obrazu: {sys.argv[1]}")
    skala = int(sys.argv[3]) if len(sys.argv) == 4 else 1
    model = GFPGANer(model_path=WAGI, upscale=skala, arch="clean", channel_multiplier=2, bg_upsampler=None)
    _, twarze, wynik = model.enhance(img, has_aligned=False, paste_back=True)
    if not twarze:
        sys.exit("nie wykryto twarzy — wynik nie został zapisany")
    cv2.imwrite(sys.argv[2], wynik)
    print(f"poprawionych twarzy: {len(twarze)}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-twarze` · danaco-id-0987 · plik `scripts/popraw-twarze.py`
