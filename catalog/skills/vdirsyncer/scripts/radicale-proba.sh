#!/usr/bin/env bash
# skill: vdirsyncer
# danaco-id: danaco-id-0360
# program: vdirsyncer
# plik: scripts/radicale-proba.sh
# Serwer CalDAV/CardDAV na próbę w bieżącym katalogu: konto jan z losowym hasłem w ./haslo (0600),
# radicale na 127.0.0.1:PORT z danymi w ./radicale. Użycie: radicale-proba.sh start PORT | stop
set -euo pipefail
case "${1:?podaj start albo stop}" in
  start)
    port="${2:?podaj port powyżej 20000}"
    mkdir -p radicale
    (umask 077; head -c 18 /dev/urandom | base64 | tr -d '/+=' > haslo)
    radicale-haslo jan radicale/users < haslo > /dev/null
    radicale --server-hosts "127.0.0.1:$port" --auth-type htpasswd \
      --auth-htpasswd-filename radicale/users --auth-htpasswd-encryption bcrypt --auth-cache-logins True \
      --storage-filesystem-folder radicale/dane > radicale/radicale.log 2>&1 &
    echo $! > radicale/radicale.pid
    for _ in $(seq 1 50); do
      curl -s -o /dev/null "http://127.0.0.1:$port/.well-known/caldav" && break
      sleep 0.2
    done
    echo "radicale gotowy: http://127.0.0.1:$port/jan/"
    ;;
  stop)
    [ -f radicale/radicale.pid ] && kill "$(cat radicale/radicale.pid)" 2>/dev/null || true
    echo "radicale zatrzymany"
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `vdirsyncer` · danaco-id-0360 · plik `scripts/radicale-proba.sh`
