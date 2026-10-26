#!/usr/bin/env python3
# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/waliduj-fa3.py
"""Waliduje plik XML faktury FA(3) schematem dostarczonym z modułem l10n_pl_edi.
Użycie: waliduj-fa3.py fa3.xml   Kod wyjścia 1 i lista błędów z numerami wierszy, gdy plik nie jest zgodny.
Schemat importuje typy z adresów crd.gov.pl, więc parser wymaga dostępu do sieci; bez sieci pobierz pliki zależne
i zmień schemaLocation na ścieżki lokalne. Uruchamiaj Pythonem środowiska Odoo (ma lxml):
/danaco-nexus/danaco-programs/applications/odoo/srodowisko/bin/python waliduj-fa3.py fa3.xml"""
import sys

from lxml import etree

SCHEMAT = "/danaco-nexus/danaco-programs/applications/odoo/program/addons/l10n_pl_edi/data/fa3_schema.xsd"


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: waliduj-fa3.py fa3.xml")
    schemat = etree.XMLSchema(etree.parse(SCHEMAT, etree.XMLParser(no_network=False)))
    dokument = etree.parse(sys.argv[1])
    if schemat.validate(dokument):
        print("FA(3) zgodna ze schematem")
        return
    for blad in schemat.error_log:
        print(f"linia {blad.line}: {blad.message}")
    sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/waliduj-fa3.py`
