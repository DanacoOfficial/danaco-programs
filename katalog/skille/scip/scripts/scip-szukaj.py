#!/usr/bin/env python3
# skill: scip
# danaco-id: danaco-id-0869
# program: scip
# plik: scripts/scip-szukaj.py
"""Definicje i odwołania symbolu z indeksu SCIP dowolnego języka, czytane z wyniku `scip print --json`.

Użycie: scip print --json index.scip > index.json
        python3 scip-szukaj.py index.json KONCOWKA [--zawiera]
KONCOWKA dopasowuje końcówkę identyfikatora symbolu (`Dodaj().`, `Kwadrat#`, `Kwadrat#Pole().`);
--zawiera dopasowuje dowolny fragment, więc pokaże też parametry i pola.
"""
import json
import sys
from collections import defaultdict

DEFINICJA = 1


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    plik, fragment = sys.argv[1], sys.argv[2]
    zawiera = "--zawiera" in sys.argv[3:]
    with open(plik, encoding="utf-8") as wejscie:
        indeks = json.load(wejscie)
    wyniki = defaultdict(lambda: {"def": [], "ref": []})
    for dokument in indeks.get("documents", []):
        sciezka = dokument.get("relative_path") or dokument.get("relativePath")
        for wystapienie in dokument.get("occurrences", []):
            symbol = wystapienie.get("symbol", "")
            if not symbol or symbol.startswith("local "):
                continue
            opis = symbol.split(" ")[-1]
            if not (fragment in opis if zawiera else opis.endswith(fragment)):
                continue
            rola = wystapienie.get("symbol_roles") or wystapienie.get("symbolRoles") or 0
            linia = wystapienie["range"][0] + 1
            wyniki[symbol]["def" if rola & DEFINICJA else "ref"].append(f"{sciezka}:{linia}")
    if not wyniki:
        print(f"brak symbolu pasującego do: {fragment}")
        return 1
    for symbol, miejsca in sorted(wyniki.items(), key=lambda para: -len(para[1]["ref"])):
        print(symbol)
        print(f"  definicje: {len(miejsca['def'])} {miejsca['def'][:3]}")
        print(f"  odwołania: {len(miejsca['ref'])}")
        for miejsce in miejsca["ref"][:12]:
            print(f"    {miejsce}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip` · danaco-id-0869 · plik `scripts/scip-szukaj.py`
