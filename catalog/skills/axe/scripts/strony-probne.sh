#!/bin/sh
# skill: axe
# danaco-id: danaco-id-1003
# program: axe
# plik: scripts/strony-probne.sh
# Zakłada w KATALOG dwie strony do prób: strona.html (brak lang, obraz bez alt, pole bez etykiety,
# kontrast 1,92:1) i poprawna.html (bez naruszeń). Wypisuje adresy file:// obu stron.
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
cat > "$KATALOG/poprawna.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><title>Poprawna</title></head>
<body><main><h1>Kontakt</h1>
<img src="mapa.png" alt="Mapa dojazdu do biura">
<form><label for="e">Adres e-mail</label><input id="e" type="email" name="email"><button>Wyślij</button></form>
</main></body></html>
HTML
D=$(cd "$KATALOG" && pwd)
echo "file://$D/strona.html file://$D/poprawna.html"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `axe` · danaco-id-1003 · plik `scripts/strony-probne.sh`
