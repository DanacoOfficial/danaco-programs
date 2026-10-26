#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/proba-proxy.sh
#
# Stawia trzy zaplecza i proxy z kontrolą zdrowia, psuje jedno zaplecze i sprawdza rozkład, limit treści i WebSocket.
# Użycie: proba-proxy.sh (w pustym katalogu roboczym; stan, strona próbna i dziennik powstają w bieżącym katalogu)
set -eu
SKILL_DIR=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p b1 b2 b3 xdg
touch b1/zdrowy b2/zdrowy b3/zdrowy
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
caddy run --config "$SKILL_DIR/assets/zaplecze-zdrowie.Caddyfile" --adapter caddyfile > zaplecza.log 2>&1 &
Z=$!
caddy run --config "$SKILL_DIR/assets/proxy-zdrowie.Caddyfile" --adapter caddyfile > proxy.log 2>&1 &
P=$!
socat TCP-LISTEN:21397,fork,reuseaddr,bind=127.0.0.1 EXEC:cat > /dev/null 2>&1 &
S=$!
websockify 127.0.0.1:21396 127.0.0.1:21397 > ws.log 2>&1 &
W=$!
trap 'kill $Z $P $S $W 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21393 /
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21396 /
rm b2/zdrowy
sleep 3
bash "$SKILL_DIR/scripts/rozklad-zaplecza.sh" http://127.0.0.1:21393/ 20 > rozklad.txt
cat rozklad.txt
grep -q '502' rozklad.txt && echo "uwaga-502" || echo "bez-502"
head -c 4000 /dev/zero | curl -s -o /dev/null -w 'duze %{http_code}\n' -X POST --data-binary @- http://127.0.0.1:21393/wysylka
head -c 500 /dev/zero | curl -s -o /dev/null -w 'male %{http_code}\n' -X POST --data-binary @- http://127.0.0.1:21393/wysylka
node "$SKILL_DIR/assets/klient-ws.mjs" ws://127.0.0.1:21393/ws

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/proba-proxy.sh`
