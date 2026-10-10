#!/usr/bin/env python3
# skill: ethtool
# danaco-id: danaco-id-1225
# program: ethtool
# plik: scripts/przyrost-licznikow.py
"""Dwa odczyty 'ethtool -S' w odstępie i przyrost liczników błędów, strat i odrzuceń karty.

Użycie: przyrost-licznikow.py INTERFEJS [--sekundy N] [--wszystkie]
Kod wyjścia: 0 brak przyrostu błędów, 1 rosną liczniki błędów, 2 błąd odczytu.
"""
import argparse
import re
import subprocess
import sys
import time

BLEDY = re.compile(r"err|drop|miss|fifo|crc|collision|timeout|over", re.IGNORECASE)


def odczyt(interfejs):
    wynik = subprocess.run(["ethtool", "-S", interfejs], capture_output=True, text=True)
    if wynik.returncode != 0:
        print(f"{interfejs}: {wynik.stderr.strip() or 'ethtool -S nie zwrócił liczników'}", file=sys.stderr)
        sys.exit(2)
    liczniki = {}
    for linia in wynik.stdout.splitlines():
        if ":" in linia:
            nazwa, wartosc = (x.strip() for x in linia.rsplit(":", 1))
            if wartosc.isdigit():
                liczniki[nazwa] = int(wartosc)
    return liczniki


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("interfejs")
    parser.add_argument("--sekundy", type=float, default=10.0)
    parser.add_argument("--wszystkie", action="store_true", help="pokaż przyrost wszystkich liczników")
    args = parser.parse_args()
    przed = odczyt(args.interfejs)
    time.sleep(args.sekundy)
    po = odczyt(args.interfejs)
    pakiety = po.get("rx_packets", 0) - przed.get("rx_packets", 0)
    print(f"{args.interfejs}: okno {args.sekundy:g} s, odebrane pakiety +{pakiety}")
    rosnace = 0
    for nazwa, wartosc in po.items():
        roznica = wartosc - przed.get(nazwa, wartosc)
        if roznica and (args.wszystkie or BLEDY.search(nazwa)):
            print(f"  {nazwa}: +{roznica} (razem {wartosc})")
            rosnace += 1 if BLEDY.search(nazwa) else 0
    if rosnace:
        sys.exit(1)
    print("  liczniki błędów bez zmian")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ethtool` · danaco-id-1225 · plik `scripts/przyrost-licznikow.py`
