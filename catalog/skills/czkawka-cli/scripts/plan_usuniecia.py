#!/usr/bin/env python3
# skill: czkawka-cli
# danaco-id: danaco-id-0262
# program: czkawka_cli
# plik: scripts/plan_usuniecia.py
"""Plan usunięcia duplikatów z wyniku `czkawka_cli dup -p dup.json`. Niczego nie usuwa.

Wybiera w każdej grupie jeden egzemplarz do zachowania, wypisuje na stdout skrypt z `rm --`
(na danaco-nexus `rm` przenosi do kosza) i zapisuje raport CSV do akceptacji.
Reguła wyboru: 1) plik z pierwszego pasującego --zachowaj-w, 2) najstarszy, 3) najkrótsza ścieżka.
Użycie: plan_usuniecia.py dup.json [--zachowaj-w KATALOG ...] [--csv plan.csv] > plan.sh
"""
import argparse
import csv
import json
import shlex
import sys


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("plik", help="wynik czkawka_cli dup -p albo -C")
    a.add_argument("--zachowaj-w", nargs="*", default=[], help="katalogi, z których egzemplarz ma pierwszeństwo")
    a.add_argument("--csv", default="plan.csv", help="raport do akceptacji (domyślnie plan.csv)")
    arg = a.parse_args()

    with open(arg.plik, encoding="utf-8") as f:
        dane = json.load(f)
    prefiksy = [k.rstrip("/") + "/" for k in arg.zachowaj_w]

    def klucz(wpis):
        pierwszenstwo = next((i for i, k in enumerate(prefiksy) if wpis["path"].startswith(k)), len(prefiksy))
        return (pierwszenstwo, wpis["modified_date"], len(wpis["path"]))

    odzysk = n_usun = nr = 0
    with open(arg.csv, "w", newline="", encoding="utf-8") as plik_csv:
        w = csv.writer(plik_csv)
        w.writerow(["grupa", "akcja", "rozmiar_B", "sciezka"])
        print("#!/bin/sh\n# plan usunięcia duplikatów: przejrzyj przed uruchomieniem\nset -e")
        for grupy in dane.values():
            for grupa in grupy:
                nr += 1
                pliki = sorted(grupa, key=klucz)
                if len({p["hash"] for p in pliki}) != 1:
                    print(f"grupa {nr}: różne skróty, pominięta", file=sys.stderr)
                    continue
                w.writerow([nr, "ZACHOWAJ", pliki[0]["size"], pliki[0]["path"]])
                for p in pliki[1:]:
                    w.writerow([nr, "USUN", p["size"], p["path"]])
                    print("rm -- " + shlex.quote(p["path"]))
                    odzysk += p["size"]
                    n_usun += 1
    print(f"grup: {nr}, do usunięcia: {n_usun} plików, odzysk: {odzysk / 1048576:.1f} MiB", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `czkawka-cli` · danaco-id-0262 · plik `scripts/plan_usuniecia.py`
