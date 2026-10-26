#!/usr/bin/env python3
# skill: danaco-diagnostic
# danaco-id: danaco-id-1221
# program: danaco-diagnostic
# plik: scripts/trend-stanu.py
"""Opis trendu z ostatniej godziny: początek, koniec, zakres i nachylenie na 10 minut dla wskaźników z trend.punkty.

Użycie: trend-stanu.py PLIK.json [--serwer NAZWA]
Werdykt: plateau, gdy zakres jest do 5% mediany albo zmiana początek-koniec jest mniejsza niż 10% zakresu; rośnie albo spada w przeciwnym razie;
skok, gdy ostatni punkt różni się od mediany całości o więcej niż połowę zakresu.
"""
import argparse
import json
import statistics
import sys

POLA = ["cpu_proc", "pamiec_uzyta_proc", "swap_uzyte_b", "obciazenie", "psi_cpu", "psi_pamiec", "psi_io"]


def werdykt(wartosci):
    zakres = max(wartosci) - min(wartosci)
    if zakres == 0:
        return "stale"
    if zakres <= 0.05 * abs(statistics.median(wartosci)):
        return "plateau"
    if abs(wartosci[-1] - statistics.median(wartosci)) > 0.5 * zakres:
        return "skok"
    if abs(wartosci[-1] - wartosci[0]) < 0.1 * zakres:
        return "plateau"
    return "rośnie" if wartosci[-1] > wartosci[0] else "spada"


def opisz(nazwa, trend):
    punkty = trend.get("punkty") or []
    if len(punkty) < 3:
        print(f"{nazwa}: za mało punktów trendu ({len(punkty)})")
        return
    krok = trend.get("krok_s") or 60
    minuty = (len(punkty) - 1) * krok / 60
    print(f"{nazwa}: {len(punkty)} punktów, {punkty[0].get('t')} do {punkty[-1].get('t')} ({minuty:.0f} min)")
    for pole in POLA:
        wartosci = [p[pole] for p in punkty if p.get(pole) is not None]
        if len(wartosci) < 3:
            continue
        dzielnik = 1e9 if pole.endswith("_b") else 1
        nachylenie = (wartosci[-1] - wartosci[0]) / minuty * 10 / dzielnik
        print(f"  {pole}: {wartosci[0] / dzielnik:.2f} -> {wartosci[-1] / dzielnik:.2f}, min {min(wartosci) / dzielnik:.2f}, "
              f"max {max(wartosci) / dzielnik:.2f}, na 10 min {nachylenie:+.2f}, {werdykt(wartosci)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plik")
    parser.add_argument("--serwer")
    argumenty = parser.parse_args()
    zrodlo = sys.stdin if argumenty.plik == "-" else open(argumenty.plik, encoding="utf-8")
    stan = json.load(zrodlo)
    for nazwa, serwer in stan.get("serwery", {}).items():
        if argumenty.serwer and nazwa != argumenty.serwer:
            continue
        if serwer.get("osiagalny") and serwer.get("trend"):
            opisz(nazwa, serwer["trend"])


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-diagnostic` · danaco-id-1221 · plik `scripts/trend-stanu.py`
