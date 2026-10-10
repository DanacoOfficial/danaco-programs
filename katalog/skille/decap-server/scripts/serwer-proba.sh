#!/usr/bin/env bash
# skill: decap-server · danaco-id: danaco-id-1260 · program: decap-server · plik: scripts/serwer-proba.sh
# Repozytorium próbne z jednym wpisem i decap-server w tle na wolnym porcie 127.0.0.1.
# Użycie: source serwer-proba.sh <katalog> [fs|git]; potem: api '<json>'; serwer zatrzymuje pułapka EXIT.
KATALOG="${1:?użycie: source serwer-proba.sh <katalog> [fs|git]}"
TRYB="${2:-fs}"
mkdir -p "$KATALOG/content/aktualnosci"
printf -- '---\ntitle: Pierwszy wpis\n---\nTreść.\n' > "$KATALOG/content/aktualnosci/pierwszy.md"
git -C "$KATALOG" init -q -b main
# W trybie git decap-server robi commity tożsamością repozytorium; bez niej zapis kończy się błędem 500.
git -C "$KATALOG" config user.name "Panel treści"
git -C "$KATALOG" config user.email "panel@localhost"
git -C "$KATALOG" add -A
git -C "$KATALOG" commit -qm "Stan początkowy"
DECAP_PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')"
(cd "$KATALOG" && MODE="$TRYB" BIND_HOST=127.0.0.1 PORT="$DECAP_PORT" exec decap-server) > "$KATALOG.log" 2>&1 &
DECAP_PID=$!
trap 'kill "$DECAP_PID" 2>/dev/null' EXIT
for _ in $(seq 1 30); do
  curl -s -o /dev/null "http://127.0.0.1:$DECAP_PORT/" && break
  sleep 0.5
done
api() { curl -s -X POST -H 'Content-Type: application/json' -d "$1" "http://127.0.0.1:$DECAP_PORT/api/v1"; echo; }
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `decap-server` · danaco-id-1260 · plik `scripts/serwer-proba.sh`
