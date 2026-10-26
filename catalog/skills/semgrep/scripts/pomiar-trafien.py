#!/usr/bin/env python3
# skill: semgrep · danaco-id: danaco-id-0086 · program: semgrep · plik: scripts/pomiar-trafien.py
"""Pomiar prawdziwych i fałszywych trafień na próbce z adnotacjami [V:kategoria] i [S:kategoria].

Użycie: pomiar-trafien.py KORPUS WYNIK.json [--reguly SUFIKS,SUFIKS] [--bez-reguly SUFIKS]
  [KORPUS] katalog z kodem; linia z [V:..] to podatność, linia z [S:..] to bezpieczny sobowtór,
  linia bez adnotacji nie ma prawa dostać trafienia.
  [WYNIK.json] wynik `semgrep scan --json -o`.
  --reguly / --bez-reguly: ocena samego podzbioru reguł (po sufiksie check_id) bez ponownego skanu.
Wynik: tabela per język (miejsca prawdziwe TP, fałszywe FP, pominięte FN, precyzja, czułość),
reguły z największą liczbą FP i lista pominiętych podatności. Kod 0.
"""
import collections
import json
import pathlib
import re
import sys

ADN = re.compile(r"\[([VS]):([a-z0-9-]+)\]")


def wczytaj_adnotacje(korpus):
    adn = {}
    for p in sorted(pathlib.Path(korpus).rglob("*")):
        if not p.is_file():
            continue
        for nr, linia in enumerate(p.read_text(errors="replace").splitlines(), 1):
            m = ADN.search(linia)
            if m:
                adn[(str(p.relative_to(korpus)), nr)] = (m.group(1), m.group(2))
    return adn


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("korpus")
    ap.add_argument("wynik")
    ap.add_argument("--reguly", default="")
    ap.add_argument("--bez-reguly", default="")
    o = ap.parse_args()
    tylko = set(o.reguly.split(",")) - {""}
    bez = set(o.bez_reguly.split(",")) - {""}
    korpus, wynik = o.korpus, o.wynik
    adn = wczytaj_adnotacje(korpus)
    dane = json.load(open(wynik))
    miejsca = collections.defaultdict(set)
    for r in dane["results"]:
        regula = r["check_id"].split(".")[-1]
        if tylko and regula not in tylko or regula in bez:
            continue
        sciezka = str(pathlib.Path(r["path"]))
        sciezka = sciezka[2:] if sciezka.startswith("./") else sciezka
        miejsca[(sciezka, r["start"]["line"])].add(regula)
    tab = collections.defaultdict(lambda: collections.Counter())
    fp_reguly = collections.Counter()
    pominiete = []
    for klucz, reguly in miejsca.items():
        jezyk = klucz[0].split("/")[0]
        if adn.get(klucz, ("", ""))[0] == "V":
            tab[jezyk]["TP"] += 1
        else:
            tab[jezyk]["FP"] += 1
            fp_reguly.update(reguly)
    for klucz, (typ, kat) in adn.items():
        jezyk = klucz[0].split("/")[0]
        if typ == "V":
            tab[jezyk]["V"] += 1
            if klucz not in miejsca:
                tab[jezyk]["FN"] += 1
                pominiete.append(f"{klucz[0]}:{klucz[1]} {kat}")
    suma = collections.Counter()
    print(f"{'język':<12}{'TP':>4}{'FP':>4}{'FN':>4}{'precyzja':>10}{'czułość':>9}")
    for jezyk in sorted(tab):
        t = tab[jezyk]
        suma.update(t)
        print(f"{jezyk:<12}{t['TP']:>4}{t['FP']:>4}{t['FN']:>4}"
              f"{t['TP'] / max(t['TP'] + t['FP'], 1):>10.2f}{t['TP'] / max(t['V'], 1):>9.2f}")
    print(f"{'razem':<12}{suma['TP']:>4}{suma['FP']:>4}{suma['FN']:>4}"
          f"{suma['TP'] / max(suma['TP'] + suma['FP'], 1):>10.2f}{suma['TP'] / max(suma['V'], 1):>9.2f}")
    if fp_reguly:
        print("reguły dające fałszywe trafienia (liczba miejsc):")
        for r, n in fp_reguly.most_common(8):
            print(f"  {n} {r}")
    if pominiete:
        print("pominięte podatności:")
        for p in pominiete:
            print("  " + p)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `semgrep` · danaco-id-0086 · plik `scripts/pomiar-trafien.py`
