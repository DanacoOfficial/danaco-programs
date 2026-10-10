#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/zgodnosc-z-opisem.py
"""ImageReward offline: zgodność obrazów z opisem po angielsku (ok. -3…+3, wyżej lepiej), wynik TSV."""
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import ImageReward  # noqa: E402

MODELE = "/danaco-nexus/danaco-programs/modele/ocena/imagereward"


def main():
    if len(sys.argv) < 3:
        sys.exit('Użycie: python-ocena zgodnosc-z-opisem.py "opis po angielsku" OBRAZ…')
    opis = sys.argv[1]
    model = ImageReward.load(f"{MODELE}/ImageReward.pt", med_config=f"{MODELE}/med_config.json", device="cpu")
    for obraz in sys.argv[2:]:
        print(f"{obraz}\t{model.score(opis, obraz):.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id-0985 · plik `scripts/zgodnosc-z-opisem.py`
