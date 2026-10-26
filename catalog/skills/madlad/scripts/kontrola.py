#!/usr/bin/env python3
# skill: madlad
# danaco-id: danaco-id-0415
# program: madlad
# plik: scripts/kontrola.py
"""Kontrola przed i po tłumaczeniu madlad, bo program przy błędach kończy się kodem 0.

Użycie:
  kontrola.py kod pl                 czy kod języka docelowego istnieje w słowniku modelu (kod 0 albo 2)
  kontrola.py wynik WEJ.txt WYJ.txt  liczba wierszy, puste wiersze, powtórzone połowy wiersza (kod 0 albo 2)
Słownik kodów: shared_vocabulary.json modelu (493 znaczniki <2kod>); katalog modelu z MADLAD_MODEL.
"""
import json
import os
import sys

MODEL = os.environ.get("MADLAD_MODEL", "/danaco-nexus/danaco-programs/models/dokumenty/madlad400-3b-mt-ct2-int8")


def kod(jezyk):
    with open(os.path.join(MODEL, "shared_vocabulary.json"), encoding="utf-8") as plik:
        slownik = set(json.load(plik))
    if f"<2{jezyk}>" in slownik:
        print(f"kod {jezyk}: jest")
        return 0
    podobne = sorted(t[2:-1] for t in slownik if t.startswith(f"<2{jezyk[:2]}") and t.endswith(">"))
    print(f"kod {jezyk}: brak; podobne: {', '.join(podobne) or '-'}")
    return 2


def wynik(wejscie, wyjscie):
    with open(wejscie, encoding="utf-8") as plik:
        we = plik.read().splitlines()
    with open(wyjscie, encoding="utf-8") as plik:
        wy = plik.read().splitlines()
    problemy = []
    if len(we) != len(wy):
        problemy.append(f"wierszy wejścia {len(we)}, wyjścia {len(wy)}")
    for nr, (a, b) in enumerate(zip(we, wy), 1):
        if a.strip() and not b.strip():
            problemy.append(f"wiersz {nr}: puste tłumaczenie")
        polowa = len(b) // 2
        if polowa > 10 and b[:polowa].strip() == b[polowa:].strip():
            problemy.append(f"wiersz {nr}: tłumaczenie powtórzone dwa razy")
    for opis in problemy:
        print(opis)
    print("wynik: " + ("do sprawdzenia" if problemy else "bez uwag"))
    return 2 if problemy else 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "kod":
        sys.exit(kod(sys.argv[2]))
    if len(sys.argv) == 4 and sys.argv[1] == "wynik":
        sys.exit(wynik(sys.argv[2], sys.argv[3]))
    sys.exit("użycie: kontrola.py kod JĘZYK | kontrola.py wynik WEJ.txt WYJ.txt")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `madlad` · danaco-id-0415 · plik `scripts/kontrola.py`
