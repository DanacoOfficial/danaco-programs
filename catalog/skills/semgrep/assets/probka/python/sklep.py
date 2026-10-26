# skill: semgrep · danaco-id-0086 · program: semgrep · plik: assets/probka/python/sklep.py
import hashlib
import os
import pickle
import sqlite3
import subprocess

import requests
import yaml
from flask import Flask, redirect, render_template, render_template_string, request

app = Flask(__name__)
app.secret_key = "tajny-klucz-produkcyjny-2026"  # [V:sekret]
BAZA = sqlite3.connect("sklep.db", check_same_thread=False)


@app.route("/zamowienie")
def zamowienie():
    numer = request.args.get("numer", "")
    kursor = BAZA.cursor()
    kursor.execute(f"SELECT * FROM zamowienia WHERE numer = '{numer}'")  # [V:sqli]
    kursor.execute("SELECT * FROM zamowienia WHERE numer = ?", (numer,))  # [S:sqli]
    return str(kursor.fetchall())


@app.route("/ping")
def ping():
    host = request.args.get("host", "")
    subprocess.run("ping -c1 " + host, shell=True)  # [V:polecenie]
    subprocess.run(["ping", "-c1", host])  # [S:polecenie]
    return "ok"


@app.route("/kopia")
def kopia():
    os.system("tar czf /tmp/kopia.tgz " + request.args["katalog"])  # [V:polecenie]
    subprocess.run(["tar", "czf", "/tmp/kopia.tgz", "/srv/dane"], check=True)  # [S:polecenie]
    return "ok"


@app.route("/pobierz")
def pobierz():
    adres = request.args.get("url", "")
    odpowiedz = requests.get(adres, timeout=5)  # [V:ssrf]
    requests.get("https://api.example.pl/kursy", timeout=5)  # [S:ssrf]
    return odpowiedz.text


@app.route("/wczytaj", methods=["POST"])
def wczytaj():
    obiekt = pickle.loads(request.data)  # [V:deserializacja]
    konfig = yaml.load(request.data)  # [V:deserializacja]
    bezpieczny = yaml.safe_load(request.data)  # [S:deserializacja]
    return str((obiekt, konfig, bezpieczny))


@app.route("/powitanie")
def powitanie():
    imie = request.args.get("imie", "")
    return render_template_string("<h1>Witaj " + imie + "</h1>")  # [V:ssti]


@app.route("/powitanie-plik")
def powitanie_plik():
    return render_template("powitanie.html", imie=request.args.get("imie", ""))  # [S:ssti]


@app.route("/wyjscie")
def wyjscie():
    cel = request.args.get("dalej", "/")  # [V:przekierowanie]
    return redirect(cel)


@app.route("/panel-wejscie")
def panel_wejscie():
    return redirect("/panel")  # [S:przekierowanie]


@app.route("/oblicz")
def oblicz():
    return str(eval(request.args.get("wyrazenie", "0")))  # [V:eval]


def skrot_hasla(haslo):
    return hashlib.md5(haslo.encode()).hexdigest()  # [V:kryptografia]


def etag(tresc):
    return hashlib.sha256(tresc).hexdigest()  # [S:kryptografia]


def zewnetrzne():
    return requests.get("https://wewnetrzny.example.pl/zdrowie", verify=False, timeout=5)  # [V:tls]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `semgrep` · danaco-id-0086 · plik `assets/probka/python/sklep.py`
