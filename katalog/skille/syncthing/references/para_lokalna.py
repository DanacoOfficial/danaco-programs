#!/usr/bin/env python3
"""Dwie instancje Syncthing na jednej maszynie (petla 127.0.0.1), sparowane, z jednym wspolnym
folderem - test konfiguracji i transferu bez sieci zewnetrznej, bez discovery i bez przekaznikow.

Uzycie: python3 para_lokalna.py KATALOG_ROBOCZY [--porty 8384,8385,22101,22102] [--zostaw]
Klucz API generowany losowo i przekazywany przez --gui-apikey (nie trafia na ekran).
Bez --zostaw obie instancje sa zatrzymywane na koncu (POST /rest/system/shutdown).
"""
import argparse, json, os, secrets, subprocess, sys, time, urllib.request

a = argparse.ArgumentParser(); a.add_argument("katalog")
a.add_argument("--porty", default="8384,8385,22101,22102"); a.add_argument("--zostaw", action="store_true")
a = a.parse_args()
g1, g2, s1, s2 = [int(x) for x in a.porty.split(",")]
K = os.path.abspath(a.katalog); os.makedirs(K, exist_ok=True)
klucz = secrets.token_urlsafe(24)
ST = "/usr/bin/syncthing"

def api(port, metoda, sciezka, dane=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{sciezka}", method=metoda,
        data=None if dane is None else json.dumps(dane).encode(),
        headers={"X-API-Key": klucz, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=10) as o:
        t = o.read(); return json.loads(t) if t else None

procesy, ids = [], {}
for nazwa, gport in (("A", g1), ("B", g2)):
    home = f"{K}/{nazwa}/konfig"
    if not os.path.exists(f"{home}/config.xml"):
        subprocess.run([ST, "generate", f"--home={home}", "--no-default-folder"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.makedirs(f"{K}/{nazwa}/dane", exist_ok=True)
    log = open(f"{K}/{nazwa}/syncthing.log", "a")
    procesy.append(subprocess.Popen([ST, "serve", f"--home={home}", "--no-browser", "--no-upgrade",
        "--no-restart", "--no-default-folder", f"--gui-address=127.0.0.1:{gport}", f"--gui-apikey={klucz}"],
        stdout=log, stderr=log))
for gport in (g1, g2):
    for _ in range(60):
        try:
            if api(gport, "GET", "/rest/noauth/health")["status"] == "OK": break
        except Exception: time.sleep(0.5)
    ids[gport] = api(gport, "GET", "/rest/system/status")["myID"]
print("A:", ids[g1][:7], " B:", ids[g2][:7])

for gport, sport, inny, isport in ((g1, s1, g2, s2), (g2, s2, g1, s1)):
    api(gport, "PATCH", "/rest/config/options", {"listenAddresses": [f"tcp://127.0.0.1:{sport}"],
        "globalAnnounceEnabled": False, "localAnnounceEnabled": False, "relaysEnabled": False,
        "natEnabled": False, "urAccepted": -1, "crashReportingEnabled": False})
    api(gport, "PUT", f"/rest/config/devices/{ids[inny]}", {"deviceID": ids[inny], "name": "para",
        "addresses": [f"tcp://127.0.0.1:{isport}"], "autoAcceptFolders": False})
    nazwa = "A" if gport == g1 else "B"
    api(gport, "PUT", "/rest/config/folders/wspolny", {"id": "wspolny", "label": "wspolny",
        "path": f"{K}/{nazwa}/dane", "type": "sendreceive", "rescanIntervalS": 60, "fsWatcherEnabled": True,
        "devices": [{"deviceID": ids[g1]}, {"deviceID": ids[g2]}]})

for _ in range(60):
    c = api(g1, "GET", "/rest/system/connections")["connections"].get(ids[g2], {})
    if c.get("connected"): print("polaczone:", c.get("address"), c.get("type")); break
    time.sleep(1)
else:
    print("BRAK POLACZENIA - zobacz", f"{K}/A/syncthing.log"); sys.exit(1)
if not a.zostaw:
    print("instancje dzialaja; zatrzymanie: --zostaw pomija, inaczej Ctrl+C lub koniec skryptu")
    try:
        input("Enter = zatrzymaj obie instancje ") if sys.stdin.isatty() else None
    finally:
        for gport in (g1, g2):
            try: api(gport, "POST", "/rest/system/shutdown")
            except Exception: pass
        for p in procesy: p.wait(timeout=30)
        print("zatrzymane")
else:
    open(f"{K}/klucz-api", "w").write(klucz); os.chmod(f"{K}/klucz-api", 0o600)
    print("pozostawione; klucz API w", f"{K}/klucz-api", "PID:", [p.pid for p in procesy])
