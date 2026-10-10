# skill: flask
# danaco-id: danaco-id-1079
# program: flask
# plik: assets/szkielet-app.py
from flask import Flask, abort, jsonify, render_template_string, request
import click

STRONA = "<!doctype html><html lang=\"pl\"><meta charset=\"utf-8\"><title>{{ tytul }}</title><h1>{{ tytul }}</h1><p>{{ tresc }}</p></html>"


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_prefixed_env("APP")
    if config:
        app.config.update(config)

    @app.get("/")
    def start():
        return render_template_string(STRONA, tytul="Start", tresc=request.args.get("t", ""))

    @app.get("/zdrowie")
    def zdrowie():
        return jsonify(stan="ok")

    @app.get("/api/suma")
    def suma():
        try:
            return jsonify(wynik=int(request.args["a"]) + int(request.args["b"]))
        except (KeyError, ValueError):
            abort(400, "Podaj liczby całkowite a i b.")

    @app.errorhandler(400)
    def zle_zapytanie(blad):
        return jsonify(blad=blad.description), 400

    @app.cli.command("sprawdz")
    def sprawdz():
        klient = app.test_client()
        assert klient.get("/zdrowie").json == {"stan": "ok"}
        assert klient.get("/api/suma?a=1&b=2").json["wynik"] == 3
        assert klient.get("/api/suma?a=x").status_code == 400
        assert "&lt;script&gt;" in klient.get("/?t=<script>").text
        click.echo("trasy: OK")

    return app

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flask` · danaco-id-1079 · plik `assets/szkielet-app.py`
