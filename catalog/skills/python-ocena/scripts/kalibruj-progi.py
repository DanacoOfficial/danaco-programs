#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/kalibruj-progi.py
"""Wyznaczenie progu miary z dwóch zbiorów: wzorcowo dobrych i znanych jako słabe materiałów tego samego rodzaju.

Użycie: python-ocena kalibruj-progi.py DOBRE.tsv SLABE.tsv [--przepusc 0.95]
DOBRE.tsv i SLABE.tsv to tabele TSV z nagłówkiem (pierwsza kolumna: nazwa pliku, kolejne: miary liczbowe),
np. wynik scripts/metryki.py albo scripts/ocena-ekranu.py. Dla każdej miary: kierunek, AUC, próg przepuszczający
zadany udział dobrych (domyślnie 95%) i udział słabych odrzuconych tym progiem. Puste pola są pomijane.
Wynik TSV: miara, kierunek, auc, prog, odrzuca_slabych, dobrych_n, slabych_n. Kod wyjścia: 0, 2 błąd użycia.
"""
import csv
import sys

import numpy as np


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        czytnik = csv.DictReader((w for w in plik if "\t" in w), delimiter="\t")
        wiersze = list(czytnik)
        kolumny = czytnik.fieldnames[1:]
    wynik = {}
    for k in kolumny:
        wartosci = []
        for w in wiersze:
            try:
                wartosci.append(float(w[k].replace(",", ".")))
            except (ValueError, AttributeError):
                continue
        if wartosci:
            wynik[k] = np.array(wartosci)
    return wynik


def auc(dobre, slabe):
    wiecej = (dobre[:, None] > slabe[None, :]).mean() + 0.5 * (dobre[:, None] == slabe[None, :]).mean()
    return float(wiecej)


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    przepusc = 0.95
    if "--przepusc" in sys.argv:
        wartosc = sys.argv[sys.argv.index("--przepusc") + 1]
        argumenty.remove(wartosc)
        przepusc = float(wartosc)
    if len(argumenty) != 2:
        sys.exit("Użycie: python-ocena kalibruj-progi.py DOBRE.tsv SLABE.tsv [--przepusc 0.95]")
    dobre, slabe = wczytaj(argumenty[0]), wczytaj(argumenty[1])
    print("miara\tkierunek\tauc\tprog\todrzuca_slabych\tdobrych_n\tslabych_n")
    for miara in dobre:
        if miara not in slabe:
            continue
        d, s = dobre[miara], slabe[miara]
        a = auc(d, s)
        wyzej_lepiej = a >= 0.5
        if wyzej_lepiej:
            prog = float(np.percentile(d, 100 * (1 - przepusc)))
            odrzuca = float((s < prog).mean())
        else:
            prog = float(np.percentile(d, 100 * przepusc))
            odrzuca = float((s > prog).mean())
        kierunek = "wyżej lepiej" if wyzej_lepiej else "niżej lepiej"
        print(f"{miara}\t{kierunek}\t{max(a, 1 - a):.2f}\t{prog:.3f}\t{odrzuca:.2f}\t{len(d)}\t{len(s)}")


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/kalibruj-progi.py`
