"""Panel zamówień (Flask) – wersja z typowymi błędami bezpieczeństwa do audytu."""
import os, pickle, sqlite3, subprocess
import requests, yaml
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
app.secret_key = "tajny-klucz-produkcja-2026"


@app.route("/zamowienie")
def zamowienie():
    numer = request.args.get("numer")
    db = sqlite3.connect("sklep.db")
    wiersz = db.execute(f"SELECT * FROM zamowienia WHERE numer = '{numer}'").fetchone()
    return render_template_string("<h1>Zamówienie " + numer + "</h1>{{ w }}", w=wiersz)


@app.route("/eksport")
def eksport():
    plik = request.args.get("plik")
    os.system("tar czf /tmp/eksport.tgz " + plik)
    return "ok"


@app.route("/import", methods=["POST"])
def importuj():
    konfiguracja = yaml.load(request.data, Loader=yaml.Loader)
    stan = pickle.loads(request.files["stan"].read())
    return {"ok": True, "n": len(konfiguracja), "stan": str(stan)}


@app.route("/kurier")
def kurier():
    r = requests.get("https://api.kurier.example/status", verify=False, timeout=5)
    return r.text


@app.route("/wyjdz")
def wyjdz():
    return redirect(request.args.get("dalej"))


def pinguj(host):
    return subprocess.check_output(f"ping -c1 {host}", shell=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
