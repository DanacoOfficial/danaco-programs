#!/usr/bin/env python3
# skill: serena
# danaco-id: danaco-id-0876
# program: serena
# plik: scripts/serena-cli.py
"""Wywoływanie narzędzi Sereny z powłoki – jedna sesja serwera MCP, wiele wywołań, wynik JSON.

Użycie:
  serena-cli.py PROJEKT --lista                       # narzędzia aktywne w tym uruchomieniu
  serena-cli.py PROJEKT --schemat NARZĘDZIE           # argumenty (inputSchema) – nie zgaduj nazw
  serena-cli.py PROJEKT NARZĘDZIE '{"arg": …}' [NARZĘDZIE2 '{…}' …]
  serena-cli.py PROJEKT --wsad plik.jsonl             # w każdej linii {"narzedzie": …, "argumenty": {…}}
Opcje: --kontekst agent|claude-code|ide (domyślnie agent), --czas (czas każdego wywołania na stderr)
Wynik: dla każdego wywołania linia JSON {"narzedzie", "wynik"} (wynik zdekodowany z JSON, gdy się da).
Serwer: nakładka /danaco-nexus/danaco-programs/bin/serena (ustawia SERENA_HOME), bez panelu WWW i okna logów.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klient_mcp import Mcp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("projekt")
ap.add_argument("reszta", nargs="*")
ap.add_argument("--lista", action="store_true")
ap.add_argument("--schemat")
ap.add_argument("--wsad")
ap.add_argument("--kontekst", default="agent")
ap.add_argument("--czas", action="store_true")
a = ap.parse_args()
polecenie = ["/danaco-nexus/danaco-programs/bin/serena", "start-mcp-server", "--project", os.path.abspath(a.projekt),
             "--context", a.kontekst, "--enable-web-dashboard", "false", "--enable-gui-log-window", "false",
             "--log-level", "WARNING"]
wywolania = []
if a.wsad:
    for w in open(a.wsad, encoding="utf-8"):
        if w.strip():
            d = json.loads(w)
            wywolania.append((d["narzedzie"], d.get("argumenty", {})))
else:
    r = a.reszta
    if len(r) % 2:
        sys.exit("Podaj pary: NARZĘDZIE 'JSON'")
    wywolania = [(r[i], json.loads(r[i + 1])) for i in range(0, len(r), 2)]
t0 = time.time()
with Mcp(polecenie) as m:
    if a.czas:
        print(f"start serwera: {time.time() - t0:.1f} s", file=sys.stderr)
    if a.lista or a.schemat:
        narz = m.zapytanie("tools/list")["tools"]
        if a.lista:
            for t in narz:
                print(f"{t['name']:28s} {t.get('description', '').splitlines()[0][:90]}")
        else:
            t = next((t for t in narz if t["name"] == a.schemat), None)
            print(json.dumps(t["inputSchema"] if t else {"blad": "brak narzędzia"}, ensure_ascii=False, indent=1))
    for nazwa, arg in wywolania:
        t = time.time()
        try:
            w = m.call(nazwa, arg)
            try:
                w = json.loads(w)
            except (ValueError, TypeError):
                pass
        except RuntimeError as e:
            w = {"blad": str(e)}
        print(json.dumps({"narzedzie": nazwa, "wynik": w}, ensure_ascii=False))
        if a.czas:
            print(f"{nazwa}: {time.time() - t:.2f} s", file=sys.stderr)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serena` · danaco-id-0876 · plik `scripts/serena-cli.py`
