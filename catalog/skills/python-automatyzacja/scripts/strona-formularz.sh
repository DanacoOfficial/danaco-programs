#!/bin/sh
# skill: python-automatyzacja
# danaco-id: danaco-id-1050
# program: python-automatyzacja
# plik: scripts/strona-formularz.sh
# Zakłada w KATALOG stronę formularz.html: pola #imie, #ilosc, lista #dostawa, przycisk #wyslij;
# wynik w #wynik pojawia się po 800 ms (setTimeout), więc test musi czekać na warunek, nie na czas.
# Wypisuje adres file:// strony.
# Użycie: strona-formularz.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
cat > "$K/formularz.html" <<'HTML'
<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><title>Zamówienie</title></head>
<body><h1>Zamówienie</h1>
<label for="imie">Imię</label><input id="imie">
<label for="ilosc">Ilość</label><input id="ilosc" type="number" value="1">
<label for="dostawa">Dostawa</label><select id="dostawa"><option value="kurier">Kurier</option><option value="paczkomat">Paczkomat</option></select>
<button id="wyslij" type="button">Wyślij</button>
<p id="wynik"></p>
<script>
document.getElementById('wyslij').onclick = function () {
  setTimeout(function () {
    var i = document.getElementById('imie').value, n = document.getElementById('ilosc').value;
    var d = document.getElementById('dostawa').value;
    document.getElementById('wynik').textContent = 'Dziękujemy, ' + i + ' – ' + n + ' szt., ' + d;
  }, 800);
};
</script></body></html>
HTML
D=$(cd "$K" && pwd)
echo "file://$D/formularz.html"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-automatyzacja` · danaco-id-1050 · plik `scripts/strona-formularz.sh`
