#!/usr/bin/env python3
# skill: csvw2sqlite
# danaco-id: danaco-id-0122
# program: csvw2sqlite
# plik: scripts/podsumowanie-bazy.py
"""Wypisuje podsumowanie bazy SQLite utworzonej przez csvw2sqlite: tabele, kolumny z typami, klucze, liczby wierszy.

Użycie: podsumowanie-bazy.py BAZA.sqlite
Kod wyjścia 1, gdy w bazie nie ma tabel (konwersja przerwana błędem), 2 przy błędnym wywołaniu.
"""
import sqlite3
import sys


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    polaczenie = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
    tabele = [w[0] for w in polaczenie.execute("select name from sqlite_master where type='table' order by name")]
    if not tabele:
        print("brak tabel: konwersja nie zapisała danych", file=sys.stderr)
        return 1
    for tabela in tabele:
        kolumny = list(polaczenie.execute(f'pragma table_info("{tabela}")'))
        liczba = polaczenie.execute(f'select count(*) from "{tabela}"').fetchone()[0]
        opis = ", ".join(f"{k[1]} {k[2]}{' PK' if k[5] else ''}{' NOT NULL' if k[3] else ''}" for k in kolumny)
        print(f'"{tabela}": liczba wierszy {liczba}; {opis}')
        for klucz in polaczenie.execute(f'pragma foreign_key_list("{tabela}")'):
            print(f'  klucz obcy {klucz[3]} -> "{klucz[2]}".{klucz[4]} (usuwanie: {klucz[6]})')
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvw2sqlite` · danaco-id-0122 · plik `scripts/podsumowanie-bazy.py`
