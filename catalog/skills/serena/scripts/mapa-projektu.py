#!/usr/bin/env python3
# skill: serena
# danaco-id: danaco-id-0876
# program: serena
# plik: scripts/mapa-projektu.py
"""Mapa projektu dla agenta: symbole (klasy, funkcje, metody) każdego pliku kodu z serwera języka,
jako zwięzły Markdown – orientacja w dużym repozytorium bez czytania plików.

Użycie: mapa-projektu.py PROJEKT [--glob '*.py'] [--glob '*.ts'] [--glebokosc 1] [-o mapa.md]
Pliki z `git ls-files` (respektuje .gitignore). Jedna sesja Sereny na całość.
"""
import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klient_mcp import Mcp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("projekt")
ap.add_argument("--glob", action="append", default=None)
ap.add_argument("--glebokosc", type=int, default=1)
ap.add_argument("-o", "--wyjscie")
a = ap.parse_args()
globy = a.glob or ["*.py", "*.ts", "*.tsx", "*.js", "*.go", "*.rs", "*.java"]
pliki = subprocess.run(["git", "-C", a.projekt, "ls-files", *globy], capture_output=True, text=True).stdout.split()
pol = ["/danaco-nexus/danaco-programs/bin/serena", "start-mcp-server", "--project", os.path.abspath(a.projekt),
       "--enable-web-dashboard", "false", "--enable-gui-log-window", "false", "--log-level", "WARNING"]
t0 = time.time()
wiersze = [f"# Mapa projektu {os.path.basename(os.path.abspath(a.projekt))} ({len(pliki)} plików)\n"]
liczba = 0


def wypisz(wezel, wciecie):
    global liczba
    # format Sereny: {"Rodzaj": ["nazwa" | {"nazwa": {"Rodzaj": [...]}}]}
    out = []
    for rodzaj, lista in wezel.items():
        for el in lista:
            if isinstance(el, str):
                out.append(f"{'  ' * wciecie}- {rodzaj.lower()} `{el}`"); liczba += 1
            elif isinstance(el, dict):
                for nazwa, dzieci in el.items():
                    out.append(f"{'  ' * wciecie}- {rodzaj.lower()} `{nazwa}`"); liczba += 1
                    out += wypisz(dzieci, wciecie + 1)
    return out


with Mcp(pol) as m:
    for p in pliki:
        w = m.call("get_symbols_overview", {"relative_path": p, "depth": a.glebokosc})
        try:
            d = json.loads(w)
        except ValueError:
            d = {}
        wiersze.append(f"\n## {p}")
        wiersze += wypisz(d, 0) or ["- (brak symboli)"]
tekst = "\n".join(wiersze) + "\n"
if a.wyjscie:
    open(a.wyjscie, "w", encoding="utf-8").write(tekst)
else:
    print(tekst)
print(f"symboli: {liczba}, plików: {len(pliki)}, {time.time() - t0:.1f} s, {len(tekst)} znaków "
      f"(źródła: {sum(os.path.getsize(os.path.join(a.projekt, p)) for p in pliki)} B)", file=sys.stderr)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serena` · danaco-id-0876 · plik `scripts/mapa-projektu.py`
