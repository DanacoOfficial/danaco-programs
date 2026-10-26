#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/roznica.py
"""Porównuje dwa pliki z mediana.py (przed i po) i sprawdza budżet. Wypisuje tabelę różnic; kod 1,
gdy którakolwiek metryka PO przekracza próg z budżetu albo gdy metryka pogorszyła się o więcej niż
tolerancja względem PRZED (regresja). Rozrzut przebiegów PRZED i PO nie może się pokrywać,
żeby różnicę uznać za realną — w przeciwnym razie tabela oznacza ją jako szum.
Użycie: roznica.py PRZED.json PO.json [--budzet budzet.json] [--tolerancja 0.10]"""
import argparse
import json
import sys

LEPSZE_MNIEJSZE = ["lcp_ms", "fcp_ms", "cls", "tbt_ms", "si_ms", "waga_b"]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("przed")
    a.add_argument("po")
    a.add_argument("--budzet")
    a.add_argument("--tolerancja", type=float, default=0.10)
    o = a.parse_args()
    p = json.load(open(o.przed, encoding="utf-8"))["metryki"]
    n = json.load(open(o.po, encoding="utf-8"))["metryki"]
    budzet = json.load(open(o.budzet, encoding="utf-8")) if o.budzet else {}
    bledy = []
    print(f"{'metryka':<10}{'przed':>12}{'po':>12}{'zmiana':>10}  ocena")
    for k in ["wydajnosc"] + LEPSZE_MNIEJSZE:
        x, y = p[k], n[k]
        zmiana = y["mediana"] - x["mediana"]
        if k == "wydajnosc":
            lepiej = zmiana > 0
            rozlaczne = y["min"] > x["max"] or y["max"] < x["min"]
        else:
            lepiej = zmiana < 0
            rozlaczne = y["max"] < x["min"] or y["min"] > x["max"]
        if x["mediana"] and abs(zmiana) < 0.03 * abs(x["mediana"]):
            lepiej, zmiana = False, 0.0
        ocena = ("lepiej" if lepiej else "gorzej" if zmiana else "bez zmian") + ("" if rozlaczne or not zmiana else " (szum: rozrzuty się pokrywają)")
        print(f"{k:<10}{x['mediana']:>12.3f}{y['mediana']:>12.3f}{zmiana:>+10.3f}  {ocena}")
        if k != "wydajnosc" and x["mediana"] > 0 and y["mediana"] > x["mediana"] * (1 + o.tolerancja) and rozlaczne:
            bledy.append(f"regresja {k}: {x['mediana']:.3f} -> {y['mediana']:.3f}")
        prog = budzet.get(k)
        if prog is not None:
            przekroczone = y["mediana"] < prog if k == "wydajnosc" else y["mediana"] > prog
            if przekroczone:
                bledy.append(f"budżet {k}: {y['mediana']:.3f} wobec progu {prog}")
    for b in bledy:
        print("BŁĄD:", b)
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/roznica.py`
