#!/bin/sh
# skill: pa11y-ci
# danaco-id: danaco-id-1043
# program: pa11y-ci
# plik: scripts/serwis-probny.sh
# Zakłada w katalogu KATALOG dwie strony (poprawną i z błędami WCAG) oraz sitemap.xml z adresami
# produkcyjnymi https://www.przyklad.pl/, uruchamia serwer HTTP na 127.0.0.1 na wolnym porcie
# i wypisuje port. PID serwera zapisuje w KATALOG/serwer.pid (zatrzymanie: kill "$(cat KATALOG/serwer.pid)").
set -eu
KATALOG="${1:?podaj katalog}"
mkdir -p "$KATALOG"
cat > "$KATALOG/index.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><title>Strona główna</title></head>
<body><main><h1>Strona główna</h1><p>Treść dostępna.</p><a href="kontakt.html">Kontakt</a></main></body></html>
HTML
cat > "$KATALOG/kontakt.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><title>Kontakt</title></head>
<body><main><h1>Kontakt</h1><img src="mapa.png">
<form><input type="email" name="email"><button>Wyślij</button></form></main></body></html>
HTML
cat > "$KATALOG/sitemap.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://www.przyklad.pl/index.html</loc></url>
<url><loc>https://www.przyklad.pl/kontakt.html</loc></url>
</urlset>
XML
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$KATALOG" > "$KATALOG/serwer.log" 2>&1 &
echo $! > "$KATALOG/serwer.pid"
i=0
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT/sitemap.xml', timeout=1)" 2>/dev/null; do
  i=$((i + 1)); [ "$i" -gt 50 ] && { echo "serwer nie wstał" >&2; exit 1; }; sleep 0.1
done
echo "$PORT"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pa11y-ci` · danaco-id-1043 · plik `scripts/serwis-probny.sh`
