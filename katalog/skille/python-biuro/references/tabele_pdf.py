#!/usr/bin/env python3
"""Tabele z PDF do jednej czystej tabeli (CSV/XLSX) z kontrola jakosci.

Uzycie: python-biuro tabele_pdf.py plik.pdf wynik.csv|wynik.xlsx [--strony 1-end] [--tryb lattice|stream|network]
                                   [--suma KOLUMNA=KWOTA]
- czyta tabele ze wszystkich stron (domyslnie lattice; gdy 0 tabel - probuje network),
- pierwszy wiersz kazdej tabeli traktuje jako naglowek, usuwa powtorzone naglowki stron,
- skleja tabele o tych samych naglowkach (tabela wielostronicowa),
- liczby w zapisie polskim („1 234,56”, twarde spacje) zamienia na liczby,
- wypisuje accuracy/whitespace kazdej tabeli i sprawdza sume kolumny z kwota z dokumentu.
Kod wyjscia: 0 - OK, 1 - ostrzezenia (niska dokladnosc, suma niezgodna), 2 - brak tabel.
"""
import argparse
import re
import sys

import camelot
import pandas as pd

LICZBA = re.compile(r"^-?[\d\s  ]+(,\d+)?$")


def na_liczbe(s):
    s = str(s).strip()
    if s and LICZBA.match(s):
        s = re.sub(r"[\s\u00a0\u202f]", "", s)
        return float(s.replace(",", ".")) if "," in s else int(s)
    return s


def main():
    a = argparse.ArgumentParser()
    a.add_argument("pdf"); a.add_argument("wynik")
    a.add_argument("--strony", default="1-end")
    a.add_argument("--tryb", default="lattice")
    a.add_argument("--suma")
    a.add_argument("--obszar", help="x1,y1,x2,y2 w pt od lewego dolnego rogu (table_areas camelot)")
    o = a.parse_args()
    dod = {"table_areas": [o.obszar]} if o.obszar else {}
    tabele = camelot.read_pdf(o.pdf, pages=o.strony, flavor=o.tryb, **dod)
    if len(tabele) == 0 and o.tryb == "lattice":
        print("lattice: 0 tabel - probuje network (tabela bez linii)")
        tabele = camelot.read_pdf(o.pdf, pages=o.strony, flavor="network")
    if len(tabele) == 0:
        print("BLAD: brak tabel - skan (OCR: ocrmypdf -l pol) albo tabela bez linii (--tryb network)")
        sys.exit(2)
    kod = 0
    grupy = {}
    for t in tabele:
        r = t.parsing_report
        ostrz = r["accuracy"] < 95 or r["whitespace"] > 30
        print(f"strona {r['page']}: {t.shape[0]}x{t.shape[1]}, accuracy {r['accuracy']:.1f}, whitespace {r['whitespace']:.1f}{'  <- sprawdz' if ostrz else ''}")
        kod = 1 if ostrz else kod
        df = t.df.copy()
        naglowek = tuple(c.replace("\n", " ").strip() for c in df.iloc[0])
        df = df[1:]
        df = df[[tuple(c.replace("\n", " ").strip() for c in w) != naglowek for w in df.itertuples(index=False)]]
        df.columns = naglowek
        grupy.setdefault(naglowek, []).append(df)
    wyniki = [pd.concat(v, ignore_index=True) for v in grupy.values()]
    df = max(wyniki, key=len)
    if len(wyniki) > 1:
        print(f"uwaga: {len(wyniki)} rozne tabele (rozne naglowki) - zapisuje najwieksza ({len(df)} wierszy)")
    df = df.apply(lambda kol: kol.map(lambda x: na_liczbe(str(x).replace("\n", " "))))
    if o.suma:
        kol, kwota = o.suma.split("=")
        s = pd.to_numeric(df[kol], errors="coerce").sum()
        oczek = float(kwota.replace(" ", "").replace(",", "."))
        zgodne = abs(s - oczek) < 0.005
        print(f"suma {kol}: {s:.2f} vs {oczek:.2f} -> {'ZGODNA' if zgodne else 'NIEZGODNA'}")
        kod = kod if zgodne else 1
    (df.to_excel if o.wynik.endswith(".xlsx") else lambda p, index: df.to_csv(p, index=index))(o.wynik, index=False)
    print(f"zapisano {o.wynik}: {len(df)} wierszy, kolumny: {list(df.columns)}")
    sys.exit(kod)


if __name__ == "__main__":
    main()
