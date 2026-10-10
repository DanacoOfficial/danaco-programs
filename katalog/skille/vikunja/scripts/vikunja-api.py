#!/usr/bin/env python3
# skill: vikunja · danaco-id: danaco-id-1113 · program: vikunja · plik: scripts/vikunja-api.py
"""Wywołanie REST API Vikunji: login (JWT do pliku 600) albo żądanie z tokenem z pliku; wypisuje kod HTTP i treść."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def zadanie(metoda, adres, token=None, dane=None):
    naglowki = {"Content-Type": "application/json"}
    if token:
        naglowki["Authorization"] = "Bearer " + token
    tresc = json.dumps(dane).encode() if dane is not None else None
    z = urllib.request.Request(adres, data=tresc, headers=naglowki, method=metoda)
    try:
        with urllib.request.urlopen(z, timeout=20) as o:
            return o.status, o.read().decode()
    except urllib.error.HTTPError as blad:
        return blad.code, blad.read().decode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("adres", help="adres instancji, np. http://127.0.0.1:18150")
    p.add_argument("--login", nargs=3, metavar=("UZYTKOWNIK", "PLIK_HASLA", "PLIK_TOKENU"))
    p.add_argument("--token", help="plik z tokenem (JWT albo tk_…)")
    p.add_argument("metoda", nargs="?", default="GET")
    p.add_argument("sciezka", nargs="?", default="/info")
    p.add_argument("dane", nargs="?", help="treść JSON")
    p.add_argument("--pole-do-pliku", nargs=2, metavar=("POLE", "PLIK"),
                   help="zapisz pole odpowiedzi do pliku 600 zamiast wypisywać treść")
    a = p.parse_args()
    baza = a.adres.rstrip("/") + "/api/v1"
    if a.login:
        uzytkownik, plik_hasla, plik_tokenu = a.login
        haslo = open(plik_hasla, encoding="utf-8").read().strip()
        kod, tresc = zadanie("POST", baza + "/login", dane={"username": uzytkownik, "password": haslo})
        if kod != 200:
            sys.exit(f"logowanie nieudane: {kod} {tresc}")
        fd = os.open(plik_tokenu, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(json.loads(tresc)["token"])
        print(f"zalogowano: {uzytkownik}")
        return
    token = open(a.token, encoding="utf-8").read().strip() if a.token else None
    kod, tresc = zadanie(a.metoda, baza + a.sciezka, token, json.loads(a.dane) if a.dane else None)
    if a.pole_do_pliku and kod < 300:
        pole, plik = a.pole_do_pliku
        fd = os.open(plik, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(str(json.loads(tresc)[pole]))
        print(kod, f"pole {pole} zapisane w {plik}")
        return
    print(kod, tresc)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
