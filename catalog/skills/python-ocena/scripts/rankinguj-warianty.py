#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/rankinguj-warianty.py
"""Ranking serii wariantów obrazu z generatora względem siebie: miary techniczne i zgodność z krótkim opisem, wyniki jako odchylenia w serii.

Użycie: python-ocena rankinguj-warianty.py OBRAZ OBRAZ … --opis "krótki opis po angielsku" [--bez-zgodnosci]
Dla każdej miary liczy odchylenie standardowe od średniej serii (z: NIQE ze znakiem odwróconym), łączny wynik to średnia z miar technicznych (NIQE, MUSIQ, CLIP-IQA)
i podwójnie ważona średnia z miar zgodności (ImageReward, CLIP). Wymaga co najmniej 4 obrazów. Kolumna pozycja jest od najlepszego; „slaby” to dolny kwartyl serii.
Progi bezwzględne dla fotografii nie są tu werdyktem (references/ocena-obrazow.md). Kod wyjścia: 0, 2 błąd użycia.
"""
import importlib.util
import os
import sys
import tempfile

import numpy as np

KATALOG = os.path.dirname(os.path.abspath(__file__))


def zaladuj(nazwa, plik):
    specyfikacja = importlib.util.spec_from_file_location(nazwa, os.path.join(KATALOG, plik))
    modul = importlib.util.module_from_spec(specyfikacja)
    specyfikacja.loader.exec_module(modul)
    return modul


def odchylenia(wartosci, w_gore=True):
    a = np.array(wartosci, dtype=float)
    z = (a - a.mean()) / (a.std() or 1.0)
    return z if w_gore else -z


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    opis = None
    if "--opis" in sys.argv:
        opis = sys.argv[sys.argv.index("--opis") + 1]
        argumenty.remove(opis)
    bez_zgodnosci = "--bez-zgodnosci" in sys.argv
    if len(argumenty) < 4 or (opis is None and not bez_zgodnosci):
        sys.exit('Użycie: python-ocena rankinguj-warianty.py OBRAZ OBRAZ OBRAZ OBRAZ … --opis "opis po angielsku" [--bez-zgodnosci]')
    obrazy = zaladuj("ocena_obrazu", "ocena-obrazu.py")
    kolumny = {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
        pliki = obrazy.zmniejsz(argumenty, 640, katalog)
        for nazwa in ("niqe", "musiq", "clipiqa"):
            wynik = obrazy.licz(nazwa, argumenty, pliki)
            kolumny[nazwa] = [wynik[o] for o in argumenty]
    z_techniczne = [odchylenia(kolumny["niqe"], False), odchylenia(kolumny["musiq"]), odchylenia(kolumny["clipiqa"])]
    wynik = np.mean(z_techniczne, axis=0)
    if not bez_zgodnosci:
        zgodnosc = zaladuj("zgodnosc", "zgodnosc.py")
        pary = [(o, opis) for o in argumenty]
        kolumny["ir"] = zgodnosc.policz_ir(pary)
        kolumny["clip"] = zgodnosc.policz_clip(pary)
        z_zgodnosci = (odchylenia(kolumny["ir"]) + odchylenia(kolumny["clip"])) / 2
        wynik = (wynik + 2 * z_zgodnosci) / 3
    kolejnosc = np.argsort(-wynik)
    prog_slabych = np.percentile(wynik, 25)
    nazwy = list(kolumny)
    print("pozycja\tplik\t" + "\t".join(nazwy) + "\twynik_z\twerdykt")
    for pozycja, i in enumerate(kolejnosc, 1):
        print(f"{pozycja}\t{argumenty[i]}\t" + "\t".join(f"{kolumny[n][i]:.2f}" for n in nazwy)
              + f"\t{wynik[i]:.2f}\t{'slaby' if wynik[i] <= prog_slabych else 'ok'}")


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/rankinguj-warianty.py`
