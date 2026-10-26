#!/usr/bin/env python3
# skill: camelot
# danaco-id: danaco-id-0376
# program: camelot
# plik: scripts/tabele_pdf.py
"""Tabele z PDF do jednej czystej tabeli CSV albo XLSX z kontrolą jakości.

Użycie: python-biuro tabele_pdf.py plik.pdf wynik.csv|wynik.xlsx [--strony 1-end]
        [--tryb lattice|stream|network|hybrid] [--obszar x1,y1,x2,y2] [--suma KOLUMNA=KWOTA]

Czyta tabele ze wszystkich stron (lattice, a przy 0 tabel network), pierwszy wiersz każdej tabeli
traktuje jako nagłówek, usuwa powtórzone nagłówki stron, skleja tabele o tym samym nagłówku,
zamienia liczby w zapisie polskim na liczby i porównuje sumę kolumny z kwotą z dokumentu.
Kod wyjścia: 0 poprawnie, 1 ostrzeżenia (niska dokładność, suma niezgodna), 2 brak tabel.
"""
import argparse
import re
import sys

import camelot
import pandas as pd

LICZBA = re.compile(r"^-?[\d\s\u00a0\u202f]+(,\d+)?$")


def na_liczbe(tekst):
    tekst = str(tekst).replace("\n", " ").strip()
    if tekst and LICZBA.match(tekst):
        cyfry = re.sub(r"[\s\u00a0\u202f]", "", tekst)
        return float(cyfry.replace(",", ".")) if "," in cyfry else int(cyfry)
    return tekst


def oczysc(wiersz):
    return tuple(str(c).replace("\n", " ").strip() for c in wiersz)


def main():
    parser = argparse.ArgumentParser(description="Tabele z PDF do CSV albo XLSX z kontrolą sumy.")
    parser.add_argument("pdf")
    parser.add_argument("wynik")
    parser.add_argument("--strony", default="1-end")
    parser.add_argument("--tryb", default="lattice")
    parser.add_argument("--obszar", help="x1,y1,x2,y2 w pt; y liczone od dołu strony")
    parser.add_argument("--suma", help="KOLUMNA=KWOTA, np. 'Kwota=2229,76'")
    arg = parser.parse_args()

    dodatkowe = {"table_areas": [arg.obszar]} if arg.obszar else {}
    tabele = camelot.read_pdf(arg.pdf, pages=arg.strony, flavor=arg.tryb, **dodatkowe)
    if len(tabele) == 0 and arg.tryb == "lattice":
        print("lattice: 0 tabel, próba trybu network (tabela bez linii)")
        tabele = camelot.read_pdf(arg.pdf, pages=arg.strony, flavor="network")
    if len(tabele) == 0:
        print("BŁĄD: brak tabel; skan bez warstwy tekstu (ocrmypdf -l pol) albo tabela bez linii")
        sys.exit(2)

    kod = 0
    grupy = {}
    for tabela in tabele:
        raport = tabela.parsing_report
        slaba = raport["accuracy"] < 95 or raport["whitespace"] > 30
        print(f"strona {raport['page']}: {tabela.shape[0]}x{tabela.shape[1]}, "
              f"accuracy {raport['accuracy']:.1f}, whitespace {raport['whitespace']:.1f}"
              f"{'  <- sprawdź' if slaba else ''}")
        kod = 1 if slaba else kod
        df = tabela.df.copy()
        naglowek = oczysc(df.iloc[0])
        df = df[1:]
        df = df[[oczysc(w) != naglowek for w in df.itertuples(index=False)]]
        df.columns = naglowek
        grupy.setdefault(naglowek, []).append(df)

    zlaczone = [pd.concat(czesci, ignore_index=True) for czesci in grupy.values()]
    df = max(zlaczone, key=len)
    if len(zlaczone) > 1:
        print(f"uwaga: {len(zlaczone)} różne nagłówki, zapisano największą tabelę ({len(df)} wierszy)")
    df = df.apply(lambda kolumna: kolumna.map(na_liczbe))

    if arg.suma:
        kolumna, kwota = arg.suma.split("=")
        suma = pd.to_numeric(df[kolumna], errors="coerce").sum()
        oczekiwana = float(re.sub(r"[\s\u00a0\u202f]", "", kwota).replace(",", "."))
        zgodna = abs(suma - oczekiwana) < 0.005
        print(f"suma {kolumna}: {suma:.2f} vs {oczekiwana:.2f} -> {'ZGODNA' if zgodna else 'NIEZGODNA'}")
        kod = kod if zgodna else 1

    if arg.wynik.endswith(".xlsx"):
        df.to_excel(arg.wynik, index=False)
    else:
        df.to_csv(arg.wynik, index=False)
    print(f"zapisano {arg.wynik}: {len(df)} wierszy, kolumny: {list(df.columns)}")
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `camelot` · danaco-id-0376 · plik `scripts/tabele_pdf.py`
