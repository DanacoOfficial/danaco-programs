#!/bin/bash
# skill: glitchtip-manage
# danaco-id: danaco-id-0271
# program: glitchtip-manage
# plik: scripts/instancja-proba.sh
# Instancja GlitchTip do prób: kopia backendu, klaster PostgreSQL bez gniazda uniksowego,
# migracje, serwer WWW granian i pracownik. Zmienne instancji zapisuje w KATALOG/glitchtip.env.
# Użycie: instancja-proba.sh start KATALOG PORT_BAZY PORT_WWW
#         instancja-proba.sh stop KATALOG
set -euo pipefail
WZOR=/danaco-nexus/danaco-programs/applications/glitchtip
akcja="${1:?start albo stop}"
K="$(realpath -m "${2:?katalog instancji}")"

zatrzymaj() {
  for p in "$K/web.pid" "$K/worker.pid"; do
    [ -s "$p" ] && kill "$(cat "$p")" 2>/dev/null || true
  done
  sleep 1
  [ -f "$K/pg/postmaster.pid" ] && pg_ctl -D "$K/pg" -m fast -w stop > /dev/null || true
}

case "$akcja" in
  start)
    PB="${3:?port bazy}"; PW="${4:?port WWW}"
    mkdir -p "$K"
    cp -a "$WZOR/program/backend" "$K/backend"
    initdb -D "$K/pg" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 > /dev/null
    pg_ctl -D "$K/pg" -l "$K/pg.log" -o "-p $PB -h 127.0.0.1 -c unix_socket_directories=''" -w start > /dev/null
    createdb -h 127.0.0.1 -p "$PB" -U postgres glitchtip
    umask 077
    cat > "$K/glitchtip.env" <<KONF
export GLITCHTIP_DIR="$K/backend"
export DATABASE_URL="postgres://postgres@127.0.0.1:$PB/glitchtip"
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
export GLITCHTIP_DOMAIN="http://127.0.0.1:$PW"
export ALLOWED_HOSTS="127.0.0.1,localhost"
export VALKEY_URL=""
KONF
    umask 022
    # shellcheck disable=SC1091
    . "$K/glitchtip.env"
    glitchtip-manage migrate > "$K/migrate.log" 2>&1
    glitchtip-manage createcachetable
    (cd "$K/backend" && "$WZOR/srodowisko/bin/granian" --interface asginl glitchtip.asgi:application \
      --host 127.0.0.1 --port "$PW" --workers 1 --pid-file "$K/web.pid" > "$K/web.log" 2>&1 &)
    glitchtip-manage runworker --scheduler > "$K/worker.log" 2>&1 &
    echo $! > "$K/worker.pid"
    for _ in $(seq 120); do
      curl -s --noproxy '*' -o /dev/null "http://127.0.0.1:$PW/api/0/" && break
      sleep 0.5
    done
    echo "glitchtip: http://127.0.0.1:$PW, zmienne w $K/glitchtip.env"
    ;;
  stop)
    zatrzymaj
    echo "glitchtip: zatrzymany"
    ;;
  *)
    echo "użycie: $0 start KATALOG PORT_BAZY PORT_WWW | stop KATALOG" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `glitchtip-manage` · danaco-id-0271 · plik `scripts/instancja-proba.sh`
