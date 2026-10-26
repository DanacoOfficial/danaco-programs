#!/usr/bin/env bash
# skill: jaeger
# danaco-id: danaco-id-0287
# program: jaeger
# plik: scripts/instancja.sh
# Instancja Jaeger w bieżącym katalogu z konfiguracji z assets/, porty tylko na 127.0.0.1.
# Użycie: instancja.sh start pamiec|badger PORT_UI | stop
# Porty: PORT_UI (WWW i API v3), PORT_UI-1 (API gRPC), PORT_UI+1 (OTLP gRPC), PORT_UI+2 (OTLP HTTP).
# Po starcie jaeger.env zawiera JAEGER_UI i OTEL_EXPORTER_OTLP_ENDPOINT dla aplikacji.
set -euo pipefail
akcja="${1:?podaj start albo stop}"
ASSETS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../assets" && pwd)"
case "$akcja" in
  start)
    rodzaj="${2:?podaj pamiec albo badger}"
    ui="${3:?podaj port interfejsu}"
    sed -e "s/127.0.0.1:28686/127.0.0.1:$ui/" -e "s/127.0.0.1:28685/127.0.0.1:$((ui - 1))/" \
        -e "s/127.0.0.1:28317/127.0.0.1:$((ui + 1))/" -e "s/127.0.0.1:28318/127.0.0.1:$((ui + 2))/" \
        "$ASSETS/config-$rodzaj.yaml" > jaeger.yaml
    nohup jaeger --config jaeger.yaml > jaeger.log 2>&1 &
    echo $! > jaeger.pid
    for _ in $(seq 1 60); do
      curl -sf "http://127.0.0.1:$ui/api/v3/services" > /dev/null && break
      sleep 0.5
    done
    curl -sf "http://127.0.0.1:$ui/api/v3/services" > /dev/null || { tail -5 jaeger.log >&2; exit 1; }
    printf 'JAEGER_UI=http://127.0.0.1:%s\nOTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:%s\n' "$ui" "$((ui + 2))" > jaeger.env
    echo "jaeger gotowy: interfejs 127.0.0.1:$ui, OTLP HTTP 127.0.0.1:$((ui + 2))"
    ;;
  stop)
    if [ -f jaeger.pid ]; then
      kill "$(cat jaeger.pid)" 2>/dev/null || true
      while kill -0 "$(cat jaeger.pid)" 2>/dev/null; do sleep 0.2; done
    fi
    echo "jaeger zatrzymany"
    ;;
  *) echo "nieznana akcja: $akcja" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jaeger` · danaco-id-0287 · plik `scripts/instancja.sh`
