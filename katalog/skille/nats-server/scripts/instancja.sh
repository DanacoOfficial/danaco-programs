#!/usr/bin/env bash
# skill: nats-server
# danaco-id: danaco-id-0311
# program: nats-server
# plik: scripts/instancja.sh
# Instancja nats-server w bieżącym katalogu: klienci tylko na 127.0.0.1:PORT, monitoring HTTP na PORT+1,
# JetStream z danymi w ./js (albo według pliku konfiguracji). Użycie: instancja.sh start PORT [plik.conf] | stop
set -euo pipefail
akcja="${1:?podaj start albo stop}"
case "$akcja" in
  start)
    port="${2:?podaj port klientów}"
    # Z plikiem konfiguracji JetStream i katalog danych ustawia plik, a polecenie tylko adresy i porty.
    if [ -n "${3:-}" ]; then
      opcje=(-c "$3")
    else
      opcje=(-js -sd "$PWD/js")
    fi
    nats-server "${opcje[@]}" -a 127.0.0.1 -p "$port" -m "$((port + 1))" -P "$PWD/nats.pid" -l "$PWD/nats.log" &
    for _ in $(seq 1 50); do
      curl -sf "http://127.0.0.1:$((port + 1))/healthz" > /dev/null && break
      sleep 0.2
    done
    curl -sf "http://127.0.0.1:$((port + 1))/healthz" > /dev/null || { tail -5 nats.log >&2; exit 1; }
    printf 'NATS_URL=nats://127.0.0.1:%s\nNATS_MONITOR=http://127.0.0.1:%s\n' "$port" "$((port + 1))" > nats.env
    echo "nats gotowy na 127.0.0.1:$port"
    ;;
  stop)
    [ -f nats.pid ] && nats-server --signal quit="$PWD/nats.pid" 2>/dev/null || true
    for _ in $(seq 1 25); do [ -f nats.pid ] || break; sleep 0.2; done
    echo "nats zatrzymany"
    ;;
  *) echo "nieznana akcja: $akcja" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nats-server` · danaco-id-0311 · plik `scripts/instancja.sh`
