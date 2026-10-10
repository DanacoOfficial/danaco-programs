#!/usr/bin/env python3
# skill: penpot-mcp
# danaco-id: danaco-id-0589
# program: penpot-mcp
# plik: scripts/penpot-pomocnik.py
"""Konto, plik i eksport w jednorazowym Penpocie (API RPC, bez przeglądarki).
Użycie: penpot-pomocnik.py zaloz ADRES NAZWA_PLIKU   -> JSON z team, file, page (konto proba@example.com)
        penpot-pomocnik.py eksport ADRES FILE_ID PLIK.penpot"""
import http.cookiejar, json, re, sys, urllib.request

EMAIL, HASLO = "proba@example.com", "Proba12345!"
adres = sys.argv[2].rstrip("/")
sloik = http.cookiejar.CookieJar()
otwieracz = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(sloik))


def rpc(polecenie, dane):
    zad = urllib.request.Request(f"{adres}/api/rpc/command/{polecenie}", json.dumps(dane).encode(),
                                 {"Content-Type": "application/json", "Accept": "application/json"})
    with otwieracz.open(zad, timeout=120) as o:
        return o.read().decode()


def zaloguj():
    try:
        token = json.loads(rpc("prepare-register-profile", {"email": EMAIL, "password": HASLO, "fullname": "Proba"}))["token"]
        rpc("register-profile", {"token": token})
    except urllib.error.HTTPError:
        pass  # konto już istnieje
    return json.loads(rpc("login-with-password", {"email": EMAIL, "password": HASLO}))


if sys.argv[1] == "zaloz":
    profil = zaloguj()
    plik = json.loads(rpc("create-file", {"projectId": profil["defaultProjectId"], "name": sys.argv[3]}))
    print(json.dumps({"team": profil["defaultTeamId"], "file": plik["id"], "page": plik["data"]["pages"][0]}))
elif sys.argv[1] == "eksport":
    zaloguj()
    strumien = rpc("export-binfile", {"fileId": sys.argv[3], "version": 3, "includeLibraries": False, "embedAssets": False})
    uri = re.search(r'event: end\ndata: \{"~#uri":"([^"]+)"', strumien).group(1)
    with otwieracz.open(uri, timeout=120) as o, open(sys.argv[4], "wb") as w:
        w.write(o.read())
    print(sys.argv[4])
else:
    sys.exit("polecenie: zaloz | eksport")

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `penpot-mcp` · danaco-id-0589 · plik `scripts/penpot-pomocnik.py`
