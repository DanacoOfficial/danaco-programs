#!/usr/bin/env bash
# skill: penpot-mcp
# danaco-id: danaco-id-0589
# program: penpot-mcp
# plik: scripts/penpot-jednorazowy.sh
# Jednorazowy Penpot 2.17.0 w podman-compose + serwer MCP + wtyczka w bezokienkowej przeglądarce.
# Użycie: penpot-jednorazowy.sh start NAZWA_PLIKU | status | eksport PLIK.penpot | stop
# Po "start" na stdout: adres MCP i identyfikatory pliku; narzędzia wołasz skryptem mcp-klient.py.
set -euo pipefail
ORYG="$PWD"
KAT="$(cd "$(dirname "$0")/.." && pwd)"
ROB="${PENPOT_ROBOCZY:-${TMPDIR:?}/penpot-sesja}"
ADRES=http://localhost:19001
MCP=http://127.0.0.1:12130/mcp
WTYCZKA=/danaco-nexus/danaco-programs/web/penpot-mcp/program/packages/plugin/dist
export PENPOT_VERSION=2.17.0 NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules
compose() { podman-compose -p penpotproba -f "$KAT/assets/penpot-compose.yaml" "$@"; }

czekaj() { # czekaj OPIS POLECENIE... : do 180 s
  local opis=$1; shift
  for _ in $(seq 90); do "$@" >/dev/null 2>&1 && return 0; sleep 2; done
  echo "przekroczono czas: $opis" >&2; return 1
}

zatrzymaj_procesy() {
  for n in przegladarka wtyczka mcp; do
    [ -f "$ROB/$n.pid" ] && kill "$(cat "$ROB/$n.pid")" 2>/dev/null || true
    rm -f "$ROB/$n.pid"
  done
}

case "${1:-}" in
start)
  mkdir -p "$ROB"; cd "$ROB"; rm -f gotowe blad krok.wynik przegladarka.log
  compose up -d >compose.log 2>&1 || true   # błąd o zależności admin-console w logu jest pomijalny; liczy się odpowiedź HTTP
  czekaj "frontend Penpot" curl -sf -o /dev/null "$ADRES/"
  czekaj "API Penpot" curl -sf -o /dev/null -H 'Accept: application/json' -H 'Content-Type: application/json' -d '{}' "$ADRES/api/rpc/command/get-profile"
  ids=$(python3 -I "$KAT/scripts/penpot-pomocnik.py" zaloz "$ADRES" "${2:-Projekt}")
  team=$(python3 -I -c 'import json,sys;print(json.loads(sys.argv[1])["team"])' "$ids")
  plik=$(python3 -I -c 'import json,sys;print(json.loads(sys.argv[1])["file"])' "$ids")
  strona=$(python3 -I -c 'import json,sys;print(json.loads(sys.argv[1])["page"])' "$ids")
  echo "$plik" >plik.id
  (nohup python3 -I "$KAT/scripts/serwer-wtyczki.py" "$WTYCZKA" >wtyczka.log 2>&1 & echo $! >wtyczka.pid)
  (PENPOT_MCP_SERVER_HOST=127.0.0.1 PENPOT_MCP_SERVER_PORT=12130 PENPOT_MCP_WEBSOCKET_PORT=4402 \
    nohup penpot-mcp >mcp.log 2>&1 & echo $! >mcp.pid)
  czekaj "serwer MCP" grep -q 'Streamable HTTP endpoint' mcp.log
  (nohup node "$KAT/scripts/przegladarka-penpot.js" "$ADRES" "$team" "$plik" "$strona" proba@example.com 'Proba12345!' >przegladarka.out 2>&1 & echo $! >przegladarka.pid)
  czekaj "połączenie wtyczki" test -f gotowe || { cat blad 2>/dev/null; exit 1; }
  grep -q Connected gotowe || { echo "wtyczka niepołączona: $(cat gotowe)" >&2; exit 1; }
  echo "MCP: $MCP"; echo "plik: $plik"; echo "adres Penpota: $ADRES (konto proba@example.com)" ;;
status)
  cd "$ROB"; podman ps --format '{{.Names}} {{.Status}}' | grep penpotproba || echo "kontenery: brak"
  for n in przegladarka wtyczka mcp; do [ -f $n.pid ] && kill -0 "$(cat $n.pid)" 2>/dev/null && echo "$n działa" || echo "$n stoi"; done ;;
eksport)
  cd "$ROB"; python3 -I "$KAT/scripts/penpot-pomocnik.py" eksport "$ADRES" "$(cat plik.id)" "$(cd "$ORYG" && realpath -m "${2:?podaj plik .penpot}")" ;;
stop)
  cd "$ROB" 2>/dev/null || exit 0
  zatrzymaj_procesy
  compose down -v >/dev/null 2>&1 || true
  podman volume prune -f >/dev/null 2>&1 || true
  echo "zatrzymano; obrazy zostają w pamięci konta (podman image rm usuwa je)" ;;
*) echo "polecenie: start NAZWA | status | eksport PLIK | stop" >&2; exit 2 ;;
esac

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `penpot-mcp` · danaco-id-0589 · plik `scripts/penpot-jednorazowy.sh`
