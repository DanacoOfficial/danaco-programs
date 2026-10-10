#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/proba-statyki.sh
#
# Stawia stronę próbną z witryna-statyczna.Caddyfile i sprawdza HTTPS, pre-kompresję, nagłówki, cache, przekierowanie i czyste adresy.
# Użycie: proba-statyki.sh (w pustym katalogu roboczym; stan, strona próbna i dziennik powstają w bieżącym katalogu)
set -eu
SKILL_DIR=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p www/assets xdg
export XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg"
printf '<!doctype html><html lang="pl"><meta charset="utf-8"><title>Probna</title><script src="/assets/app.3f9a1c.js"></script><p>probna strona</p></html>\n' > www/index.html
cp www/index.html www/kontakt.html
for i in $(seq 1 400); do printf 'export function f%s(a,b){return a+b*%s;}\n' "$i" "$i"; done > www/assets/app.3f9a1c.js
bash "$SKILL_DIR/scripts/prekompresja.sh" www
cp "$SKILL_DIR/assets/witryna-statyczna.Caddyfile" Caddyfile
caddy run --config Caddyfile --adapter caddyfile > serwer.log 2>&1 &
P=$!
trap 'kill $P 2>/dev/null' EXIT
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 21380 /
sleep 1
O="--cacert $PWD/xdg/caddy/pki/authorities/local/root.crt --resolve localhost:21381:127.0.0.1"
bash "$SKILL_DIR/scripts/kontrola-naglowkow.sh" https://localhost:21381/ $O
bash "$SKILL_DIR/scripts/pomiar-kompresji.sh" https://localhost:21381/assets/app.3f9a1c.js $O
curl -s $O -o /dev/null -D - https://localhost:21381/assets/app.3f9a1c.js | grep -i '^cache-control'
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' 'http://localhost:21380/kontakt?x=1'
curl -s $O -o /dev/null -w 'czysty-adres %{http_code}\n' https://localhost:21381/kontakt
curl -s $O -o /dev/null -w 'brak %{http_code}\n' https://localhost:21381/nie-ma

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/proba-statyki.sh`
