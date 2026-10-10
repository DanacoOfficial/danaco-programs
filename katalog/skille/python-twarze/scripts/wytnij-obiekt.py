# skill: python-twarze
# danaco-id: danaco-id-0987
# program: python-twarze
# plik: scripts/wytnij-obiekt.py
"""Wycina obiekt wskazany punktem modelem MobileSAM (typ vit_t) i zapisuje maskę oraz wycinek z alfa.

Użycie: python-twarze wytnij-obiekt.py OBRAZ X Y WYNIK.png
OBRAZ: plik rastrowy; X, Y: punkt wewnątrz obiektu w pikselach obrazu.
Zapisuje WYNIK.png (obraz z kanałem alfa poza obiektem) i WYNIK.maska.png (czarno-biała maska),
wypisuje „piksele maski: N”. Wagi: modele/obraz/mobilesam/mobile_sam.pt.
"""
import argparse
import warnings

import cv2
import numpy as np
import torch
from mobile_sam import SamPredictor, sam_model_registry

WAGI = "/danaco-nexus/danaco-programs/modele/obraz/mobilesam/mobile_sam.pt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obraz")
    parser.add_argument("x", type=int)
    parser.add_argument("y", type=int)
    parser.add_argument("wynik")
    argumenty = parser.parse_args()

    obraz = cv2.imread(argumenty.obraz, cv2.IMREAD_COLOR)
    if obraz is None:
        raise SystemExit(f"nie odczytano obrazu: {argumenty.obraz}")

    torch.set_num_threads(4)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = sam_model_registry["vit_t"](checkpoint=WAGI)
    model.eval()
    predyktor = SamPredictor(model)
    predyktor.set_image(cv2.cvtColor(obraz, cv2.COLOR_BGR2RGB))
    maski, _, _ = predyktor.predict(
        point_coords=np.array([[argumenty.x, argumenty.y]]),
        point_labels=np.array([1]),
        multimask_output=False,
    )
    maska = maski[0].astype(np.uint8) * 255

    z_alfa = cv2.cvtColor(obraz, cv2.COLOR_BGR2BGRA)
    z_alfa[:, :, 3] = maska
    cv2.imwrite(argumenty.wynik, z_alfa)
    cv2.imwrite(argumenty.wynik.replace(".png", ".maska.png"), maska)
    print(f"piksele maski: {int((maska > 0).sum())}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-twarze` · danaco-id-0987 · plik `scripts/wytnij-obiekt.py`
