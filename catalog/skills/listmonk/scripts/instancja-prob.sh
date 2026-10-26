#!/usr/bin/env bash
# skill: listmonk
# danaco-id: danaco-id-0294
# program: listmonk
# plik: scripts/instancja-prob.sh
# Instancja próbna listmonk w bieżącym katalogu: prywatny PostgreSQL, config.toml, --install --idempotent, serwer,
# opcjonalnie Mailpit jako SMTP. Wszystko na 127.0.0.1; porty: listmonk PORT, PostgreSQL PORT+1, Mailpit SMTP PORT+2
# i HTTP PORT+3.
# Użycie: instancja-prob.sh start PORT [z-mailpit] | stop
# Po starcie: plik lm/instancja.env (URL, PORT_PG, MAILPIT_URL), hasło administratora w lm/admin.haslo (600).
set -euo pipefail
akcja="${1:?podaj start albo stop}"
W="$PWD"

zatrzymaj() {
    for plik in lm/listmonk.pid lm/mailpit.pid; do
        [ -f "$plik" ] && kill "$(cat "$plik")" 2>/dev/null || true
    done
    [ -d pg/dane ] && pg_ctl -D pg/dane -m fast -w stop > /dev/null 2>&1 || true
    echo "instancja zatrzymana"
}

czekaj_na() {
    local adres="$1"
    for _ in $(seq 1 100); do
        curl -fs -o /dev/null --max-time 2 "$adres" && return 0
        sleep 0.2
    done
    echo "brak odpowiedzi: $adres" >&2
    return 1
}

case "$akcja" in
  start)
    port="${2:?podaj port listmonk (powyżej 20000)}"
    pg_port=$((port + 1))
    mkdir -p pg lm
    initdb -D pg/dane -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 > pg/initdb.log
    pg_ctl -D pg/dane -l pg/log.txt -o "-p $pg_port -k $W/pg -c listen_addresses=127.0.0.1" -w start > /dev/null
    psql -h 127.0.0.1 -p "$pg_port" -U postgres -qc "CREATE ROLE listmonk_rola LOGIN PASSWORD 'haslo-bazy'" \
        -c "CREATE DATABASE listmonk_baza OWNER listmonk_rola"
    cat > lm/config.toml <<KONF
[app]
address = "127.0.0.1:$port"

[db]
host = "127.0.0.1"
port = $pg_port
user = "listmonk_rola"
password = "haslo-bazy"
database = "listmonk_baza"
ssl_mode = "disable"
max_open = 25
max_idle = 25
max_lifetime = "300s"
params = ""
KONF
    chmod 600 lm/config.toml
    (umask 077; head -c 18 /dev/urandom | base64 | tr -d '/+=' > lm/admin.haslo)
    LISTMONK_ADMIN_USER=admin LISTMONK_ADMIN_PASSWORD="$(cat lm/admin.haslo)" \
        listmonk --install --idempotent --yes --config lm/config.toml > lm/install.log 2>&1
    nohup listmonk --config lm/config.toml > lm/listmonk.log 2>&1 &
    echo $! > lm/listmonk.pid
    czekaj_na "http://127.0.0.1:$port/health"
    {
        echo "URL=http://127.0.0.1:$port"
        echo "PORT_PG=$pg_port"
    } > lm/instancja.env
    if [ "${3:-}" = "z-mailpit" ]; then
        nohup mailpit --smtp "127.0.0.1:$((port + 2))" --listen "127.0.0.1:$((port + 3))" \
            --database "$W/lm/mailpit.db" > lm/mailpit.log 2>&1 &
        echo $! > lm/mailpit.pid
        czekaj_na "http://127.0.0.1:$((port + 3))/api/v1/info"
        echo "MAILPIT_URL=http://127.0.0.1:$((port + 3))" >> lm/instancja.env
        echo "MAILPIT_SMTP=$((port + 2))" >> lm/instancja.env
    fi
    echo "listmonk gotowy: http://127.0.0.1:$port"
    ;;
  stop) zatrzymaj ;;
  *) echo "nieznana akcja: $akcja (start albo stop)" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `listmonk` · danaco-id-0294 · plik `scripts/instancja-prob.sh`
