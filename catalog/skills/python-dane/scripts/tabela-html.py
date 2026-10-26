#!/usr/bin/env python-dane
# skill: python-dane
# danaco-id: danaco-id-0198
# program: python-dane
# plik: scripts/tabela-html.py
"""Użycie: python-dane tabela-html.py WYNIK.html
Składa tabelę great_tables z polskim formatem kwot (fmt_currency stawia „zł” przed liczbą, więc fmt_number z pattern) i procentów, skalą kolorów i źródłem danych
i zapisuje samodzielny plik HTML (styl w znaczniku <style>, bez odwołań do sieci)."""
import sys

import polars as pl
from great_tables import GT, loc, style

if len(sys.argv) != 2:
    sys.exit("Użycie: tabela-html.py WYNIK.html")
df = pl.DataFrame({
    "miasto": ["Warszawa", "Kraków", "Łódź", "Gdańsk"],
    "sprzedaz": [4210500.5, 2930000.0, 1702300.75, 1100000.0],
    "zmiana": [0.081, -0.024, 0.153, 0.0],
})
tabela = (
    GT(df, rowname_col="miasto")
    .tab_header(title="Sprzedaż według miast", subtitle="I kwartał 2026")
    .cols_label(sprzedaz="Sprzedaż", zmiana="Zmiana r/r")
    .fmt_number(columns="sprzedaz", decimals=2, locale="pl", pattern="{x} zł")
    .fmt_percent(columns="zmiana", decimals=1, locale="pl", force_sign=True)
    .data_color(columns="zmiana", palette=["#C0392B", "#FFFFFF", "#1E8449"], domain=[-0.2, 0.2])
    .tab_style(style=style.text(weight="bold"), locations=loc.body(columns="sprzedaz"))
    .tab_source_note("Źródło: dane przykładowe")
)
with open(sys.argv[1], "w", encoding="utf-8") as plik:
    plik.write(tabela.as_raw_html())
print(f"zapisano {sys.argv[1]}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dane` · danaco-id-0198 · plik `scripts/tabela-html.py`
