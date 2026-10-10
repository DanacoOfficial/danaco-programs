#!/usr/bin/env python3
# skill: mypyc
# danaco-id: danaco-id-0792
# program: mypyc
# plik: scripts/porownaj.py
"""Porównuje wynik i czas tej samej funkcji z modułu skompilowanego i z czystego Pythona.

Użycie: porownaj.py MODUL_SKOMPILOWANY MODUL_CZYSTY FUNKCJA ARGUMENT_CALKOWITY
Kod wyjścia 1, gdy wyniki się różnią albo moduł skompilowany nie jest rozszerzeniem .so.
"""
import importlib
import os
import sys
import time


def zmierz(funkcja, argument):
    poczatek = time.perf_counter()
    wynik = funkcja(argument)
    return wynik, time.perf_counter() - poczatek


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    sys.path.insert(0, os.getcwd())
    modul_c = importlib.import_module(sys.argv[1])
    modul_py = importlib.import_module(sys.argv[2])
    nazwa, argument = sys.argv[3], int(sys.argv[4])
    if not modul_c.__file__.endswith(".so"):
        sys.exit(f"{sys.argv[1]} wczytany ze źródła {modul_c.__file__}, nie z .so")
    wynik_c, czas_c = zmierz(getattr(modul_c, nazwa), argument)
    wynik_py, czas_py = zmierz(getattr(modul_py, nazwa), argument)
    print(f"skompilowany: {czas_c:.4f} s, czysty Python: {czas_py:.4f} s")
    if wynik_c != wynik_py:
        sys.exit(f"wyniki różne: {wynik_c!r} != {wynik_py!r}")
    print(f"wyniki zgodne: {wynik_c!r}; przyspieszenie {czas_py / max(czas_c, 1e-9):.1f}x")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mypyc` · danaco-id-0792 · plik `scripts/porownaj.py`
