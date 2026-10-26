#!/usr/bin/env python3
# skill: atop
# danaco-id: danaco-id-1253
# program: atop
# plik: scripts/ranking-cpu.py
"""Ranking procesów po czasie procesora z wyniku 'atop -r PLIK -b HH:MM -e HH:MM -P PRC' (stdin albo plik).

Sumuje takty użytkownika i systemu (setne sekundy) wierszy procesów (bez osobnych wątków) według nazwy.
Użycie: atop -r /var/log/atop/atop_RRRRMMDD -b 03:00 -e 03:30 -P PRC | ranking-cpu.py [--ile N]
"""
import argparse
import re
import sys

PRC = re.compile(r"^PRC \S+ \d+ (\S+) (\S+) \d+ (\d+) \((.*)\) (\S) \d+ (\d+) (\d+) -?\d+ \d+ \d+ \d+ \d+ \d+ (\d+) ([yn])")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik", nargs="?", default="-")
    parser.add_argument("--ile", type=int, default=10)
    args = parser.parse_args()
    zrodlo = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8", errors="replace")
    sumy, chwile = {}, set()
    for linia in zrodlo:
        dopasowanie = PRC.match(linia)
        if not dopasowanie or dopasowanie.group(9) != "y":
            continue
        data, godzina, _pid, nazwa, _stan, uzytkownik, system = dopasowanie.groups()[:7]
        chwile.add(f"{data} {godzina}")
        sumy[nazwa] = sumy.get(nazwa, 0) + int(uzytkownik) + int(system)
    if not sumy:
        print("brak wierszy PRC na wejściu (użyj atop -r PLIK -P PRC)", file=sys.stderr)
        sys.exit(1)
    print(f"próbki: {min(chwile)} – {max(chwile)}")
    for nazwa, takty in sorted(sumy.items(), key=lambda x: x[1], reverse=True)[: args.ile]:
        print(f"{nazwa}: {takty / 100:.0f} s procesora")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `atop` · danaco-id-1253 · plik `scripts/ranking-cpu.py`
