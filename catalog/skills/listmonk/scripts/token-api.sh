#!/usr/bin/env bash
# skill: listmonk
# danaco-id: danaco-id-0294
# program: listmonk
# plik: scripts/token-api.sh
# Loguje się do panelu listmonk jako administrator (formularz z polem nonce), zakłada użytkownika typu api
# i zapisuje "LOGIN:TOKEN" w pliku z prawami 600. Token widać tylko raz, w odpowiedzi na utworzenie użytkownika.
# Użycie: token-api.sh URL PLIK_HASLA_ADMINA PLIK_WYNIKOWY [LOGIN_API]
set -euo pipefail
url="${1:?podaj adres instancji, np. http://127.0.0.1:28540}"
haslo_plik="${2:?podaj plik z hasłem administratora}"
wynik="${3:?podaj plik na dane API}"
login="${4:-agent-api}"
sloik="$(mktemp)"
strona="$(mktemp)"
trap 'rm -f "$sloik" "$strona"' EXIT

curl -s -c "$sloik" -b "$sloik" -o "$strona" "$url/admin/login"
nonce="$(grep -o 'name="nonce" value="[^"]*"' "$strona" | sed 's/.*value="//;s/"$//')"
[ -n "$nonce" ] || { echo "brak pola nonce na stronie logowania" >&2; exit 1; }
kod="$(curl -s -c "$sloik" -b "$sloik" -o /dev/null -w '%{http_code}' --data-urlencode username=admin \
    --data-urlencode "password=$(cat "$haslo_plik")" --data-urlencode "nonce=$nonce" --data-urlencode next=/admin \
    "$url/admin/login")"
[ "$kod" = "302" ] || { echo "logowanie nieudane (HTTP $kod)" >&2; exit 1; }
odp="$(curl -s -b "$sloik" -H 'Content-Type: application/json' \
    -d "{\"username\":\"$login\",\"type\":\"api\",\"status\":\"enabled\",\"user_role_id\":1,\"name\":\"$login\"}" \
    "$url/api/users")"
token="$(printf '%s' "$odp" | jq -r '.data.password // empty')"
[ -n "$token" ] || { echo "nie utworzono użytkownika API: $odp" >&2; exit 1; }
(umask 077; printf '%s:%s\n' "$login" "$token" > "$wynik")
echo "użytkownik API $login zapisany w $wynik"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `listmonk` · danaco-id-0294 · plik `scripts/token-api.sh`
