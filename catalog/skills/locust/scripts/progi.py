#!/usr/bin/env python3
# skill: locust
# danaco-id: danaco-id-1036
# program: locust
# plik: scripts/progi.py
"""Sprawdza progi wydajności na pliku CSV z wynikami Locust.

Użycie: progi.py PREFIKS [--p95 MS] [--p99 MS] [--bledy PROCENT] [--rps-min N]
PREFIKS to wartość --csv (np. wyniki/locust); czytany jest plik PREFIKS_stats.csv, wiersz Aggregated.
Kod wyjścia: 0 progi spełnione, 1 naruszenie progu, 2 błąd użycia lub brak danych.
"""
import argparse
import csv
import sys


def wczytaj_podsumowanie(prefiks):
    sciezka = f"{prefiks}_stats.csv"
    try:
        with open(sciezka, newline="", encoding="utf-8") as plik:
            for wiersz in csv.DictReader(plik):
                if wiersz["Name"] == "Aggregated":
                    return wiersz
    except OSError as blad:
        sys.exit(f"BŁĄD: nie można odczytać {sciezka}: {blad}")
    sys.exit(f"BŁĄD: brak wiersza Aggregated w {sciezka}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("prefiks")
    parser.add_argument("--p95", type=float, help="największy dopuszczalny czas p95 w ms")
    parser.add_argument("--p99", type=float, help="największy dopuszczalny czas p99 w ms")
    parser.add_argument("--bledy", type=float, help="największy dopuszczalny odsetek błędów w procentach")
    parser.add_argument("--rps-min", type=float, help="najmniejsza dopuszczalna liczba żądań na sekundę")
    argumenty = parser.parse_args()

    podsumowanie = wczytaj_podsumowanie(argumenty.prefiks)
    zadania = float(podsumowanie["Request Count"])
    if zadania == 0:
        sys.exit("BŁĄD: test nie wykonał żadnego żądania")
    odsetek_bledow = 100.0 * float(podsumowanie["Failure Count"]) / zadania
    pomiary = {
        "p95": (float(podsumowanie["95%"]), argumenty.p95, "ms", True),
        "p99": (float(podsumowanie["99%"]), argumenty.p99, "ms", True),
        "błędy": (odsetek_bledow, argumenty.bledy, "%", True),
        "rps": (float(podsumowanie["Requests/s"]), argumenty.rps_min, "żądań/s", False),
    }

    naruszenia = 0
    for nazwa, (wartosc, prog, jednostka, gorne) in pomiary.items():
        if prog is None:
            continue
        naruszony = wartosc > prog if gorne else wartosc < prog
        znak = "<=" if gorne else ">="
        stan = "NARUSZENIE" if naruszony else "ok"
        print(f"{stan}: {nazwa} {wartosc:.2f} {jednostka}, wymagane {znak} {prog:g}")
        naruszenia += int(naruszony)

    if naruszenia:
        sys.exit(1)
    print("progi spełnione")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `locust` · danaco-id-1036 · plik `scripts/progi.py`
