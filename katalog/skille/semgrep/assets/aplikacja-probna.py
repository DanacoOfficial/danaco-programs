# skill: semgrep · danaco-id-0086 · program: semgrep · plik: assets/aplikacja-probna.py
import sqlite3, subprocess, requests
from flask import Flask, request
app = Flask(__name__)

@app.route("/z")
def z():
    n = request.args.get("n")
    cur = sqlite3.connect("x.db").cursor()
    cur.execute(f"SELECT * FROM t WHERE n = '{n}'")
    subprocess.run("ping " + n, shell=True)
    return requests.get("https://example.com/api").text


# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `semgrep` · danaco-id-0086 · plik `assets/aplikacja-probna.py`
