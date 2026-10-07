#!/usr/bin/env python3
"""Porownanie faktow: tekst zrodlowy vs tekst przeredagowany przez model (pllum, bielik).

Uzycie: python3 kontrola_faktow.py zrodlo.txt wynik.txt
Wypisuje liczby/daty/kwoty/numery i slowa z wielkiej litery (nazwy), ktore:
  - ZGUBIONO (sa w zrodle, brak w wyniku)  -> blad: model pominal fakt,
  - DODANO  (sa w wyniku, brak w zrodle)   -> do sprawdzenia: model mogl zmyslic,
oraz slady techniczne modelu ([end of text], [nazwisko], <s>) i ucięcie w pol zdania.
Kod wyjscia: 0 - brak problemow, 2 - zgubione fakty lub slady modelu, 1 - tylko dodane (do przegladu).
"""
import re
import sys

MIESIACE = "stycz lut mar kwiet maj czerw lip sierp wrze pazdzier listop grud".split()
ZWROTY = {"Szanowni", "Szanowny", "Szanowna", "Państwo", "Państwa", "Państwu", "Pan", "Pani", "Pana", "Panu"}
BEZ_OGONKOW = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
POCZATEK_ZDANIA = re.compile(r"(?:^|[.!?]\s+|\n)\s*(\w+)")


def fakty(t):
    liczby = set(re.findall(r"\d+(?:[.,/-]\d+)*", t))
    nazwy = set(re.findall(r"\b[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+(?:[ \t]+[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+)*\b", t))
    nazwy |= set(re.findall(r"\b[A-ZĄĆĘŁŃÓŚŹŻ]{2,}\b", t))
    poczatki = set(POCZATEK_ZDANIA.findall(t))
    nazwy = {n for n in nazwy if n not in poczatki and not set(n.split()) <= ZWROTY}
    nazwy = {" ".join(w for w in n.split() if w not in ZWROTY) for n in nazwy}
    miesiace = {m for m in MIESIACE if re.search(m, t.translate(BEZ_OGONKOW), re.I)}
    return liczby, nazwy, miesiace


def main():
    zr, wy = (open(p, encoding="utf-8").read() for p in sys.argv[1:3])
    lz, nz, mz = fakty(zr)
    lw, nw, mw = fakty(wy)
    kod = 0
    zgubione = sorted(lz - lw) + sorted(mz - mw)
    dodane = sorted(lw - lz) + sorted(mw - mz)
    nazwy_dodane = sorted(n for n in nw - nz if n.lower() not in zr.lower())
    slady = re.findall(r"\[end of text\]|\[[a-ząćęłńóśźż ]+\]|</?s>|<\|[^|]*\|>", wy)
    if zgubione:
        print("ZGUBIONO:", ", ".join(zgubione)); kod = 2
    if slady:
        print("SLADY MODELU:", ", ".join(sorted(set(slady)))); kod = 2
    tresc = re.sub(r"\[end of text\]\s*$", "", wy.strip()).strip()
    if tresc and tresc[-1] not in ".!?:)»”\"" and not re.search(r"\n\s*\S+(\s+\S+){0,3}$", tresc):
        print("UCIETE? tekst nie konczy sie znakiem konca zdania:", tresc[-60:]); kod = 2
    if dodane or nazwy_dodane:
        print("DODANO (sprawdz, czy nie zmyslone):", ", ".join(dodane + nazwy_dodane)); kod = kod or 1
    if kod == 0:
        print("OK: liczby, daty i nazwy zgodne")
    sys.exit(kod)


if __name__ == "__main__":
    main()
