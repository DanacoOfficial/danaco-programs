#!/usr/bin/env python3
# skill: python3
# danaco-id: danaco-id-0841
# program: python3
# plik: scripts/kolejka-sqlite.py
"""Wznawialna kolejka plików w SQLite (peewee): dopisuje pliki z argumentów, oznacza pierwszy jako gotowy, wypisuje stan.

Użycie: kolejka-sqlite.py BAZA.db PLIK [PLIK ...]
Ponowne uruchomienie z tymi samymi plikami nie dubluje wpisów.
"""
import sys

import peewee as pw


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit("użycie: kolejka-sqlite.py BAZA.db PLIK [PLIK ...]")
    db = pw.SqliteDatabase(sys.argv[1], pragmas={"journal_mode": "wal", "busy_timeout": 5000})

    class Plik(pw.Model):
        sciezka = pw.CharField(unique=True)
        status = pw.CharField(default="nowy", index=True)

        class Meta:
            database = db

    db.create_tables([Plik])
    pliki = sys.argv[2:]
    with db.atomic():
        for nazwa in pliki:
            Plik.insert(sciezka=nazwa).on_conflict_ignore().execute()
    Plik.update(status="gotowy").where(Plik.sciezka == pliki[0]).execute()
    stan = Plik.select(Plik.status, pw.fn.COUNT(Plik.id).alias("n")).group_by(Plik.status)
    print(sorted((r.status, r.n) for r in stan))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python3` · danaco-id-0841 · plik `scripts/kolejka-sqlite.py`
