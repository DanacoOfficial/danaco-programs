#!/usr/bin/env bash
# skill: typesense-server · danaco-id: danaco-id-0228 · program: typesense-server · plik: scripts/typesense.sh
# Tymczasowa instancja Typesense w bieżącym katalogu, tylko na 127.0.0.1, z losowym kluczem w pliku 0600.
#   typesense.sh start   tworzy ts-dane/, ts.klucz, ts.env (TS_URL, TS_KLUCZ_PLIK), ts.pid; czeka na /health
#   typesense.sh stop    zatrzymuje serwer po PID i usuwa ts-dane/, ts.klucz, ts.env, ts.pid
# Porty API i peeringu przydziela jądro, więc instancje różnych agentów się nie zderzają.
set -euo pipefail
wolny_port() { python3 -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'; }
case "${1:?podaj start albo stop}" in
  start)
    mkdir -p ts-dane
    (umask 077; python3 -c 'import secrets; print(secrets.token_hex(24))' > ts.klucz)
    api=$(wolny_port); peer=$(wolny_port)
    nice -n 10 typesense-server --data-dir "$PWD/ts-dane" --api-key "$(cat ts.klucz)" \
      --api-address 127.0.0.1 --api-port "$api" --peering-address 127.0.0.1 --peering-port "$peer" \
      --thread-pool-size 4 --enable-cors false > ts.log 2>&1 &
    echo $! > ts.pid
    printf 'TS_URL=http://127.0.0.1:%s\nTS_KLUCZ_PLIK=%s/ts.klucz\n' "$api" "$PWD" > ts.env
    for _ in $(seq 1 150); do
      curl -sf "http://127.0.0.1:$api/health" 2> /dev/null | grep -q '"ok":true' && { echo "typesense gotowy na 127.0.0.1:$api"; exit 0; }
      kill -0 "$(cat ts.pid)" 2> /dev/null || { tail -5 ts.log >&2; exit 1; }
      sleep 0.2
    done
    echo "typesense nie odpowiada po 30 s" >&2
    exit 1
    ;;
  stop)
    if [ -f ts.pid ]; then
      pid=$(cat ts.pid)
      kill -TERM "$pid" 2> /dev/null || true
      for _ in $(seq 1 50); do kill -0 "$pid" 2> /dev/null || break; sleep 0.2; done
      kill -KILL "$pid" 2> /dev/null || true
    fi
    rm -rf -- ts-dane ts.klucz ts.env ts.pid
    echo "typesense zatrzymany"
    ;;
  *)
    echo "użycie: $0 start | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typesense-server` · danaco-id-0228 · plik `scripts/typesense.sh`
