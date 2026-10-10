#!/usr/bin/env python3
# skill: python-twarze
# danaco-id: danaco-id-0987
# program: python-twarze
# plik: scripts/wykryj-twarze.py
"""Wykrywa twarze RetinaFace (wagi lokalne); wypisuje ramki, opcjonalnie rozmywa twarze albo zapisuje wycinki."""
import argparse
import sys

import cv2
import torch
from facexlib.detection import init_detection_model

MODELE = "/danaco-nexus/danaco-programs/modele/twarze"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obraz")
    parser.add_argument("--prog", type=float, default=0.97, help="pewność detekcji (małe twarze: ok. 0.8)")
    parser.add_argument("--rozmyj", help="zapisz kopię z rozmytymi twarzami do tego pliku")
    parser.add_argument("--wycinki", help="prefiks plików z wycinkami twarzy (margines 30%%)")
    args = parser.parse_args()
    img = cv2.imread(args.obraz)
    if img is None:
        sys.exit(f"nie można wczytać obrazu: {args.obraz}")
    detektor = init_detection_model("retinaface_resnet50", half=False, device="cpu", model_rootpath=MODELE)
    with torch.no_grad():
        ramki = detektor.detect_faces(img, args.prog)
    h, w = img.shape[:2]
    print(f"twarzy: {len(ramki)}")
    for i, (x1, y1, x2, y2, pewnosc, *_) in enumerate(ramki):
        print(f"{i}\t{int(x1)},{int(y1)},{int(x2)},{int(y2)}\t{pewnosc:.2f}")
        if args.wycinki:
            m = 0.3 * max(x2 - x1, y2 - y1)
            a, b = max(int(x1 - m), 0), max(int(y1 - m), 0)
            c, d = min(int(x2 + m), w), min(int(y2 + m), h)
            cv2.imwrite(f"{args.wycinki}_{i}.png", img[b:d, a:c])
    if args.rozmyj:
        for x1, y1, x2, y2, *_ in ramki:
            a, b, c, d = (max(int(v), 0) for v in (x1, y1, x2, y2))
            img[b:d, a:c] = cv2.GaussianBlur(img[b:d, a:c], (0, 0), sigmaX=25)
        cv2.imwrite(args.rozmyj, img)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-twarze` · danaco-id-0987 · plik `scripts/wykryj-twarze.py`
