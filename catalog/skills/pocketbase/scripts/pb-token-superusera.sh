#!/bin/bash
# skill: pocketbase · danaco-id: danaco-id-1097 · program: pocketbase · plik: scripts/pb-token-superusera.sh
# Loguje superusera hasłem z pliku i wypisuje token na stdout; hasło nie trafia do argumentów curl ani na ekran.
set -eu
adres="${1:?użycie: pb-token-superusera.sh <http://127.0.0.1:PORT> <email> <plik-z-haslem>}"
email="${2:?brak adresu e-mail superusera}"
plik="${3:?brak pliku z hasłem}"
python3 - "$adres" "$email" "$plik" <<'PY'
import json, sys, urllib.request
adres, email, plik = sys.argv[1:4]
haslo = open(plik, encoding="utf-8").read().strip()
zadanie = urllib.request.Request(
    adres.rstrip("/") + "/api/collections/_superusers/auth-with-password",
    data=json.dumps({"identity": email, "password": haslo}).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(zadanie, timeout=15) as odpowiedz:
    print(json.load(odpowiedz)["token"])
PY
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
