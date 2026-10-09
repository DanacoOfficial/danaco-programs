#!/usr/bin/env python3
# skill: nft
# danaco-id: danaco-id-1208
# program: nft
# plik: scripts/podsumuj-ruleset.py
# Podsumowanie wyniku nft -j list ruleset: tablice, łańcuchy z hakami i politykami, liczniki, zbiory.
# Użycie: sudo nft -j list ruleset | podsumuj-ruleset.py [--ile N] ; albo podsumuj-ruleset.py PLIK.json
import argparse
import json
import sys
from collections import Counter, defaultdict


def licznik_reguly(wyrazenia):
    for w in wyrazenia:
        if isinstance(w, dict) and isinstance(w.get("counter"), dict) and "packets" in w["counter"]:
            return w["counter"]["packets"], w["counter"]["bytes"]
    return None


def werdykt(wyrazenia):
    for w in reversed(wyrazenia):
        if isinstance(w, dict):
            for klucz in ("accept", "drop", "reject", "jump", "goto", "return", "dnat", "snat", "masquerade"):
                if klucz in w:
                    cel = w[klucz].get("target", "") if isinstance(w[klucz], dict) else ""
                    return f"{klucz} {cel}".strip()
    return "-"


def main():
    parser = argparse.ArgumentParser(description="Podsumowanie nft -j list ruleset")
    parser.add_argument("plik", nargs="?", default="-", help="plik JSON albo - (wejście)")
    parser.add_argument("--ile", type=int, default=10, help="liczba reguł z największym licznikiem")
    args = parser.parse_args()

    zrodlo = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8")
    obiekty = json.load(zrodlo)["nftables"]
    reguly_lancucha = Counter()
    lancuchy = []
    tablice = []
    zbiory = []
    nazwane_liczniki = []
    z_licznikiem = []
    lancuchy_tablicy = defaultdict(int)
    for obiekt in obiekty:
        if "metainfo" in obiekt:
            print(f"nftables {obiekt['metainfo'].get('version', '?')}")
        elif "table" in obiekt:
            tablice.append((obiekt["table"]["family"], obiekt["table"]["name"]))
        elif "chain" in obiekt:
            lancuchy.append(obiekt["chain"])
            lancuchy_tablicy[(obiekt["chain"]["family"], obiekt["chain"]["table"])] += 1
        elif "rule" in obiekt:
            r = obiekt["rule"]
            reguly_lancucha[(r["family"], r["table"], r["chain"])] += 1
            stan = licznik_reguly(r.get("expr", []))
            if stan:
                z_licznikiem.append((stan[0], stan[1], r, werdykt(r.get("expr", []))))
        elif "set" in obiekt:
            zbiory.append(obiekt["set"])
        elif "counter" in obiekt:
            nazwane_liczniki.append(obiekt["counter"])

    print(f"tablic: {len(tablice)}, łańcuchów: {len(lancuchy)}, reguł: {sum(reguly_lancucha.values())}")
    print("-- tablice:")
    for rodzina, nazwa in tablice:
        reguly = sum(v for (f, t, _), v in reguly_lancucha.items() if (f, t) == (rodzina, nazwa))
        docker = " (łańcuchy dockera)" if any(c["table"] == nazwa and c["family"] == rodzina and c["name"].startswith("DOCKER") for c in lancuchy) else ""
        print(f"  {rodzina} {nazwa}: łańcuchów {lancuchy_tablicy[(rodzina, nazwa)]}, reguł {reguly}{docker}")
    print("-- łańcuchy bazowe (z hakiem):")
    for c in lancuchy:
        if "hook" in c:
            liczba = reguly_lancucha[(c["family"], c["table"], c["name"])]
            print(f"  {c['family']} {c['table']} {c['name']}: hak {c['hook']}, priorytet {c.get('prio')}, "
                  f"polityka {c.get('policy', '-')}, reguł {liczba}")
    if zbiory:
        print("-- zbiory:")
        for s in zbiory:
            print(f"  {s['family']} {s['table']} {s['name']}: typ {s.get('type')}, elementów {len(s.get('elem', []))}")
    if nazwane_liczniki:
        print("-- liczniki nazwane:")
        for c in nazwane_liczniki:
            print(f"  {c['family']} {c['table']} {c['name']}: pakietów {c.get('packets', 0)}, bajtów {c.get('bytes', 0)}")
    print(f"-- reguły z największym licznikiem (do {args.ile}):")
    for pakiety, bajty, r, cel in sorted(z_licznikiem, key=lambda x: -x[0])[: args.ile]:
        print(f"  {pakiety:>12} pak. {bajty:>14} B  {r['family']} {r['table']} {r['chain']} uchwyt {r['handle']} -> {cel}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nft` · danaco-id-1208 · plik `scripts/podsumuj-ruleset.py`
