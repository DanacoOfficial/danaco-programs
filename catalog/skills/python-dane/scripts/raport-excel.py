#!/usr/bin/env python-dane
# skill: python-dane
# danaco-id: danaco-id-0198
# program: python-dane
# plik: scripts/raport-excel.py
"""Użycie: python-dane raport-excel.py WYNIK.xlsx [WEJŚCIE.csv]
Zapisuje raport Excel przez xlsxwriter (nagłówek, formaty liczb, szerokości, filtr, formatowanie warunkowe)
i odczytuje go z powrotem przez polars.read_excel (silnik calamine z fastexcel) dla kontroli sum.
Bez WEJŚCIE.csv tworzy dane przykładowe; CSV musi mieć kolumny: miasto, produkt, kwota, marza (ułamek)."""
import sys

import pandas as pd
import polars as pl

if len(sys.argv) < 2:
    sys.exit("Użycie: raport-excel.py WYNIK.xlsx [WEJŚCIE.csv]")
wynik = sys.argv[1]
if len(sys.argv) > 2:
    df = pd.read_csv(sys.argv[2])
else:
    df = pd.DataFrame({
        "miasto": ["Warszawa", "Kraków", "Łódź", "Gdańsk", "Poznań"],
        "produkt": ["Kawa", "Herbata", "Kawa", "Sok", "Herbata"],
        "kwota": [1234567.5, 45210.0, 98000.25, 12500.0, 310000.0],
        "marza": [0.215, -0.034, 0.12, 0.05, 0.3],
    })

with pd.ExcelWriter(wynik, engine="xlsxwriter") as xw:
    df.to_excel(xw, sheet_name="Sprzedaż", index=False, startrow=1, header=False)
    wb, ws = xw.book, xw.sheets["Sprzedaż"]
    naglowek = wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1F4E78",
                              "border": 1, "align": "center", "valign": "vcenter"})
    zl = wb.add_format({"num_format": '#,##0.00 "zł"'})
    proc = wb.add_format({"num_format": "0.0%"})
    ujemna = wb.add_format({"font_color": "#9C0006", "bg_color": "#FFC7CE"})
    for i, nazwa in enumerate(df.columns):
        ws.write(0, i, nazwa, naglowek)
    ws.set_column("A:B", 14)
    ws.set_column("C:C", 18, zl)
    ws.set_column("D:D", 10, proc)
    n = len(df)
    ws.conditional_format(1, 2, n, 2, {"type": "data_bar", "bar_color": "#63BE7B"})
    ws.conditional_format(1, 3, n, 3, {"type": "cell", "criteria": "<", "value": 0, "format": ujemna})
    ws.freeze_panes(1, 0)
    ws.autofilter(0, 0, n, len(df.columns) - 1)

z_pliku = pl.read_excel(wynik, sheet_name="Sprzedaż")
zgodne = abs(z_pliku["kwota"].sum() - df["kwota"].sum()) < 0.005
print(f"wiersze={z_pliku.height} suma_kwot={z_pliku['kwota'].sum():.2f} zgodna_ze_zrodlem={zgodne}")
if not zgodne:
    sys.exit(1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dane` · danaco-id-0198 · plik `scripts/raport-excel.py`
