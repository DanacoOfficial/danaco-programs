#!/bin/sh
# skill: grpcurl
# danaco-id: danaco-id-0727
# program: grpcurl
# plik: scripts/serwer-grpc.sh
# Próbny serwer gRPC z refleksją: własna instancja Qdrant z danymi w ./qdrant-proba bieżącego katalogu.
# Użycie: serwer-grpc.sh start [PORT_GRPC] — wypisuje adres 127.0.0.1:PORT, gdy serwer odpowiada;
#         serwer-grpc.sh stop — zatrzymuje instancję uruchomioną w tym katalogu.
set -eu
KAT="$PWD/qdrant-proba"
case "${1:-}" in
start)
    PORT="${2:-17594}"
    mkdir -p "$KAT"
    QDRANT__STORAGE__STORAGE_PATH="$KAT/dane" QDRANT__STORAGE__SNAPSHOTS_PATH="$KAT/migawki" \
    QDRANT__SERVICE__HTTP_PORT=$((PORT - 1)) QDRANT__SERVICE__GRPC_PORT="$PORT" \
    QDRANT__SERVICE__HOST=127.0.0.1 nice -n 10 qdrant --disable-telemetry > "$KAT/serwer.log" 2>&1 < /dev/null &
    echo $! > "$KAT/pid"
    i=0
    until grpcurl -plaintext -max-time 1 "127.0.0.1:$PORT" grpc.health.v1.Health/Check > /dev/null 2>&1; do
        i=$((i + 1))
        if [ "$i" -gt 30 ]; then
            echo "serwer nie odpowiada; dziennik: $KAT/serwer.log" >&2
            exit 1
        fi
        sleep 1
    done
    echo "127.0.0.1:$PORT"
    ;;
stop)
    if [ -f "$KAT/pid" ]; then
        kill "$(cat "$KAT/pid")" 2> /dev/null || true
        rm -f "$KAT/pid"
    fi
    ;;
*)
    echo "użycie: $0 start [PORT] | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `grpcurl` · danaco-id-0727 · plik `scripts/serwer-grpc.sh`
