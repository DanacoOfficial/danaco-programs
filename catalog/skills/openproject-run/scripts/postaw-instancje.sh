#!/usr/bin/env bash
# skill: openproject-run
# danaco-id: danaco-id-1095
# program: openproject-run
# plik: scripts/postaw-instancje.sh
# Stawia próbną instancję OpenProject 17.8: kopia aplikacji, klaster PostgreSQL, migracje, dane startowe, serwer Puma i token API.
# Użycie: postaw-instancje.sh KATALOG [PORT_PG=20901] [PORT_WWW=20902] [CZAS_ZYCIA_S=1800]
# Klaster nasłuchuje tylko na 127.0.0.1 (bez gniazda Unix: ścieżka gniazda w głębokim katalogu przekracza 107 bajtów).
# Efekt w KATALOG: op/ (kopia), pg/ (klaster), srodowisko.env (zmienne, prawa 600), op.token (token API, prawa 600), puma.log.
# Serwer sam kończy się po CZAS_ZYCIA_S; zatrzymanie wcześniej: zatrzymaj-instancje.sh KATALOG. Czas pracy ok. 70 s.
set -euo pipefail

kat=$(realpath -m "${1:?podaj katalog instancji}")
pg_port=${2:-20901}
www_port=${3:-20902}
zycie=${4:-1800}
zrodlo=/danaco-nexus/danaco-programs/applications/openproject/program/openproject

[ -d "$zrodlo" ] || { echo "brak wydania wzorcowego $zrodlo" >&2; exit 1; }
[ ! -e "$kat/op" ] || { echo "katalog $kat/op już istnieje" >&2; exit 64; }
mkdir -p "$kat"

nice -n 19 ionice -c3 cp -a "$zrodlo" "$kat/op"
initdb -D "$kat/pg" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 > "$kat/initdb.log" 2>&1
pg_ctl -D "$kat/pg" -l "$kat/pg.log" -o "-p $pg_port -c listen_addresses=127.0.0.1 -c unix_socket_directories=''" -w start > /dev/null
createdb -h 127.0.0.1 -p "$pg_port" -U postgres openproject

umask 077
cat > "$kat/srodowisko.env" <<EOF
export OPENPROJECT_DIR=$kat/op
export DATABASE_URL=postgres://postgres@127.0.0.1:$pg_port/openproject
export SECRET_KEY_BASE=$(python3 -c "import secrets; print(secrets.token_hex(64))")
export OPENPROJECT_DEFAULT__LANGUAGE=pl
export OPENPROJECT_HOST__NAME=127.0.0.1:$www_port
export OPENPROJECT_HTTPS=false
EOF
umask 022
# shellcheck disable=SC1091
. "$kat/srodowisko.env"

nice -n 19 timeout 600 openproject-run rake db:migrate > "$kat/migracje.log" 2>&1
nice -n 19 timeout 600 openproject-run rake db:seed > "$kat/seed.log" 2>&1

timeout "$zycie" nice -n 10 openproject-run rails server -u puma -b 127.0.0.1 -p "$www_port" -P "$kat/puma.pid" > "$kat/puma.log" 2>&1 < /dev/null &
kod=000
for _ in $(seq 1 60); do
  kod=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$www_port/login" || true)
  [ "$kod" = 200 ] && break
  sleep 2
done
[ "$kod" = 200 ] || { echo "serwer nie odpowiada (ostatni kod $kod), dziennik: $kat/puma.log" >&2; exit 1; }

bash "$(dirname "$0")/token-api.sh" "$kat" > /dev/null
echo "instancja gotowa: http://127.0.0.1:$www_port, token w $kat/op.token, zmienne w $kat/srodowisko.env"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `openproject-run` · danaco-id-1095 · plik `scripts/postaw-instancje.sh`
