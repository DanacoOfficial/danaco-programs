import sqlite3
from flask import request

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
