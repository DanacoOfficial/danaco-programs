#!/usr/bin/env python3
# skill: python-formaty
# danaco-id: danaco-id-0439
# program: python-formaty
# plik: scripts/arkusz.py
"""Zestawienie faktur XLSX z formułami (openpyxl) i przeliczenie formuł bez Excela (formulas).

Użycie (interpreter python-formaty, najlepiej z -W ignore):
  arkusz.py utworz WYNIK.xlsx            zestawienie 3 faktur: formuły VAT i brutto, kwoty w zł, daty
  arkusz.py przelicz PLIK.xlsx A1 B2…    wartości wskazanych komórek pierwszego arkusza po przeliczeniu
openpyxl zapisuje formuły bez wyników, więc odczyt wartości (calamine, pandas) daje puste komórki;
przelicz liczy je pakietem formulas tak jak Excel.
"""
import datetime
import sys

FAKTURY = [("FV/1/10/2026", datetime.date(2026, 10, 1), 1000.50),
           ("FV/2/10/2026", datetime.date(2026, 10, 2), 2500.00),
           ("FV/3/10/2026", datetime.date(2026, 10, 3), 2501.36)]


def utworz(sciezka):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    skoroszyt = Workbook()
    arkusz = skoroszyt.active
    arkusz.title = "Faktury"
    arkusz.append(["Nr", "Data", "Netto", "VAT 23%", "Brutto"])
    for wiersz, (numer, data, netto) in enumerate(FAKTURY, start=2):
        arkusz.append([numer, data, netto, f"=ROUND(C{wiersz}*0.23,2)", f"=C{wiersz}+D{wiersz}"])
    ostatni = len(FAKTURY) + 1
    arkusz.append(["Razem", None] + [f"=SUM({k}2:{k}{ostatni})" for k in "CDE"])
    for komorka in arkusz[1]:
        komorka.font = Font(bold=True, color="FFFFFF")
        komorka.fill = PatternFill("solid", fgColor="1F3A5F")
    for wiersz in arkusz.iter_rows(min_row=2, min_col=3, max_col=5):
        for komorka in wiersz:
            komorka.number_format = '#,##0.00 "zł"'
    for wiersz in arkusz.iter_rows(min_row=2, min_col=2, max_col=2):
        for komorka in wiersz:
            komorka.number_format = "DD.MM.YYYY"
    arkusz.freeze_panes = "A2"
    arkusz.auto_filter.ref = arkusz.dimensions
    skoroszyt.save(sciezka)
    print(f"zapisano {sciezka}: {len(FAKTURY)} faktury, formuły w kolumnach D i E")


def przelicz(sciezka, komorki):
    import formulas
    from python_calamine import CalamineWorkbook
    nazwa_arkusza = CalamineWorkbook.from_path(sciezka).sheet_names[0].upper()
    wyniki = formulas.ExcelModel().loads(sciezka).finish().calculate()
    for komorka in komorki:
        for klucz, wartosc in wyniki.items():
            if klucz.upper().endswith(f"{nazwa_arkusza}'!{komorka.upper()}"):
                print(f"{komorka.upper()} = {wartosc.value[0][0]}")
                break
        else:
            print(f"{komorka.upper()}: brak w wyniku")


def main():
    if sys.argv[1:2] == ["utworz"] and len(sys.argv) == 3:
        utworz(sys.argv[2])
    elif sys.argv[1:2] == ["przelicz"] and len(sys.argv) >= 4:
        przelicz(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-formaty` · danaco-id-0439 · plik `scripts/arkusz.py`
