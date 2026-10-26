#!/usr/bin/env bash
# skill: msmtp
# danaco-id: danaco-id-0308
# program: msmtp
# plik: scripts/mailpit-proba.sh
# Odbiorca próbny dla msmtp: Mailpit na 127.0.0.1 (SMTP na PORT, panel i API na PORT+1), baza w ./mailpit.db.
# Nic nie wychodzi na zewnątrz. Użycie: mailpit-proba.sh start PORT | stop
set -euo pipefail
case "${1:?podaj start albo stop}" in
  start)
    port="${2:?podaj port SMTP}"
    mailpit --smtp "127.0.0.1:$port" --listen "127.0.0.1:$((port + 1))" --database "$PWD/mailpit.db" \
      --disable-version-check > mailpit.log 2>&1 &
    echo $! > mailpit.pid
    for _ in $(seq 1 50); do
      curl -sf "http://127.0.0.1:$((port + 1))/readyz" > /dev/null && break
      sleep 0.2
    done
    echo "MAILPIT_API=http://127.0.0.1:$((port + 1))/api/v1" > mailpit.env
    echo "mailpit gotowy: SMTP 127.0.0.1:$port"
    ;;
  stop)
    [ -f mailpit.pid ] && kill "$(cat mailpit.pid)" 2>/dev/null || true
    echo "mailpit zatrzymany"
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `msmtp` · danaco-id-0308 · plik `scripts/mailpit-proba.sh`
