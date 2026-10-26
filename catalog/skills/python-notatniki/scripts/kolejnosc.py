#!/danaco-nexus/danaco-programs/code/python-notatniki/srodowisko/bin/python
# skill: python-notatniki
# danaco-id: danaco-id-0200
# program: python-notatniki
# plik: scripts/kolejnosc.py
"""Sprawdza, czy notatnik wykonano od zera w kolejności: liczniki komórek kodu 1, 2, 3… bez luk i powtórzeń.

Użycie: kolejnosc.py NOTATNIK.ipynb
Kod 0 — kolejność poprawna. Kod 1 — niepewny stan: liczniki z luką albo powtórzeniem oznaczają, że ktoś
wykonywał komórki ręcznie w innej kolejności i wynik może zależeć od komórek, których już nie ma.
Taki notatnik wykonaj od nowa (papermill), zanim zaufasz jego wynikom. Puste komórki kodu są pomijane.
"""
import sys

import nbformat


def liczniki(sciezka):
    nb = nbformat.read(sciezka, as_version=4)
    return [c.execution_count for c in nb.cells if c.cell_type == "code" and c.source.strip()]


def ocena(numery):
    if not numery:
        return True, "brak komórek kodu"
    if any(n is None for n in numery):
        niewykonane = sum(1 for n in numery if n is None)
        return False, f"{niewykonane} komórek kodu bez wykonania"
    if numery != list(range(1, len(numery) + 1)):
        return False, "liczniki z luką albo powtórzeniem"
    return True, "wykonany od zera"


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: kolejnosc.py NOTATNIK.ipynb")
    try:
        numery = liczniki(sys.argv[1])
    except (OSError, nbformat.reader.NotJSONError) as blad:
        print(f"nie można odczytać notatnika: {blad}", file=sys.stderr)
        sys.exit(2)
    poprawna, powod = ocena(numery)
    werdykt = "OK" if poprawna else "NIEPEWNY STAN: wykonaj od nowa"
    print("kolejność wykonania:", numery, werdykt, f"({powod})")
    sys.exit(0 if poprawna else 1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-notatniki` · danaco-id-0200 · plik `scripts/kolejnosc.py`
