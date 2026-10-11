#!/usr/bin/env python3
# skill: zap
# danaco-id: danaco-id-0091
# program: zap
# plik: scripts/alerty.py
"""Czyta raport traditional-json ZAP: tabela alertów, szczegóły trafień i porównanie dwóch skanów.

Użycie:
  alerty.py RAPORT.json [--min-ryzyko 0-3] [--szczegoly] [--pomin ID,ID]
  alerty.py --porownaj PRZED.json PO.json
Ryzyko to riskcode (0 informacja, 1 niskie, 2 średnie, 3 wysokie), pewność to confidence
(0 fałszywy, 1 niska, 2 średnia, 3 wysoka, 4 potwierdzona). Opisy są tłumaczone, kody nie.
"""
import json
import sys

NAZWY_RYZYKA = {"0": "info", "1": "niskie", "2": "srednie", "3": "wysokie"}
NAZWY_PEWNOSCI = {"0": "falszywy", "1": "niska", "2": "srednia", "3": "wysoka", "4": "potwierdzona"}


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        raport = json.load(plik)
    if "runs" in raport:
        sys.exit("%s to raport SARIF, nie traditional-json" % sciezka)
    alerty = []
    for witryna in raport.get("site", []):
        alerty.extend(witryna.get("alerts", []))
    return alerty


def klucz(alert):
    return (alert["pluginid"], alert["name"])


def tabela(alerty, min_ryzyko, pomin, szczegoly):
    wybrane = [a for a in alerty if int(a["riskcode"]) >= min_ryzyko and a["pluginid"] not in pomin]
    wybrane.sort(key=lambda a: (-int(a["riskcode"]), a["pluginid"]))
    print("ryzyko   pewnosc       plugin  wystapien  nazwa")
    for a in wybrane:
        print("%-8s %-13s %-7s %-10s %s" % (NAZWY_RYZYKA[a["riskcode"]], NAZWY_PEWNOSCI.get(a["confidence"], a["confidence"]),
                                           a["pluginid"], a.get("count", len(a.get("instances", []))), a["name"]))
        if szczegoly:
            for i in a.get("instances", [])[:5]:
                print("    %s %s param=%s atak=%s dowod=%s" % (i.get("method", ""), i.get("uri", ""), i.get("param", ""),
                                                           i.get("attack", "")[:60], i.get("evidence", "")[:60]))
    print("razem: %d rodzajow alertow, w tym srednie i wyzej: %d" %
          (len(wybrane), sum(1 for a in wybrane if int(a["riskcode"]) >= 2)))


def porownaj(przed, po):
    a, b = {klucz(x): x for x in przed}, {klucz(x): x for x in po}
    for etykieta, zbior in (("naprawione", a.keys() - b.keys()), ("nowe", b.keys() - a.keys()), ("pozostaly", a.keys() & b.keys())):
        print("%s: %d" % (etykieta, len(zbior)))
        for plugin, nazwa in sorted(zbior):
            print("  %s %s" % (plugin, nazwa))


def main():
    argumenty = sys.argv[1:]
    if argumenty[:1] == ["--porownaj"] and len(argumenty) == 3:
        return porownaj(wczytaj(argumenty[1]), wczytaj(argumenty[2]))
    if not argumenty:
        sys.exit(__doc__)
    min_ryzyko = int(argumenty[argumenty.index("--min-ryzyko") + 1]) if "--min-ryzyko" in argumenty else 0
    pomin = set(argumenty[argumenty.index("--pomin") + 1].split(",")) if "--pomin" in argumenty else set()
    tabela(wczytaj(argumenty[0]), min_ryzyko, pomin, "--szczegoly" in argumenty)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zap` · danaco-id-0091 · plik `scripts/alerty.py`
