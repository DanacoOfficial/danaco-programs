#!/usr/bin/env python3
# skill: austin
# danaco-id: danaco-id-0632
# program: austin
# plik: scripts/austin-podsumuj.py
"""Najcięższe ramki z profilu austin (plik MOJO albo tekst z mojo2austin).

Użycie: austin-podsumuj.py profil.mojo|profil.txt [--n 10] [--filtr tekst] [--procesy]
Plik MOJO jest najpierw zamieniany na tekst przez mojo2austin z pakietu austin-python
(środowisko programu austin). Wartości: µs w trybach wall i cpu, bajty w trybie memory
(tu liczone są tylko przyrosty pamięci; spadki, czyli wartości ujemne, są pomijane).
SELF = wartość, gdy ramka była ostatnia na stosie; TOTAL = gdy wystąpiła na stosie.
"""
import argparse
import collections
import os
import subprocess
import sys
import tempfile

MOJO2AUSTIN = "/danaco-nexus/danaco-programs/code/narzedzia/python-analiza-kodu/srodowisko/bin/mojo2austin"


def na_tekst(sciezka):
    with open(sciezka, "rb") as f:
        if f.read(3) != b"MOJ":
            return sciezka
    wyjscie = tempfile.NamedTemporaryFile(prefix="austin-", suffix=".txt", delete=False).name
    polecenie = [MOJO2AUSTIN, sciezka, wyjscie]
    wynik = subprocess.run(polecenie, capture_output=True, text=True)
    if wynik.returncode:
        sys.exit(f"mojo2austin nie zadziałał (kod {wynik.returncode}): {wynik.stderr.strip()}")
    return wyjscie


def skroc(ramka):
    plik, _, reszta = ramka.partition(":")
    return f"{os.path.basename(plik)}:{reszta}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--n", type=int, default=10, help="liczba wierszy tabeli")
    parser.add_argument("--filtr", default="", help="pokaż tylko ramki zawierające ten tekst")
    parser.add_argument("--procesy", action="store_true", help="suma wartości na proces (P…)")
    args = parser.parse_args()

    tekst = na_tekst(args.plik)
    tryb = "?"
    wlasny, calkowity, procesy = collections.Counter(), collections.Counter(), collections.Counter()
    suma = 0
    with open(tekst, encoding="utf-8") as f:
        for wiersz in f:
            wiersz = wiersz.rstrip("\n")
            if wiersz.startswith("# mode:"):
                tryb = wiersz.split(":", 1)[1].strip()
            if not wiersz or wiersz.startswith("#"):
                continue
            stos, _, wartosc = wiersz.rpartition(" ")
            czesci = stos.split(";")
            ramki = [skroc(r) for r in czesci[2:]]
            liczba = int(wartosc)
            procesy[czesci[0]] += liczba
            if tryb == "memory" and liczba < 0:
                continue
            if not ramki:
                continue
            suma += liczba
            wlasny[ramki[-1]] += liczba
            for ramka in set(ramki):
                calkowity[ramka] += liczba
    if tekst != args.plik:
        os.unlink(tekst)
    if suma == 0:
        sys.exit("brak próbek z ramkami Pythona w profilu")

    jednostka = "B" if tryb == "memory" else "us"
    print(f"tryb: {tryb}; suma: {suma} {jednostka}")
    if args.procesy:
        for proc, wartosc in procesy.most_common():
            print(f"{proc}\t{wartosc}")
        return
    print(f"{'SELF%':>6} {'TOTAL%':>7}  ramka (plik:funkcja:wiersz)")
    pokazane = 0
    for ramka in sorted(calkowity, key=lambda r: (wlasny[r], calkowity[r]), reverse=True):
        if args.filtr not in ramka:
            continue
        print(f"{100 * wlasny[ramka] / suma:6.1f} {100 * calkowity[ramka] / suma:7.1f}  {ramka}")
        pokazane += 1
        if pokazane >= args.n:
            break


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `austin` · danaco-id-0632 · plik `scripts/austin-podsumuj.py`
