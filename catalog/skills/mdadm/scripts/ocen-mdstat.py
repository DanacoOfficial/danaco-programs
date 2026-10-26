#!/usr/bin/env python3
# skill: mdadm
# danaco-id: danaco-id-1232
# program: mdadm
# plik: scripts/ocen-mdstat.py
"""Ocenia macierze md z /proc/mdstat (albo z podanego pliku): poziom, dyski, uszkodzone, odbudowa.

Kod wyjścia: 0 wszystkie sprawne, 1 trwa synchronizacja lub odbudowa, 2 macierz zdegradowana albo dysk (F).
Użycie: ocen-mdstat.py [PLIK]
"""
import re
import sys

MACIERZ = re.compile(r"^(md\w+)\s*:\s*(\S+)\s+(\S+)\s+(.*)$")
STAN = re.compile(r"\[(\d+)/(\d+)\]\s*\[([U_]+)\]")
POSTEP = re.compile(r"(recovery|resync|reshape|check)\s*=\s*([\d.]+%)")


def main():
    sciezka = sys.argv[1] if len(sys.argv) > 1 else "/proc/mdstat"
    with open(sciezka, encoding="utf-8") as plik:
        linie = plik.read().splitlines()
    kod, biezaca = 0, None
    for linia in linie:
        dopasowanie = MACIERZ.match(linia)
        if dopasowanie:
            nazwa, aktywna, poziom, reszta = dopasowanie.groups()
            dyski = reszta.split()
            uszkodzone = [d.split("[")[0] for d in dyski if d.endswith("(F)")]
            opis = f"{nazwa}: {poziom}, dyski {len(dyski)}"
            if uszkodzone:
                opis += ", uszkodzone: " + ", ".join(uszkodzone)
                kod = 2
            if aktywna != "active":
                opis += f", stan {aktywna}"
                kod = 2
            print(opis)
            biezaca = nazwa
            continue
        stan = STAN.search(linia)
        if stan and biezaca and stan.group(1) != stan.group(2):
            print(f"  {biezaca}: zdegradowana {stan.group(2)}/{stan.group(1)} [{stan.group(3)}]")
            kod = 2
        postep = POSTEP.search(linia)
        if postep and biezaca:
            print(f"  odbudowa: {postep.group(1)} = {postep.group(2)}")
            kod = max(kod, 1)
    if biezaca is None:
        print("brak macierzy md")
        sys.exit(0)
    oceny = {0: "wszystkie macierze sprawne", 1: "trwa synchronizacja albo odbudowa", 2: "macierz zdegradowana albo uszkodzony dysk"}
    print(f"ocena: {oceny[kod]}")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mdadm` · danaco-id-1232 · plik `scripts/ocen-mdstat.py`
