#!/usr/bin/env python3
"""Plan usunięcia duplikatów z wyniku `czkawka_cli dup -p dup.json` — NICZEGO nie usuwa.
Wybiera w każdej grupie jeden egzemplarz do zachowania i zapisuje plan jako skrypt z `rm --`
(na tym serwerze `rm` przenosi do kosza /danaco-nexus/danaco-trash) oraz raport CSV do akceptacji klienta.
Użycie: plan_usuniecia.py dup.json [--zachowaj-w KATALOG ...] > plan.sh ; raport: plan.csv
Reguła wyboru: 1) plik z pierwszego pasującego --zachowaj-w, 2) najstarszy (modified_date),
3) najkrótsza ścieżka."""
import json, sys, csv, shlex, argparse

a = argparse.ArgumentParser()
a.add_argument("plik")
a.add_argument("--zachowaj-w", nargs="*", default=[])
a.add_argument("--csv", default="plan.csv")
arg = a.parse_args()
dane = json.load(open(arg.plik))
odzysk, n_usun = 0, 0
w = csv.writer(open(arg.csv, "w", newline="", encoding="utf-8"))
w.writerow(["grupa", "akcja", "rozmiar_B", "sciezka"])
print("#!/bin/sh\n# plan usunięcia duplikatów - przejrzyj przed uruchomieniem\nset -e")
nr = 0
for rozmiar, grupy in dane.items():
    for grupa in grupy:
        nr += 1
        def klucz(f):
            pr = next((i for i, k in enumerate(arg.zachowaj_w) if f["path"].startswith(k.rstrip("/") + "/")), len(arg.zachowaj_w))
            return (pr, f["modified_date"], len(f["path"]))
        pliki = sorted(grupa, key=klucz)
        if len({f["hash"] for f in pliki}) != 1:
            print(f"# grupa {nr}: różne skróty - pomijam", file=sys.stderr)
            continue
        w.writerow([nr, "ZACHOWAJ", pliki[0]["size"], pliki[0]["path"]])
        for f in pliki[1:]:
            w.writerow([nr, "USUN", f["size"], f["path"]])
            print("rm -- " + shlex.quote(f["path"]))
            odzysk += f["size"]; n_usun += 1
print(f"grup: {nr}, do usunięcia: {n_usun} plików, odzysk: {odzysk/1048576:.1f} MiB", file=sys.stderr)
