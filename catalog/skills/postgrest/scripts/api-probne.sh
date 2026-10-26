#!/bin/sh
# skill: postgrest
# danaco-id: danaco-id-0192
# program: postgrest
# plik: scripts/api-probne.sh
# API próbne: klaster PostgreSQL w KATALOG (gniazdo w KATALOG, bez TCP) ze schematem assets/schemat-probny.sql,
# sekret JWT w KATALOG/jwt-sekret (0600), konfiguracja KATALOG/api.conf i PostgREST w tle na 127.0.0.1:PORT_API
# (serwer administracyjny PORT_API+1). Użycie: start KATALOG PORT_PG PORT_API | stop KATALOG
set -e
akcja="$1"
k="$2"
skrypty="$(cd "$(dirname "$0")" && pwd)"
case "$akcja" in
  start)
    ppg="$3"
    papi="$4"
    sh "$skrypty/klaster-probny.sh" start "$k" "$ppg"
    psql -X -q -v ON_ERROR_STOP=1 -h "$k" -p "$ppg" -U admin -d postgres -f "$skrypty/../assets/schemat-probny.sql"
    umask 077
    head -c 48 /dev/urandom | base64 | tr -d '/+=\n' > "$k/jwt-sekret"
    cat > "$k/api.conf" <<KONF
db-uri = "postgres://authenticator@/postgres?host=$k&port=$ppg"
db-schemas = "api"
db-anon-role = "web_anon"
jwt-secret = "@$k/jwt-sekret"
server-host = "127.0.0.1"
server-port = $papi
admin-server-port = $((papi + 1))
KONF
    postgrest "$k/api.conf" > "$k/postgrest.log" 2>&1 &
    echo $! > "$k/postgrest.pid"
    proba=0
    until curl -fs --noproxy '*' -o /dev/null "http://127.0.0.1:$((papi + 1))/ready"; do
      proba=$((proba + 1))
      if [ "$proba" -gt 50 ]; then
        echo "api-probne.sh: PostgREST nie wstał, dziennik: $k/postgrest.log" >&2
        exit 1
      fi
      sleep 0.2
    done
    ;;
  stop)
    if [ -f "$k/postgrest.pid" ]; then
      kill "$(cat "$k/postgrest.pid")" 2> /dev/null || true
    fi
    sh "$skrypty/klaster-probny.sh" stop "$k"
    ;;
  *)
    echo "użycie: api-probne.sh start KATALOG PORT_PG PORT_API | stop KATALOG" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `postgrest` · danaco-id-0192 · plik `scripts/api-probne.sh`
