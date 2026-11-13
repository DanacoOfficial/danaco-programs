#!/usr/bin/env bash
# skill: openproject-run
# danaco-id: danaco-id-1095
# program: openproject-run
# plik: scripts/token-api.sh
# Tworzy token API konta `danaco-official` w instancji OpenProject i zapisuje go w KATALOG/op.token (prawa 600, wartość nie trafia na ekran).
# Użycie: token-api.sh KATALOG   (wymaga KATALOG/srodowisko.env z postaw-instancje.sh albo własnych zmiennych OPENPROJECT_DIR i DATABASE_URL)
# Plik tokenu trzeba podać ścieżką bezwzględną: rails runner pracuje w katalogu aplikacji i względną ścieżkę zapisałby tam.
set -euo pipefail

kat=$(realpath -m "${1:?podaj katalog instancji}")
# shellcheck disable=SC1091
[ -f "$kat/srodowisko.env" ] && . "$kat/srodowisko.env"
umask 077
TOKEN_PLIK="$kat/op.token" nice -n 10 timeout 300 openproject-run rails runner \
  'u = User.find_by!(login: "admin"); File.write(ENV.fetch("TOKEN_PLIK"), Token::API.create!(user: u).plain_value)' > /dev/null 2>&1
[ -s "$kat/op.token" ] || { echo "token nie powstał" >&2; exit 1; }
echo "token zapisany w $kat/op.token"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `openproject-run` · danaco-id-1095 · plik `scripts/token-api.sh`
