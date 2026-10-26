#!/usr/bin/env bash
# skill: listmonk
# danaco-id: danaco-id-0294
# program: listmonk
# plik: scripts/ustaw-smtp.sh
# Ustawia pierwszy serwer SMTP instancji listmonk (bez uwierzytelniania i TLS — do Mailpit albo przekaźnika
# lokalnego) i adres nadawcy, a potem czeka, aż listmonk przeładuje się z nową konfiguracją.
# Użycie: ustaw-smtp.sh URL PLIK_API HOST PORT [NADAWCA]
set -euo pipefail
url="${1:?podaj adres instancji}"
cred="${2:?podaj plik LOGIN:TOKEN}"
host="${3:?podaj host SMTP}"
port="${4:?podaj port SMTP}"
nadawca="${5:-Newsletter <newsletter@przyklad.test>}"
H="Authorization: token $(cat "$cred")"
curl -fs -H "$H" "$url/api/settings" \
  | jq --arg h "$host" --argjson p "$port" --arg n "$nadawca" '.data
      | .smtp[0].host = $h | .smtp[0].port = $p | .smtp[0].auth_protocol = "none"
      | .smtp[0].tls_type = "none" | .smtp[0].enabled = true | .["app.from_email"] = $n' \
  | curl -fs -X PUT -H "$H" -H 'Content-Type: application/json' --data @- "$url/api/settings" > /dev/null
# Przeładowanie trwa około sekundy; żądania wysłane w tym czasie zwracają sukces, ale wiadomość ginie.
sleep 3
for _ in $(seq 1 50); do
    curl -fs -o /dev/null --max-time 2 "$url/health" && { echo "SMTP ustawione: $host:$port"; exit 0; }
    sleep 0.2
done
echo "listmonk nie wrócił po zmianie ustawień" >&2
exit 1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `listmonk` · danaco-id-0294 · plik `scripts/ustaw-smtp.sh`
