#!/usr/bin/env python3
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/porownaj-pomiary.py
# Porównuje dwa pomiary z pomiar.py (przed i po poprawce): stosunek, rozrzut i werdykt, czy różnica wykracza poza szum.
# Użycie: porownaj-pomiary.py PRZED.json PO.json
# Perf podaje błąd średniej w procentach; różnica jest istotna, gdy przekracza dwukrotność łącznego błędu obu średnich.
import json
import math
import sys

METRYKI = [
    ("duration_time", "czas zegarowy", 1e-6, "ms"),
    ("task-clock", "czas procesora", 1.0, "ms"),
    ("cycles", "cykle", 1e-6, "mln"),
    ("instructions", "instrukcje", 1e-6, "mln"),
    ("cache-misses", "chybienia pamięci podręcznej", 1e-6, "mln"),
    ("context-switches", "przełączenia kontekstu", 1.0, ""),
    ("page-faults", "błędy stron", 1.0, ""),
]


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    przed, po = wczytaj(sys.argv[1]), wczytaj(sys.argv[2])
    print(f"{'metryka':<30}{'przed':>14}{'po':>14}{'zysk':>10}  werdykt")
    for klucz, nazwa, skala, jednostka in METRYKI:
        a, b = przed["metryki"].get(klucz), po["metryki"].get(klucz)
        if not a or not b:
            continue
        wa, wb = a["srednia"] * skala, b["srednia"] * skala
        blad_a, blad_b = wa * a["blad_proc"] / 100, wb * b["blad_proc"] / 100
        szum = 2 * math.hypot(blad_a, blad_b)
        zysk = f"{wa / wb:.1f}x" if wb else "brak"
        if wb and 0.95 <= wa / wb <= 1.05:
            werdykt = "bez zmiany"
        else:
            werdykt = "istotna" if abs(wa - wb) > szum else "w granicach szumu"
        print(f"{nazwa:<30}{wa:>11,.1f} {jednostka:<2}{wb:>11,.1f} {jednostka:<2}{zysk:>10}  {werdykt}")
    pa, pb = przed["pochodne"], po["pochodne"]
    print(f"IPC: {pa['ipc']:.2f} -> {pb['ipc']:.2f}; chybienia/1000 instr.: {pa['chybienia_na_tysiac_instrukcji']:.1f} -> {pb['chybienia_na_tysiac_instrukcji']:.1f}")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/porownaj-pomiary.py`
