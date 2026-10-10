#!/bin/sh
# skill: mitmweb
# danaco-id: danaco-id-0073
# program: mitmweb
# plik: scripts/uruchom-panel.sh
# Użycie: uruchom-panel.sh PORT_POSREDNIKA PORT_PANELU [opcje mitmweb]
# Uruchamia mitmweb w tle na 127.0.0.1 bez otwierania przeglądarki, zapisuje PID w mitmweb.pid,
# katalog CA w konf, i czeka na otwarcie portu panelu.
set -e
posrednik="$1"
panel="$2"
shift 2
skrypty="$(dirname "$0")"
mitmweb --set confdir="$PWD/konf" --listen-host 127.0.0.1 --listen-port "$posrednik" \
  --web-host 127.0.0.1 --web-port "$panel" --no-web-open-browser "$@" > mitmweb.log 2>&1 &
echo $! > mitmweb.pid
sh "$skrypty/czekaj-na-port.sh" "$panel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmweb` · danaco-id-0073 · plik `scripts/uruchom-panel.sh`
