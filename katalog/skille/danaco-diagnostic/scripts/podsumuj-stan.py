#!/usr/bin/env python3
# skill: danaco-diagnostic
# danaco-id: danaco-id-1221
# program: danaco-diagnostic
# plik: scripts/podsumuj-stan.py
"""Krótkie podsumowanie dokumentu stanu danaco-diagnostic: serwery, procesor, pamięć, dyski ponad progiem, alarmy.

Użycie: podsumuj-stan.py PLIK.json   (albo '-' dla stdin)
"""
import json
import sys


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    zrodlo = sys.stdin if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8")
    stan = json.load(zrodlo)
    prog_dysku = (stan.get("progi", {}).get("dysk_proc") or [85, 95])[0]
    print(f"wygenerowano {stan.get('wygenerowano')} na {stan.get('zrodlo')}")
    for nazwa, serwer in stan.get("serwery", {}).items():
        if not serwer.get("osiagalny"):
            print(f"{nazwa}: nieosiągalny ({serwer.get('powod') or 'brak odpowiedzi'})")
            continue
        procesor = serwer.get("procesor") or {}
        obciazenie = (procesor.get("obciazenie") or [0])[0]
        pamiec = serwer.get("pamiec") or {}
        dostepna = 100.0 * pamiec.get("dostepne_b", 0) / pamiec["razem_b"] if pamiec.get("razem_b") else 0.0
        print(f"{nazwa}: osiągalny, CPU {procesor.get('uzycie_proc')}%, obciążenie {obciazenie:.1f} "
              f"na {procesor.get('watki')} wątki, pamięć dostępna {dostepna:.0f}%")
        for dysk in serwer.get("dyski") or []:
            if (dysk.get("uzycie_proc") or 0) >= prog_dysku:
                print(f"  dysk {dysk.get('punkt')}: {dysk.get('uzycie_proc')}% (próg {prog_dysku}%)")
        alarmy = serwer.get("alarmy") or []
        print(f"  alarmy: {len(alarmy)}")
        for alarm in sorted(alarmy, key=lambda a: a.get("poziom") != "krytyczny"):
            print(f"  [{alarm.get('poziom')}] {alarm.get('obszar')}: {alarm.get('tekst')}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-diagnostic` · danaco-id-1221 · plik `scripts/podsumuj-stan.py`
