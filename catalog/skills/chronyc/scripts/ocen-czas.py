#!/usr/bin/env python3
# skill: chronyc
# danaco-id: danaco-id-1227
# program: chronyc
# plik: scripts/ocen-czas.py
"""Ocenia wynik 'chronyc -c tracking' ze stdin: odchylenie zegara, stratum, stan sekundy przestępnej.

Kod wyjścia: 0 norma, 1 odchylenie powyżej progu ostrzeżenia, 2 brak synchronizacji albo odchylenie powyżej 1 s.
Użycie: chronyc -c tracking | ocen-czas.py [--ostrzezenie-ms N]
"""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ostrzezenie-ms", type=float, default=100.0)
    args = parser.parse_args()
    wiersz = sys.stdin.readline().strip()
    pola = wiersz.split(",")
    if len(pola) < 14:
        print("brak wyniku chronyc -c tracking na wejściu", file=sys.stderr)
        sys.exit(3)
    zrodlo, stratum, offset, stan = pola[1], int(pola[2]), float(pola[4]), pola[13]
    print(f"źródło: {zrodlo}, stratum {stratum}, odchylenie {offset * 1000:+.3f} ms, stan: {stan}")
    if stan != "Normal" or stratum >= 16 or abs(offset) >= 1.0:
        print("ocena: zegar niezsynchronizowany albo odchylenie od 1 s — sprawdź źródła i dziennik chrony")
        sys.exit(2)
    if abs(offset) * 1000 >= args.ostrzezenie_ms:
        print(f"ocena: odchylenie powyżej {args.ostrzezenie_ms:g} ms — sprawdź źródła")
        sys.exit(1)
    print("ocena: zegar zsynchronizowany")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `chronyc` · danaco-id-1227 · plik `scripts/ocen-czas.py`
