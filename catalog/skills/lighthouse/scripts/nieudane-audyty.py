#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/nieudane-audyty.py
"""Czyta raport JSON Lighthouse i wypisuje dla każdej kategorii wynik oraz identyfikatory audytów
z wagą, które nie dostały pełnej oceny (posortowane). Z --prog P kończy się kodem 1, gdy któraś
kategoria ma wynik poniżej P (kontrola jakości; sam Lighthouse zwraca 0 przy każdym wyniku).
Użycie: nieudane-audyty.py RAPORT.json [--prog 0.9]"""
import argparse
import json
import sys


def main():
    a = argparse.ArgumentParser()
    a.add_argument("raport")
    a.add_argument("--prog", type=float)
    o = a.parse_args()
    d = json.load(open(o.raport, encoding="utf-8"))
    ponizej = []
    for kat, dane in d["categories"].items():
        ids = [r["id"] for r in dane["auditRefs"] if r.get("weight", 0) > 0]
        zle = sorted(i for i in ids if d["audits"][i]["score"] is not None and d["audits"][i]["score"] < 1)
        wynik = dane["score"]
        print(kat, wynik, " ".join(zle))
        if o.prog is not None and wynik is not None and wynik < o.prog:
            ponizej.append(kat)
    if ponizej:
        print(f"PONIŻEJ PROGU {o.prog}: {', '.join(ponizej)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/nieudane-audyty.py`
