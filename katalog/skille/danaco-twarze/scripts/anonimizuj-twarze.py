# skill: danaco-twarze · danaco-id: danaco-id-0098 · program: danaco-twarze · plik: scripts/anonimizuj-twarze.py
"""Wykrywa twarze (RetinaFace z facexlib, wagi z dysku) i trwale je zamazuje albo zamalowuje.

Użycie: danaco-twarze anonimizuj-twarze.py WEJŚCIE WYJŚCIE [--prog 0.97] [--margines 0.15] [--prostokat]
Wypisuje liczbę twarzy i ramki z pewnością. Kod 0 — zapisano wynik; 2 — nie wykryto żadnej twarzy.
"""
import argparse
import sys

import cv2
import torch
from facexlib.detection import init_detection_model


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wejscie")
    p.add_argument("wyjscie")
    p.add_argument("--prog", type=float, default=0.97, help="minimalna pewność detekcji")
    p.add_argument("--margines", type=float, default=0.15, help="poszerzenie ramki o ułamek jej rozmiaru")
    p.add_argument("--prostokat", action="store_true", help="zamaluj jednolitym kolorem zamiast rozmycia")
    a = p.parse_args()
    obraz = cv2.imread(a.wejscie, cv2.IMREAD_COLOR)
    if obraz is None:
        print(f"{a.wejscie}: nie da się odczytać obrazu", file=sys.stderr)
        return 1
    detektor = init_detection_model("retinaface_resnet50", half=False, device="cpu",
                                    model_rootpath="/danaco-nexus/danaco-programs/modele/twarze")
    with torch.no_grad():
        ramki = detektor.detect_faces(obraz, a.prog)
    wys, szer = obraz.shape[:2]
    print(f"twarzy: {len(ramki)}")
    for r in ramki:
        x1, y1, x2, y2 = (float(v) for v in r[:4])
        dx, dy = (x2 - x1) * a.margines, (y2 - y1) * a.margines
        x1, y1 = max(0, int(x1 - dx)), max(0, int(y1 - dy))
        x2, y2 = min(szer, int(x2 + dx)), min(wys, int(y2 + dy))
        print(f"  ramka {x1},{y1},{x2},{y2} pewność {float(r[4]):.3f}")
        if a.prostokat:
            obraz[y1:y2, x1:x2] = (128, 128, 128)
        else:
            obraz[y1:y2, x1:x2] = cv2.GaussianBlur(obraz[y1:y2, x1:x2], (0, 0), sigmaX=max(8, (x2 - x1) / 4))
    cv2.imwrite(a.wyjscie, obraz)
    return 0 if len(ramki) else 2


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-twarze` · danaco-id-0098 · plik `scripts/anonimizuj-twarze.py`
