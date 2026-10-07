#!/usr/bin/env python3
"""Definicje i odwołania symbolu z indeksu SCIP (dowolny język). Czyta wynik `scip print --json`.
Użycie: scip print --json index.scip > index.json
        python3 scip_szukaj.py index.json KONCOWKA [--zawiera]
KONCOWKA dopasowuje się do końcówki identyfikatora symbolu SCIP (np. `parseaddr().` dla funkcji,
`Message#` dla klasy, `Message#get_payload().` dla metody); --zawiera: dowolny fragment
(wtedy pokaże też parametry i pola, np. `parseaddr().(addr)`)."""
import json, sys
from collections import defaultdict
plik, fragment = sys.argv[1], sys.argv[2]
zawiera = "--zawiera" in sys.argv[3:]
idx = json.load(open(plik))
DEF = 1  # SymbolRole.Definition
wyniki = defaultdict(lambda: {"def": [], "ref": []})
for d in idx.get("documents", []):
    sciezka = d.get("relative_path") or d.get("relativePath")
    for o in d.get("occurrences", []):
        sym = o.get("symbol", "")
        if not sym or sym.startswith("local "):
            continue
        opis = sym.split(" ")[-1]
        if not (fragment in opis if zawiera else opis.endswith(fragment)):
            continue
        rola = o.get("symbol_roles") or o.get("symbolRoles") or 0
        linia = o["range"][0] + 1
        wyniki[sym]["def" if rola & DEF else "ref"].append(f"{sciezka}:{linia}")
for sym, w in sorted(wyniki.items(), key=lambda x: -len(x[1]["ref"])):
    print(f"{sym}\n  definicje: {len(w['def'])} {w['def'][:3]}\n  odwołania: {len(w['ref'])}")
    for r in w["ref"][:12]:
        print("   ", r)
