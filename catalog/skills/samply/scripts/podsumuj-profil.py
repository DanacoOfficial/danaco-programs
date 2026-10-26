#!/usr/bin/env python3
# skill: samply · danaco-id-0864 · program: samply · plik: scripts/podsumuj-profil.py
"""Ranking funkcji z profilu samply (profile.json.gz) bez przeglądarki.

Użycie: podsumuj-profil.py PROFIL.json.gz [--syms PLIK.syms.json] [--top N] [--watek NAZWA]
Nazwy funkcji bierze z pliku .syms.json (record --unstable-presymbolicate); bez niego wypisuje adresy.
Kolumny: własne % (funkcja na szczycie stosu), łącznie % (funkcja gdziekolwiek w stosie; według niej ranking), nazwa.
"""
import argparse
import bisect
import collections
import gzip
import json
import sys


def wczytaj(sciezka):
    otwieracz = gzip.open if sciezka.endswith(".gz") else open
    with otwieracz(sciezka, "rt", encoding="utf-8") as plik:
        return json.load(plik)


def tablice_symboli(syms):
    wynik = {}
    if not syms:
        return wynik
    napisy = syms["string_table"]
    for biblioteka in syms["data"]:
        wpisy = sorted((s["rva"], s["size"], napisy[s["symbol"]]) for s in biblioteka["symbol_table"])
        wynik[biblioteka["debug_name"]] = wpisy
    return wynik


def nazwa_funkcji(watek, napisy, biblioteki, symbole, indeks):
    funkcje = watek["funcTable"]
    nazwa = napisy[funkcje["name"][indeks]]
    zasob = funkcje["resource"][indeks]
    if zasob < 0 or not nazwa.startswith("0x"):
        return nazwa
    biblioteka = biblioteki[watek["resourceTable"]["lib"][zasob]]["debugName"]
    wpisy = symbole.get(biblioteka, [])
    adres = int(nazwa, 16)
    poz = bisect.bisect_right(wpisy, (adres, float("inf"), "")) - 1
    if poz >= 0 and wpisy[poz][0] <= adres < wpisy[poz][0] + wpisy[poz][1]:
        return wpisy[poz][2]
    return f"{biblioteka}+{nazwa}"


def podsumuj(profil, symbole, top, filtr):
    biblioteki = profil.get("libs", [])
    for watek in profil["threads"]:
        if filtr and watek.get("name") != filtr:
            continue
        napisy = watek.get("stringArray") or profil.get("shared", {}).get("stringArray", [])
        stosy, ramki = watek["stackTable"], watek["frameTable"]
        probki = [s for s in watek["samples"]["stack"] if s is not None]
        if not probki:
            continue
        nazwy = {}

        def nazwa(funkcja):
            if funkcja not in nazwy:
                nazwy[funkcja] = nazwa_funkcji(watek, napisy, biblioteki, symbole, funkcja)
            return nazwy[funkcja]

        wlasne, lacznie = collections.Counter(), collections.Counter()
        for stos in probki:
            widziane = set()
            wlasne[nazwa(ramki["func"][stosy["frame"][stos]])] += 1
            while stos is not None:
                biezaca = nazwa(ramki["func"][stosy["frame"][stos]])
                if biezaca not in widziane:
                    lacznie[biezaca] += 1
                    widziane.add(biezaca)
                stos = stosy["prefix"][stos]
        print(f"wątek {watek.get('name')} (pid {watek.get('pid')}): {len(probki)} próbek")
        print(f"{'własne %':>9} {'łącznie %':>10}  funkcja")
        for funkcja, razem in lacznie.most_common(top):
            print(f"{100 * wlasne[funkcja] / len(probki):9.1f} {100 * razem / len(probki):10.1f}  {funkcja}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("profil")
    parser.add_argument("--syms")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--watek")
    arg = parser.parse_args()
    syms_sciezka = arg.syms
    if syms_sciezka is None:
        kandydat = arg.profil.removesuffix(".gz").removesuffix(".json") + ".json.syms.json"
        syms_sciezka = kandydat
    try:
        syms = wczytaj(syms_sciezka)
    except FileNotFoundError:
        print(f"brak {syms_sciezka}: nazwy funkcji pozostaną adresami", file=sys.stderr)
        syms = None
    podsumuj(wczytaj(arg.profil), tablice_symboli(syms), arg.top, arg.watek)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
