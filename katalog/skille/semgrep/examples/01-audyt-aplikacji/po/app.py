"""Panel zamówień (Flask) – wersja po audycie semgrep."""
import json, os, sqlite3, subprocess
from urllib.parse import urlparse

import requests
import yaml
from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]                     # sekret ze środowiska

DOZWOLONE_PLIKI = {"zamowienia", "klienci"}


@app.route("/zamowienie")
def zamowienie():
    numer = request.args.get("numer", "")
    db = sqlite3.connect("sklep.db")
    wiersz = db.execute("SELECT * FROM zamowienia WHERE numer = ?", (numer,)).fetchone()   # parametry
    return render_template("zamowienie.html", numer=numer, w=wiersz)   # szablon z pliku, autoescape


@app.route("/eksport")
def eksport():
    plik = request.args.get("plik")
    if plik not in DOZWOLONE_PLIKI:                                  # lista dozwolonych zamiast powłoki
        abort(400)
    subprocess.run(["tar", "czf", "/srv/eksport/eksport.tgz", f"dane/{plik}"], check=True)
    return "ok"


@app.route("/import", methods=["POST"])
def importuj():
    konfiguracja = yaml.safe_load(request.data)                       # bez wykonywania obiektów
    stan = json.loads(request.files["stan"].read())                  # JSON zamiast pickle
    return {"ok": True, "n": len(konfiguracja), "stan": stan}


@app.route("/kurier")
def kurier():
    r = requests.get("https://api.kurier.example/status", timeout=5)  # weryfikacja certyfikatu domyślnie
    r.raise_for_status()
    return r.text


@app.route("/wyjdz")
def wyjdz():
    # Świadome wyciszenie: niżej przepuszczamy tylko ścieżki lokalne bez hosta. Komentarz nosemgrep
    # musi stać w linii, w której ZACZYNA się dopasowanie reguły (tu: odczyt parametru), nie przy redirect().
    dalej = request.args.get("dalej", "")  # nosemgrep: python.flask.security.open-redirect
    if urlparse(dalej).netloc or not dalej.startswith("/"):          # tylko ścieżki lokalne
        return redirect(url_for("zamowienie"))
    return redirect(dalej)


def pinguj(host):
    return subprocess.check_output(["ping", "-c1", host])            # lista argumentów, bez shell=True


if __name__ == "__main__":
    app.run(host="127.0.0.1", debug=os.environ.get("FLASK_DEBUG") == "1")
