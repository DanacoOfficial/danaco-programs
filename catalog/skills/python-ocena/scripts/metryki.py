#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/metryki.py
"""Metryki pyiqa bez wzorca dla listy obrazów; każda metryka ładowana raz, wynik TSV na stdout."""
import argparse
import contextlib
import sys

import pyiqa


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obrazy", nargs="+")
    parser.add_argument("--metryki", default="niqe,brisque", help="nazwy pyiqa po przecinku")
    args = parser.parse_args()
    nazwy = [n.strip() for n in args.metryki.split(",") if n.strip()]
    wyniki = {}
    for nazwa in nazwy:
        try:
            with contextlib.redirect_stdout(sys.stderr):
                metryka = pyiqa.create_metric(nazwa, device="cpu")
        except Exception as blad:
            sys.exit(f"metryka {nazwa}: {blad}")
        kierunek = "niżej lepiej" if metryka.lower_better else "wyżej lepiej"
        print(f"# {nazwa}: {kierunek}", file=sys.stderr)
        wyniki[nazwa] = {o: float(metryka(o)) for o in args.obrazy}
    print("plik\t" + "\t".join(nazwy))
    for obraz in args.obrazy:
        print(obraz + "\t" + "\t".join(f"{wyniki[n][obraz]:.2f}" for n in nazwy))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id-0985 · plik `scripts/metryki.py`
