#!/bin/bash
# skill: krita-mcp-krita · danaco-id: danaco-id-0577 · program: krita-mcp-krita · plik: scripts/most-krita.sh
# Uruchamia i zatrzymuje Kritę z wtyczką-mostem HTTP (127.0.0.1:5678) dla krita-mcp: most-krita.sh start [KATALOG_WYNIKÓW] | stop | stan.
# Start odmawia, gdy port 5678 jest zajęty (wtyczka ma port na stałe), czeka na odpowiedź mostu zamiast stałego sleep i zapisuje grupę procesów; stop kończy całą grupę razem z Xvfb.
set -uo pipefail
stan_dir=${TMPDIR:-/tmp}/krita-most
mkdir -p "$stan_dir"
port=5678
odpowiedz() {
  python3 - <<'PY'
import urllib.request
try:
    r = urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:5678", data=b'{"action":"list_brushes","params":{"limit":1}}'), timeout=3)
    print(r.status)
except Exception:
    print(0)
PY
}
port_zajety() {
  python3 -c "import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1', $port)) == 0 else 1)"
}
case ${1:-stan} in
  start)
    if port_zajety; then echo "BŁĄD: port $port jest zajęty (inny most Krity albo cudzy proces); sprawdź stan" >&2; exit 2; fi
    wyniki=$(readlink -f "${2:-$PWD/krita-wyniki}")
    mkdir -p "$wyniki"
    export KRITA_MCP_OUTPUT=$wyniki
    setsid krita-mcp-krita > "$stan_dir/krita.log" 2>&1 &
    echo $! > "$stan_dir/grupa.pid"
    for i in $(seq 1 45); do
      [ "$(odpowiedz)" = "200" ] && { echo "OK most na 127.0.0.1:$port po $((i * 2)) s (wyniki: $wyniki)"; exit 0; }
      sleep 2
    done
    echo "BŁĄD: most nie odpowiada po 90 s; log: $stan_dir/krita.log" >&2
    kill -- "-$(cat "$stan_dir/grupa.pid")" 2> /dev/null
    exit 1
    ;;
  stop)
    [ -f "$stan_dir/grupa.pid" ] || { echo "BŁĄD: brak zapisanej grupy procesów" >&2; exit 2; }
    kill -- "-$(cat "$stan_dir/grupa.pid")" 2> /dev/null
    rm -f "$stan_dir/grupa.pid"
    for _ in 1 2 3 4 5; do port_zajety || { echo "zatrzymano, port $port wolny"; exit 0; }; sleep 1; done
    echo "BŁĄD: port $port nadal zajęty po zatrzymaniu" >&2
    exit 1
    ;;
  stan)
    if port_zajety; then echo "port $port zajęty, odpowiedź mostu: $(odpowiedz)"; else echo "port $port wolny"; fi
    ;;
  *) echo "użycie: most-krita.sh start [KATALOG_WYNIKÓW] | stop | stan" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
