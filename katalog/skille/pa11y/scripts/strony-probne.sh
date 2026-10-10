#!/bin/sh
# skill: pa11y
# danaco-id: danaco-id-1042
# program: pa11y
# plik: scripts/strony-probne.sh
# Zakłada w KATALOG strony do prób: strona.html (brak lang, obraz bez alt, pole bez etykiety,
# kontrast 1,92:1), menu.html (poprawna po załadowaniu, link o kontraście 1,61:1 widoczny dopiero
# po kliknięciu „Otwórz menu”) i stan.json z akcjami pa11y otwierającymi menu.
# Użycie: strony-probne.sh KATALOG
set -eu
KATALOG="${1:?podaj katalog}"
mkdir -p "$KATALOG"
cat > "$KATALOG/strona.html" <<'HTML'
<!doctype html>
<html><head><title>Próba</title></head>
<body><main><h1>Sklep</h1>
<img src="a.png">
<form><input type="text" name="email"></form>
<p style="color:#bbb;background:#fff">Słaby kontrast</p>
</main></body></html>
HTML
cat > "$KATALOG/menu.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><title>Menu</title></head>
<body><main><h1>Menu</h1>
<button id="otworz" type="button" onclick="document.getElementById('m').hidden=false">Otwórz menu</button>
<nav id="m" hidden><a href="#" style="color:#ccc;background:#fff">Oferta</a></nav>
</main></body></html>
HTML
cat > "$KATALOG/stan.json" <<'JSON'
{"actions": ["click element #otworz", "wait for element #m to be visible"], "screenCapture": "menu.png"}
JSON
echo "$KATALOG"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pa11y` · danaco-id-1042 · plik `scripts/strony-probne.sh`
