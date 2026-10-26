#!/usr/bin/env bash
# skill: schemathesis
# danaco-id: danaco-id-1053
# program: schemathesis
# plik: scripts/uruchom-serwer.sh
# Uruchamia w tle serwer-testowy.py na wolnym porcie 127.0.0.1 i czeka na gotowość.
# Zapisuje serwer.port i serwer.pid w katalogu bieżącym i wypisuje adres bazowy.
# Zatrzymanie: kill "$(cat serwer.pid)".
# Użycie: uruchom-serwer.sh [--naprawiony]
set -euo pipefail
katalog_skryptu=$(cd "$(dirname "$0")" && pwd)
port=$(python3 -I -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')
rm -f serwer.gotowy
python3 -I "$katalog_skryptu/serwer-testowy.py" "$port" "$@" > serwer.log 2>&1 &
echo $! > serwer.pid
echo "$port" > serwer.port
for _ in $(seq 50); do
  [ -f serwer.gotowy ] && { echo "http://127.0.0.1:$port"; exit 0; }
  sleep 0.1
done
echo "serwer testowy nie wystartował, zobacz serwer.log" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `schemathesis` · danaco-id-1053 · plik `scripts/uruchom-serwer.sh`
