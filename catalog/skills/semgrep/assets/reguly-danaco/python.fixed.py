# skill: semgrep · danaco-id-0086 · program: semgrep · pliki: assets/reguly-danaco/python.py (test reguł) i python.fixed.py (oczekiwany wynik autopoprawki)
import os
import sqlite3

import requests
from flask import Flask, request

app = Flask(__name__)

# ruleid: danaco-sekret-w-kodzie
app.secret_key = "tajny-klucz-produkcja-2026"
# ruleid: danaco-sekret-w-kodzie
app.config["SECRET_KEY"] = "inny-tajny-klucz-123"
# ruleid: danaco-sekret-w-kodzie
HASLO_BAZY = "Haslo-Do-Bazy-1"
# ok: danaco-sekret-w-kodzie
HASLO_BAZY = os.environ["HASLO_BAZY"]
# ok: danaco-sekret-w-kodzie
TOKEN_NAGLOWEK = "Bearer"
# ok: danaco-sekret-w-kodzie
NAZWA_SKLEPU = "Sklep Danaco sp. z o.o."


def zle_fstring():
    numer = request.args.get("numer")
    db = sqlite3.connect("x.db")
    # ruleid: danaco-sql-z-danych-zadania
    return db.execute(f"SELECT * FROM zamowienia WHERE numer = '{numer}'")

def zle_konkatenacja():
    n = request.form["nazwa"]
    q = "DELETE FROM klienci WHERE nazwa = '" + n + "'"
    # ruleid: danaco-sql-z-danych-zadania
    sqlite3.connect("x.db").cursor().execute(q)

def dobrze_parametry():
    numer = request.args.get("numer")
    # ok: danaco-sql-z-danych-zadania
    return sqlite3.connect("x.db").execute("SELECT * FROM zamowienia WHERE numer = ?", (numer,))

def dobrze_rzutowanie():
    ile = int(request.args.get("ile"))
    # ok: danaco-sql-z-danych-zadania
    return sqlite3.connect("x.db").execute(f"SELECT * FROM zamowienia LIMIT {ile}")


# ruleid: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status", timeout=30)
# ruleid: danaco-requests-bez-timeout
requests.post("https://api.example.pl/zamowienie", json={"a": 1}, timeout=30)
# ok: danaco-requests-bez-timeout
requests.get("https://api.example.pl/status", timeout=5)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `semgrep` · danaco-id-0086 · pliki `assets/reguly-danaco/python.py` i `python.fixed.py`
