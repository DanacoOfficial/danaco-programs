# skill: pysemgrep · danaco-id: danaco-id-0084 · program: pysemgrep · plik: assets/aplikacja-probna.py — celowo podatna aplikacja Flask do przepisów
import sqlite3, subprocess
from flask import Flask, request
app = Flask(__name__)
@app.route("/u")
def u():
    db = sqlite3.connect("a.db")
    return str(db.execute(f"SELECT * FROM u WHERE n = '{request.args['n']}'").fetchall())
@app.route("/p")
def p():
    subprocess.run("ping " + request.args["h"], shell=True)
    return "ok"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pysemgrep` · danaco-id-0084 · plik `assets/aplikacja-probna.py`
