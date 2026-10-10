# skill: pwmigrate · danaco-id: danaco-id-0196 · program: pwmigrate · plik: assets/modele-klienci.py
# Wzorcowy moduł modeli Peewee: tabela klienci z dodanym polem email (do przepisu generate/diff).
from peewee import Model, SqliteDatabase, TextField

db = SqliteDatabase(None)


class Klienci(Model):
    nazwa = TextField()
    email = TextField(null=True)

    class Meta:
        database = db
        table_name = "klienci"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwmigrate` · danaco-id-0196 · plik `assets/modele-klienci.py`
