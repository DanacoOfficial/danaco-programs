# skill: pwmigrate · danaco-id: danaco-id-0196 · program: pwmigrate · plik: assets/migracja-z-bledem.py
# Migracja, której druga zmiana odwołuje się do nieistniejącej tabeli: pokazuje wycofanie całości.
from peewee import CharField, TextField


def up(migrator, db):
    migrator.migrate(migrator.add_column("klienci", "nip", CharField(max_length=10, null=True)))
    migrator.migrate(migrator.add_column("brak_tabeli", "x", TextField(null=True)))


def down(migrator, db):
    migrator.migrate(migrator.drop_column("klienci", "nip"))
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwmigrate` · danaco-id-0196 · plik `assets/migracja-z-bledem.py`
