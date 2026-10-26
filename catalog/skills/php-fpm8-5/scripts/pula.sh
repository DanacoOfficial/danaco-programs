#!/usr/bin/env bash
# skill: php-fpm8-5
# danaco-id: danaco-id-0317
# program: php-fpm8.5
# plik: scripts/pula.sh
# Pula PHP-FPM 8.5 w bieżącym katalogu z assets/pula.conf (gniazdo ./fpm.sock, PID i dzienniki w katalogu).
# Użycie: pula.sh start | stop | test
set -euo pipefail
akcja="${1:?podaj start, stop albo test}"
ASSETS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../assets" && pwd)"
przygotuj() {
  [ -f fpm.conf ] || sed "s#KATALOG#$PWD#g" "$ASSETS/pula.conf" > fpm.conf
}
case "$akcja" in
  test)
    przygotuj
    php-fpm8.5 -t -y "$PWD/fpm.conf" 2>&1 | grep -o 'test is successful'
    ;;
  start)
    przygotuj
    php-fpm8.5 -y "$PWD/fpm.conf"
    for _ in $(seq 1 50); do [ -S fpm.sock ] && break; sleep 0.1; done
    [ -S fpm.sock ] || { tail -5 fpm-error.log >&2; exit 1; }
    echo "pula gotowa: $PWD/fpm.sock"
    ;;
  stop)
    [ -f fpm.pid ] && kill -QUIT "$(cat fpm.pid)"
    for _ in $(seq 1 50); do [ -f fpm.pid ] || break; sleep 0.1; done
    echo "pula zatrzymana"
    ;;
  *) echo "nieznana akcja: $akcja" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `php-fpm8-5` · danaco-id-0317 · plik `scripts/pula.sh`
