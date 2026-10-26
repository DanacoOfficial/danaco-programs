#!/usr/bin/env bash
# skill: qdrant
# danaco-id: danaco-id-0202
# program: qdrant
# plik: scripts/uruchom-qdrant.sh
# Uruchamia własną, izolowaną instancję Qdrant w tle: config.yaml, przechowywanie/, qdrant.log i qdrant.pid
# w podanym katalogu. Nasłuch tylko na 127.0.0.1, telemetria wyłączona. Porty produkcyjne 6333 i 6334 są odrzucane.
# Użycie: uruchom-qdrant.sh PORT_REST PORT_GRPC KATALOG_INSTANCJI
port_http="${1:?podaj port REST}"
port_grpc="${2:?podaj port gRPC}"
katalog="${3:?podaj katalog instancji}"
if [ "$port_http" = "6333" ] || [ "$port_grpc" = "6334" ]; then
  echo "BŁĄD: porty 6333 i 6334 są domyślne i mogą być zajęte; wybierz własne porty" >&2
  exit 2
fi
if ss -ltn | grep -qE ":(${port_http}|${port_grpc}) "; then
  echo "BŁĄD: port ${port_http} albo ${port_grpc} jest zajęty" >&2
  exit 2
fi
mkdir -p "$katalog/przechowywanie"
katalog="$(cd "$katalog" && pwd)"
cat > "$katalog/config.yaml" <<YAML
storage:
  storage_path: ${katalog}/przechowywanie
service:
  http_port: ${port_http}
  grpc_port: ${port_grpc}
  host: 127.0.0.1
log_level: WARN
YAML
qdrant --config-path "$katalog/config.yaml" --disable-telemetry > "$katalog/qdrant.log" 2>&1 &
echo $! > "$katalog/qdrant.pid"
for _ in $(seq 1 150); do
  if curl -sf "http://127.0.0.1:${port_http}/" > /dev/null; then
    echo "qdrant gotowy na porcie ${port_http} (PID $(cat "$katalog/qdrant.pid"))"
    exit 0
  fi
  sleep 0.1
done
echo "BŁĄD: qdrant nie odpowiada na porcie ${port_http}; log: ${katalog}/qdrant.log" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qdrant` · danaco-id-0202 · plik `scripts/uruchom-qdrant.sh`
