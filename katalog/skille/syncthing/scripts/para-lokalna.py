#!/usr/bin/env python3
# skill: syncthing
# danaco-id: danaco-id-0345
# program: syncthing
# plik: scripts/para-lokalna.py
"""Dwie instancje Syncthing na pętli 127.0.0.1, sparowane, ze wspólnym folderem `wspolny`.

Test konfiguracji, transferu, wersjonowania i konfliktów bez sieci zewnętrznej: bez discovery,
przekaźników i NAT. Klucz API jest losowy, trafia tylko do pliku KATALOG/klucz-api (0600).

Użycie:
  para-lokalna.py KATALOG start [--porty GUI_A,GUI_B,SYNC_A,SYNC_B]
  para-lokalna.py KATALOG stop
Po starcie: dane A w KATALOG/A/dane, dane B w KATALOG/B/dane, porty GUI w KATALOG/porty.
"""
import argparse
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request

ST = "syncthing"


def api(klucz, port, metoda, sciezka, dane=None):
    zadanie = urllib.request.Request(
        f"http://127.0.0.1:{port}{sciezka}", method=metoda,
        data=None if dane is None else json.dumps(dane).encode(),
        headers={"X-API-Key": klucz, "Content-Type": "application/json"})
    with urllib.request.urlopen(zadanie, timeout=10) as odp:
        tresc = odp.read()
        return json.loads(tresc) if tresc else None


def czekaj_na_gui(klucz, port):
    for _ in range(120):
        try:
            if api(klucz, port, "GET", "/rest/noauth/health")["status"] == "OK":
                return
        except (urllib.error.URLError, ConnectionError):
            time.sleep(0.5)
    sys.exit(f"instancja na porcie {port} nie odpowiada")


def start(katalog, porty):
    g1, g2, s1, s2 = porty
    klucz = secrets.token_urlsafe(24)
    procesy = {}
    for nazwa, gport in (("A", g1), ("B", g2)):
        home = f"{katalog}/{nazwa}/konfig"
        if not os.path.exists(f"{home}/config.xml"):
            subprocess.run([ST, "generate", f"--home={home}"], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.makedirs(f"{katalog}/{nazwa}/dane", exist_ok=True)
        log = open(f"{katalog}/{nazwa}/syncthing.log", "a")
        procesy[nazwa] = subprocess.Popen(
            [ST, "serve", f"--home={home}", "--no-browser", "--no-restart", "--no-port-probing",
             f"--gui-address=127.0.0.1:{gport}", f"--gui-apikey={klucz}"],
            stdout=log, stderr=log, start_new_session=True)
    ids = {}
    for gport in (g1, g2):
        czekaj_na_gui(klucz, gport)
        ids[gport] = api(klucz, gport, "GET", "/rest/system/status")["myID"]
    for gport, sport, inny, isport, nazwa in ((g1, s1, g2, s2, "A"), (g2, s2, g1, s1, "B")):
        api(klucz, gport, "PATCH", "/rest/config/options", {
            "listenAddresses": [f"tcp://127.0.0.1:{sport}"], "globalAnnounceEnabled": False,
            "localAnnounceEnabled": False, "relaysEnabled": False, "natEnabled": False,
            "urAccepted": -1, "crashReportingEnabled": False})
        api(klucz, gport, "PUT", f"/rest/config/devices/{ids[inny]}", {
            "deviceID": ids[inny], "name": "para", "addresses": [f"tcp://127.0.0.1:{isport}"]})
        api(klucz, gport, "PUT", "/rest/config/folders/wspolny", {
            "id": "wspolny", "label": "wspolny", "path": f"{katalog}/{nazwa}/dane",
            "type": "sendreceive", "fsWatcherEnabled": True,
            "devices": [{"deviceID": ids[g1]}, {"deviceID": ids[g2]}]})
    with open(f"{katalog}/klucz-api", "w") as plik:
        plik.write(klucz)
    os.chmod(f"{katalog}/klucz-api", 0o600)
    with open(f"{katalog}/porty", "w") as plik:
        plik.write(f"GUI_A={g1}\nGUI_B={g2}\n")
    for _ in range(90):
        polaczenie = api(klucz, g1, "GET", "/rest/system/connections")["connections"].get(ids[g2], {})
        if polaczenie.get("connected"):
            print("A:", ids[g1][:7], "B:", ids[g2][:7])
            print("polaczone:", polaczenie.get("type"))
            return
        time.sleep(1)
    sys.exit(f"brak połączenia, dziennik: {katalog}/A/syncthing.log")


def stop(katalog):
    with open(f"{katalog}/klucz-api") as plik:
        klucz = plik.read().strip()
    porty = dict(w.split("=") for w in open(f"{katalog}/porty").read().split())
    for port in (porty["GUI_A"], porty["GUI_B"]):
        try:
            api(klucz, port, "POST", "/rest/system/shutdown")
        except (urllib.error.URLError, ConnectionError) as blad:
            print(f"port {port}: {blad}", file=sys.stderr)
    time.sleep(3)
    print("zatrzymane")


def main():
    argumenty = argparse.ArgumentParser()
    argumenty.add_argument("katalog")
    argumenty.add_argument("akcja", choices=["start", "stop"])
    argumenty.add_argument("--porty", default="28384,28385,28101,28102")
    a = argumenty.parse_args()
    katalog = os.path.abspath(a.katalog)
    os.makedirs(katalog, exist_ok=True)
    if a.akcja == "start":
        start(katalog, [int(x) for x in a.porty.split(",")])
    else:
        stop(katalog)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `syncthing` · danaco-id-0345 · plik `scripts/para-lokalna.py`
