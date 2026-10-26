#!/usr/bin/env python3
# skill: danaco-diagnostic
# danaco-id: danaco-id-1221
# program: danaco-diagnostic
# plik: scripts/podsumuj-stan.py
"""Podsumowanie dokumentu stanu danaco-diagnostic: serwery, procesor z PSI, pamięć i swap, dyski ponad progiem, alarmy z wiekiem.

Użycie: podsumuj-stan.py PLIK.json [--serwer NAZWA] [--bez-informacji]
PLIK '-' oznacza stdin. Skrypt tylko czyta dokument; nie łączy się z usługą.
"""
import argparse
import json
import sys
from datetime import datetime, timezone


def czas(tekst):
    if not tekst:
        return None
    try:
        return datetime.fromisoformat(tekst.replace("Z", "+00:00")).replace(tzinfo=None) if tekst.endswith("Z") \
            else datetime.fromisoformat(tekst)
    except ValueError:
        return None


def wiek(od, teraz):
    poczatek = czas(od)
    if not poczatek or not teraz:
        return "od ?"
    minuty = int((teraz - poczatek).total_seconds() // 60)
    return f"od {minuty // 60} h {minuty % 60:02d} min" if minuty >= 60 else f"od {minuty} min"


def procent(czesc, calosc):
    return 100.0 * czesc / calosc if calosc else 0.0


def podsumuj_serwer(nazwa, serwer, progi, teraz, bez_informacji):
    if not serwer.get("osiagalny"):
        print(f"{nazwa}: nieosiągalny ({serwer.get('powod') or 'brak odpowiedzi'})")
        return
    procesor = serwer.get("procesor") or {}
    obciazenie = (procesor.get("obciazenie") or [0])[0]
    watki = procesor.get("watki")
    pamiec = serwer.get("pamiec") or {}
    dostepna = procent(pamiec.get("dostepne_b", 0), pamiec.get("razem_b"))
    print(f"{nazwa}: osiągalny, CPU {procesor.get('uzycie_proc')}%, obciążenie {obciazenie:.1f} "
          f"na {watki} wątki, pamięć dostępna {dostepna:.0f}%")
    psi = procesor.get("psi") or {}
    if psi:
        print(f"  PSI (10 s): procesor {psi.get('cpu_some10')}%, pamięć full {psi.get('pamiec_full10')}%, "
              f"dysk full {psi.get('io_full10')}%; obciążenie na wątek {obciazenie / watki:.2f}" if watki else "")
    if pamiec.get("swap_razem_b"):
        print(f"  swap {procent(pamiec.get('swap_uzyte_b', 0), pamiec['swap_razem_b']):.0f}% zajęty, "
              f"zapis wymiany {pamiec.get('wymiana_wy_na_s', 'brak danych')} stron/s, "
              f"zamknięte przez brak pamięci od rozruchu: {pamiec.get('oom_od_rozruchu', 'brak danych')}")
    prog_dysku = (progi.get("dysk_proc") or [85, 95])[0]
    for dysk in serwer.get("dyski") or []:
        if (dysk.get("uzycie_proc") or 0) >= prog_dysku:
            wolne = dysk.get("wolne_b", 0) / 2**30
            print(f"  dysk {dysk.get('punkt')}: {dysk.get('uzycie_proc')}% (próg {prog_dysku}%), wolne {wolne:.0f} GiB")
    najwiecej = (procesor.get("najwiecej") or [])[:3]
    for proces in najwiecej:
        print(f"  proces {proces.get('pid')} {proces.get('nazwa')}: CPU {proces.get('cpu_proc')}%, grupa {proces.get('grupa')}")
    alarmy = serwer.get("alarmy") or []
    liczby = {}
    for alarm in alarmy:
        liczby[alarm.get("poziom")] = liczby.get(alarm.get("poziom"), 0) + 1
    print(f"  alarmy: {len(alarmy)} " + ", ".join(f"{p}: {n}" for p, n in sorted(liczby.items())))
    porzadek = {"krytyczny": 0, "ostrzezenie": 1, "informacja": 2}
    for alarm in sorted(alarmy, key=lambda a: porzadek.get(a.get("poziom"), 3)):
        if bez_informacji and alarm.get("poziom") == "informacja":
            continue
        print(f"  [{alarm.get('poziom')}] {alarm.get('obszar')}: {alarm.get('tekst')} ({wiek(alarm.get('od'), teraz)})")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plik")
    parser.add_argument("--serwer", help="tylko ten serwer")
    parser.add_argument("--bez-informacji", action="store_true", help="pomiń alarmy poziomu informacja")
    argumenty = parser.parse_args()
    zrodlo = sys.stdin if argumenty.plik == "-" else open(argumenty.plik, encoding="utf-8")
    stan = json.load(zrodlo)
    teraz = czas(stan.get("wygenerowano")) or datetime.now(timezone.utc).replace(tzinfo=None)
    print(f"wygenerowano {stan.get('wygenerowano')} na {stan.get('zrodlo')}")
    for nazwa, serwer in stan.get("serwery", {}).items():
        if argumenty.serwer and nazwa != argumenty.serwer:
            continue
        podsumuj_serwer(nazwa, serwer, stan.get("progi") or {}, teraz, argumenty.bez_informacji)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-diagnostic` · danaco-id-1221 · plik `scripts/podsumuj-stan.py`
