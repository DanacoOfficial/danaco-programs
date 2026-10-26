#!/bin/sh
# skill: geckodriver
# danaco-id: danaco-id-1015
# program: geckodriver
# plik: scripts/uruchom-geckodriver.sh
# Zakłada w KATALOG stronę strona.html (tytuł, nagłówek, pole #imie), uruchamia geckodriver
# na wolnym porcie 127.0.0.1 w tle i czeka, aż /status zwróci ready. Wypisuje port; PID zapisuje
# w KATALOG/geckodriver.pid, dziennik w KATALOG/geckodriver.log.
# Zatrzymanie: kill "$(cat KATALOG/geckodriver.pid)".
# Użycie: uruchom-geckodriver.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
cat > "$K/strona.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><title>Zamówienie</title></head>
<body><h1>Formularz zamówienia</h1><label for="imie">Imię</label><input id="imie"></body></html>
HTML
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
env -u DISPLAY geckodriver --host 127.0.0.1 --port "$PORT" > "$K/geckodriver.log" 2>&1 &
echo $! > "$K/geckodriver.pid"
i=0
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT/status', timeout=1)" 2>/dev/null; do
  i=$((i + 1)); [ "$i" -gt 100 ] && { echo "geckodriver nie wstał" >&2; exit 1; }; sleep 0.1
done
echo "$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `geckodriver` · danaco-id-1015 · plik `scripts/uruchom-geckodriver.sh`
