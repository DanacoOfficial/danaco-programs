# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/probka/python/sklep.py
import json
import os
import pickle
import sqlite3

from flask import Flask, jsonify, make_response, request, send_file
from markupsafe import escape
from werkzeug.utils import safe_join

app = Flask(__name__)
KATALOG_PLIKOW = "/srv/sklep/pliki"


def polaczenie():
    return sqlite3.connect("/srv/sklep/sklep.db")


@app.route("/produkt")
def produkt():
    nazwa = request.args.get("nazwa", "")
    kursor = polaczenie().cursor()
    kursor.execute(f"SELECT * FROM produkty WHERE nazwa = '{nazwa}'")  # [V:sqli]
    return str(kursor.fetchall())


@app.route("/produkt-bezpieczny")
def produkt_bezpieczny():
    nazwa = request.args.get("nazwa", "")
    kursor = polaczenie().cursor()
    kursor.execute("SELECT * FROM produkty WHERE nazwa = ?", (nazwa,))  # [S:sqli]
    return str(kursor.fetchall())


@app.route("/plik")
def plik():
    nazwa = request.args.get("nazwa", "")
    return send_file(os.path.join(KATALOG_PLIKOW, nazwa))  # [V:sciezka]


@app.route("/plik-bezpieczny")
def plik_bezpieczny():
    nazwa = request.args.get("nazwa", "")
    sciezka = safe_join(KATALOG_PLIKOW, nazwa)
    return send_file(sciezka)  # [S:sciezka]


@app.route("/witaj")
def witaj():
    imie = request.args.get("imie", "")
    return make_response("<h1>Witaj, " + imie + "</h1>")  # [V:xss]


@app.route("/witaj-bezpieczny")
def witaj_bezpieczny():
    imie = request.args.get("imie", "")
    return make_response("<h1>Witaj, " + str(escape(imie)) + "</h1>")  # [S:xss]


@app.route("/koszyk", methods=["POST"])
def koszyk():
    koszyk_klienta = pickle.loads(request.data)  # [V:deserializacja]
    return jsonify(liczba_pozycji=len(koszyk_klienta))


@app.route("/koszyk-bezpieczny", methods=["POST"])
def koszyk_bezpieczny():
    koszyk_klienta = json.loads(request.data)  # [S:deserializacja]
    return jsonify(liczba_pozycji=len(koszyk_klienta))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `assets/probka/python/sklep.py`
