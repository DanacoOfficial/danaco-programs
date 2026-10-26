#!/usr/bin/env python3
# skill: petl
# danaco-id: danaco-id-0161
# program: petl
# plik: scripts/normalizuj-csv.py
# Normalizuje polski CSV: wykrywa kodowanie i separator, zamienia kwoty i daty, sortuje po polsku, zapisuje UTF-8 z końcami LF.
# Użycie: SRODOWISKO_PYTHON normalizuj-csv.py WEJSCIE.csv WYJSCIE.csv [--separator ZNAK] [--kwoty a,b] [--daty c] [--sortuj d] [--unikalne kolumna]
import argparse
import csv
import locale
import sys
from datetime import datetime

import petl

FORMATY_DAT = ("%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d")


def wykryj_kodowanie(sciezka):
    surowe = open(sciezka, "rb").read()
    for kodowanie in ("utf-8-sig", "cp1250"):
        try:
            surowe.decode(kodowanie)
            return kodowanie
        except UnicodeDecodeError:
            continue
    sys.exit("nieznane kodowanie pliku (ani UTF-8, ani CP1250)")


def wykryj_separator(sciezka, kodowanie):
    probka = open(sciezka, encoding=kodowanie).read(4096)
    try:
        return csv.Sniffer().sniff(probka, delimiters=";,\t|").delimiter
    except csv.Error:
        return ","  # plik jednokolumnowy: separator nie ma znaczenia


def kwota(wartosc):
    tekst = wartosc.replace(" ", "").replace("\u00a0", "").replace(",", ".")
    if tekst == "":
        return None
    try:
        return float(tekst)
    except ValueError:
        raise ValueError(f"nie kwota: {wartosc!r}")


def data_iso(wartosc):
    tekst = wartosc.strip()
    if tekst == "":
        return None
    for format_daty in FORMATY_DAT:
        try:
            return datetime.strptime(tekst, format_daty).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"nie data: {wartosc!r}")


def lista(wartosc):
    return [pole for pole in wartosc.split(",") if pole] if wartosc else []


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("wejscie")
parser.add_argument("wyjscie")
parser.add_argument("--separator", default="", help="wymusza separator wejścia (domyślnie wykrywany)")
parser.add_argument("--kwoty", default="")
parser.add_argument("--daty", default="")
parser.add_argument("--sortuj", default="")
parser.add_argument("--unikalne", default="")
argumenty = parser.parse_args()

kodowanie = wykryj_kodowanie(argumenty.wejscie)
separator = argumenty.separator or wykryj_separator(argumenty.wejscie, kodowanie)
tabela = petl.fromcsv(argumenty.wejscie, encoding=kodowanie, delimiter=separator)
tabela = petl.convertall(tabela, lambda v: v.strip())
for kolumna in lista(argumenty.kwoty):
    tabela = petl.convert(tabela, kolumna, kwota, errorvalue="BŁĄD")
for kolumna in lista(argumenty.daty):
    tabela = petl.convert(tabela, kolumna, data_iso, errorvalue="BŁĄD")
if argumenty.unikalne:
    tabela = petl.distinct(tabela, key=argumenty.unikalne)
if argumenty.sortuj:
    locale.setlocale(locale.LC_COLLATE, "pl_PL.UTF-8")
    tabela = petl.addfield(tabela, "_klucz", lambda r: locale.strxfrm(r[argumenty.sortuj] or ""))
    tabela = petl.cutout(petl.sort(tabela, "_klucz"), "_klucz")

petl.tocsv(tabela, argumenty.wyjscie, encoding="utf-8", delimiter=",", lineterminator="\n")
bledy = sum(1 for wiersz in petl.data(petl.fromcsv(argumenty.wyjscie)) if "BŁĄD" in wiersz)
print(f"kodowanie={kodowanie} separator={separator!r} wiersze={petl.nrows(tabela)} wiersze_z_bledem={bledy}")
sys.exit(1 if bledy else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `petl` · danaco-id-0161 · plik `scripts/normalizuj-csv.py`
