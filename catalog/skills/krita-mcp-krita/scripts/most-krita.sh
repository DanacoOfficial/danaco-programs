#!/bin/bash
# skill: krita-mcp-krita · danaco-id: danaco-id-0577 · program: krita-mcp-krita · plik: scripts/most-krita.sh
# Uruchamia i zatrzymuje Kritę z wtyczką-mostem HTTP (127.0.0.1:5678) dla krita-mcp: most-krita.sh start [KATALOG_WYNIKÓW] | stop | stan.
# Port 5678 jest wpisany na stałe we wtyczce, więc start czeka na wolny port (KRITA_MOST_CZEKAJ s, domyślnie 150; 0 = odmowa od razu),
# a wspólna blokada szereguje starty. Grupa procesów jest zapisana osobno dla katalogu roboczego: stop kończy tylko własny most z Xvfb.
set -uo pipefail
wspolny=${TMPDIR:-/tmp}/krita-most
stan_dir=$wspolny/$(printf '%s' "$PWD" | md5sum | cut -c1-12)
mkdir -p "$stan_dir"
port=5678
czekaj=${KRITA_MOST_CZEKAJ:-150}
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
    exec 9> "$wspolny/start.lock"
    flock -w "$((czekaj + 100))" 9 || { echo "BŁĄD: inny start mostu trwa zbyt długo" >&2; exit 2; }
    for _ in $(seq 1 "$((czekaj / 2))"); do port_zajety || break; sleep 2; done
    if port_zajety; then echo "BŁĄD: port $port jest zajęty (inny most Krity albo cudzy proces); sprawdź stan" >&2; exit 2; fi
    wyniki=$(readlink -f "${2:-$PWD/krita-wyniki}")
    mkdir -p "$wyniki"
    export KRITA_MCP_OUTPUT=$wyniki
    setsid krita-mcp-krita 9>&- > "$stan_dir/krita.log" 2>&1 &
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
    grupa=$(cat "$stan_dir/grupa.pid")
    kill -- "-$grupa" 2> /dev/null
    rm -f "$stan_dir/grupa.pid"
    for _ in $(seq 1 20); do kill -0 -- "-$grupa" 2> /dev/null || break; sleep 0.5; done
    if kill -0 -- "-$grupa" 2> /dev/null; then echo "BŁĄD: procesy mostu nadal działają po zatrzymaniu" >&2; exit 1; fi
    # Po zakończeniu własnej grupy port może od razu zająć most innej sesji, która czekała na start.
    for _ in 1 2 3 4 5; do port_zajety || { echo "zatrzymano, port $port wolny"; exit 0; }; sleep 1; done
    echo "zatrzymano; port $port zajął inny most albo cudzy proces"
    ;;
  stan)
    if port_zajety; then echo "port $port zajęty, odpowiedź mostu: $(odpowiedz)"; else echo "port $port wolny"; fi
    ;;
  *) echo "użycie: most-krita.sh start [KATALOG_WYNIKÓW] | stop | stan" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
