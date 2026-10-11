#!/usr/bin/env python3
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/porownaj-profile.py
# Różnica dwóch profili w formacie zwiniętych stosów: waga własna funkcji przed i po, zmiana i funkcje, które zniknęły albo się pojawiły.
# Użycie: porownaj-profile.py PRZED.folded PO.folded [--ile N]
# Wagi są porównywalne tylko przy tym samym obciążeniu i częstotliwości próbkowania; udział procentowy liczony jest osobno dla każdego profilu.
import argparse
from collections import defaultdict


def wczytaj(sciezka):
    wlasne, suma = defaultdict(int), 0
    with open(sciezka, encoding="utf-8", errors="replace") as plik:
        for wiersz in plik:
            wiersz = wiersz.rstrip("\n")
            if " " not in wiersz:
                continue
            stos, waga = wiersz.rsplit(" ", 1)
            if waga.isdigit():
                wlasne[stos.split(";")[-1]] += int(waga)
                suma += int(waga)
    return wlasne, suma


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("przed")
    parser.add_argument("po")
    parser.add_argument("--ile", type=int, default=8)
    argumenty = parser.parse_args()
    (a, suma_a), (b, suma_b) = wczytaj(argumenty.przed), wczytaj(argumenty.po)
    if not suma_a or not suma_b:
        raise SystemExit("jeden z profili jest pusty")
    print(f"łączna waga: przed {suma_a:,}, po {suma_b:,}, stosunek {suma_a / suma_b:.1f}x")
    print(f"{'przed %':>8}{'po %':>8}{'waga przed':>16}{'waga po':>16}  funkcja")
    kolejnosc = sorted(set(a) | set(b), key=lambda k: abs(a.get(k, 0) - b.get(k, 0)), reverse=True)
    for ramka in kolejnosc[: argumenty.ile]:
        stan = "  [zniknęła]" if ramka not in b else "  [nowa]" if ramka not in a else ""
        print(f"{100 * a.get(ramka, 0) / suma_a:>8.1f}{100 * b.get(ramka, 0) / suma_b:>8.1f}{a.get(ramka, 0):>16,}{b.get(ramka, 0):>16,}  {ramka}{stan}")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/porownaj-profile.py`
