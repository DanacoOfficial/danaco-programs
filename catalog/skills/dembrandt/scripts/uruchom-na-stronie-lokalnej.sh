#!/bin/sh
# skill: dembrandt
# danaco-id: danaco-id-1073
# program: dembrandt
# plik: scripts/uruchom-na-stronie-lokalnej.sh
# Użycie: uruchom-na-stronie-lokalnej.sh PLIK_HTML [OPCJE_DEMBRANDT ...]
# Serwuje PLIK_HTML na 127.0.0.1 tymczasowym serwerem HTTP, uruchamia na nim dembrandt z flagą
# --no-sandbox i limitem czasu, a po zakończeniu zatrzymuje serwer. Opcje dembrandt (na przykład
# --json-only, --dtcg --save-output, --compare baza.json) podaj po PLIKU_HTML. Wynik dembrandt idzie
# na standardowe wyjście i błędów bez zmian; kod wyjścia dembrandt jest kodem wyjścia skryptu.
# Zmienne: PORT_STRONY (domyślnie wolny port wskazany przez system) i LIMIT_CZASU w sekundach
# (domyślnie 120). Stały port bywa zajęty przez inną usługę serwera i dembrandt czytałby cudzą stronę.
set -e
plik="$1"
if [ -z "$plik" ] || [ ! -f "$plik" ]; then
  echo "Użycie: uruchom-na-stronie-lokalnej.sh PLIK_HTML [OPCJE_DEMBRANDT ...]" >&2
  exit 2
fi
shift
port="${PORT_STRONY:-$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')}"
limit="${LIMIT_CZASU:-120}"
katalog_strony=$(mktemp -d "${TMPDIR:-/tmp}/dembrandt-strona-XXXXXX")
cp "$plik" "$katalog_strony/strona.html"
(cd "$katalog_strony" && exec python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1) &
serwer=$!
trap 'kill "$serwer" 2>/dev/null; rm -r "$katalog_strony"' EXIT
for _ in 1 2 3 4 5 6 7 8 9 10; do
  python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$port/strona.html')" 2>/dev/null && break
  sleep 0.5
done
set +e
timeout "$limit" dembrandt "http://127.0.0.1:$port/strona.html" --no-sandbox "$@"
kod=$?
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dembrandt` · danaco-id-1073 · plik `scripts/uruchom-na-stronie-lokalnej.sh`
