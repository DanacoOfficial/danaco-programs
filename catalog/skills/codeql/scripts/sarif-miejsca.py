#!/usr/bin/env python3
# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: scripts/sarif-miejsca.py
"""Czyta SARIF z CodeQL i wypisuje kazdy wynik z droga zrodlo -> ujscie.

Uzycie: sarif-miejsca.py PLIK.sarif [--kroki] [--min-waga recommendation|warning|error] [--json]
  Dla wyniku: waga, regula, miejsce ujscia, miejsce zrodla, liczba krokow przeplywu.
  --kroki  wypisuje wszystkie kroki przeplywu (plik:linia i opis kroku).
  --json   zwraca ten sam przeglad jako JSON (do dalszej obrobki).
Wynik bez przeplywu (zapytania typu problem, np. brak limitu zadan) ma zrodlo "-".
Kod 0 gdy plik poprawny, 2 gdy SARIF nie ma przebiegow.
"""
import argparse
import json
import pathlib
import sys

WAGI = {"recommendation": 0, "note": 0, "warning": 1, "error": 2}


def miejsce(lokalizacja):
    fizyczne = lokalizacja["physicalLocation"]
    return f"{pathlib.Path(fizyczne['artifactLocation']['uri']).as_posix()}:{fizyczne['region']['startLine']}"


def pierwsze_zrodlo(kroki):
    # Python zaczyna przeplyw od instrukcji importu zrodla (np. `from flask import request`);
    # znaczace zrodlo to pierwszy krok w innej linii niz ten import.
    linie_importu = {k.split("\t")[0] for k in kroki if "ImportMember" in k}
    for krok in kroki:
        if krok.split("\t")[0] not in linie_importu:
            return krok.split("\t")[0]
    return kroki[0].split("\t")[0]


def przeglad(sarif):
    reguly = {}
    wyniki = []
    for przebieg in sarif["runs"]:
        for regula in przebieg["tool"]["driver"].get("rules", []):
            reguly[regula["id"]] = regula
        for r in przebieg.get("results", []):
            regula = reguly.get(r["ruleId"], {})
            waga = regula.get("properties", {}).get("problem.severity", r.get("level", "warning"))
            kroki = []
            if r.get("codeFlows"):
                for k in r["codeFlows"][0]["threadFlows"][0]["locations"]:
                    kroki.append(miejsce(k["location"]) + "\t" + k["location"].get("message", {}).get("text", ""))
            wyniki.append({
                "regula": r["ruleId"],
                "waga": waga,
                "ujscie": miejsce(r["locations"][0]),
                "zrodlo": pierwsze_zrodlo(kroki) if kroki else "-",
                "kroki": kroki,
                "wiadomosc": r["message"]["text"],
            })
    return sorted(wyniki, key=lambda w: (-WAGI.get(w["waga"], 1), w["ujscie"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--kroki", action="store_true")
    parser.add_argument("--min-waga", default="recommendation", choices=list(WAGI))
    parser.add_argument("--json", action="store_true")
    opcje = parser.parse_args()
    sarif = json.load(open(opcje.plik))
    if not sarif.get("runs"):
        print("SARIF bez przebiegow", file=sys.stderr)
        return 2
    wyniki = [w for w in przeglad(sarif) if WAGI.get(w["waga"], 1) >= WAGI[opcje.min_waga]]
    if opcje.json:
        json.dump(wyniki, sys.stdout, ensure_ascii=False, indent=1)
        return 0
    print(f"wyniki: {len(wyniki)}")
    for w in wyniki:
        print(f"{w['waga']:<15}{w['regula']:<32}ujscie {w['ujscie']:<44}zrodlo {w['zrodlo']:<44}kroki {len(w['kroki'])}")
        if opcje.kroki:
            for krok in w["kroki"]:
                print(f"    {krok}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `scripts/sarif-miejsca.py`
