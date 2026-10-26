#!/bin/sh
# skill: backstop
# danaco-id: danaco-id-1004
# program: backstop
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt BackstopJS do prób: strona/index.html i styl.css (nagłówek z datą
# i losowym licznikiem, baner z animacją, trzy karty z przyciskami), engine_scripts/onReady.js
# (wyłącza animacje, czeka na fonty), engine_scripts/onBefore.js (zamraża datę i losowość; ukryty
# licznik zachowuje szerokość, więc inna liczba cyfr przesuwała wyśrodkowaną stopkę)
# i backstop.json: viewporty telefon 375 i desktop 1280,
# scenariusz całej strony (próg 0,1%, te same wymiary) i scenariusz sekcji .karty (próg 0),
# adres file:// (bez serwera), raporty CI i json w katalogu wyniki/, wzorce w wzorce/.
# Użycie: projekt-probny.sh KATALOG
set -eu
KATALOG="${1:?podaj katalog}"
mkdir -p "$KATALOG/strona" "$KATALOG/engine_scripts"
D=$(cd "$KATALOG" && pwd)
cat > "$D/strona/index.html" <<'HTML'
<!doctype html>
<html lang="pl">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Oferta</title><link rel="stylesheet" href="styl.css"></head>
<body>
<header class="naglowek"><strong>Oferta</strong><nav><a href="#">Pakiety</a><a href="#">Kontakt</a></nav>
<span class="data" id="data"></span></header>
<section class="baner"><div class="slajd">Promocja tygodnia</div></section>
<main class="karty">
<article class="karta"><h2>Pakiet S</h2><p>Strona wizytówka</p><a class="przycisk" href="#">Wybierz</a></article>
<article class="karta"><h2>Pakiet M</h2><p>Sklep do 100 produktów</p><a class="przycisk" href="#">Wybierz</a></article>
<article class="karta"><h2>Pakiet L</h2><p>Sklep i integracje</p><a class="przycisk" href="#">Wybierz</a></article>
</main>
<footer class="stopka">Odwiedzin dziś: <span id="licznik"></span></footer>
<script>
document.getElementById('data').textContent = new Date().toLocaleString('pl-PL');
document.getElementById('licznik').textContent = Math.floor(Math.random() * 10000);
</script>
</body></html>
HTML
cat > "$D/strona/styl.css" <<'CSS'
body{margin:0;font-family:"DejaVu Sans",sans-serif;background:#f4f4f7;color:#1b1b1f}
.naglowek{display:flex;gap:1rem;align-items:center;padding:1rem;background:#1a2b6d;color:#fff}
.naglowek nav{display:flex;gap:1rem}.naglowek a{color:#fff}.data{margin-left:auto;font-size:.8rem}
.baner{overflow:hidden;background:#e0662a;color:#fff;height:80px}
.slajd{padding:1.5rem;font-size:1.4rem;animation:przesun 3s linear infinite}
@keyframes przesun{from{transform:translateX(0)}to{transform:translateX(60%)}}
.karty{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;padding:1rem}
.karta{background:#fff;border-radius:12px;padding:1.25rem;box-shadow:0 2px 6px rgba(0,0,0,.12)}
.karta h2{margin:0 0 .5rem;font-size:1.25rem}
.przycisk{display:inline-block;margin-top:1rem;padding:.6rem 1.2rem;border-radius:6px;background:#1a2b6d;color:#fff;text-decoration:none}
.stopka{padding:1rem;text-align:center;font-size:.85rem;color:#555}
CSS
cat > "$D/engine_scripts/onReady.js" <<'JS'
module.exports = async (page) => {
  await page.addStyleTag({ content: '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}' });
  await page.evaluate(() => document.fonts.ready);
};
JS
cp "$(dirname "$0")/../assets/onBefore-stabilizacja.js" "$D/engine_scripts/onBefore.js"
cat > "$D/backstop.json" <<JSON
{
  "id": "oferta",
  "viewports": [
    {"label": "telefon", "width": 375, "height": 800},
    {"label": "desktop", "width": 1280, "height": 800}
  ],
  "onBeforeScript": "onBefore.js",
  "onReadyScript": "onReady.js",
  "scenarios": [
    {"label": "oferta_cala", "url": "file://$D/strona/index.html", "hideSelectors": ["#data", "#licznik"],
     "delay": 100, "misMatchThreshold": 0.1, "requireSameDimensions": true},
    {"label": "oferta_karty", "url": "file://$D/strona/index.html", "selectors": [".karty"],
     "hideSelectors": ["#data", "#licznik"], "misMatchThreshold": 0}
  ],
  "paths": {
    "bitmaps_reference": "wzorce", "bitmaps_test": "wyniki/bitmaps_test", "engine_scripts": "engine_scripts",
    "html_report": "wyniki/html_report", "ci_report": "wyniki/ci_report", "json_report": "wyniki/json_report"
  },
  "report": ["CI", "json"],
  "engine": "puppeteer",
  "engineOptions": {"args": ["--no-sandbox", "--disable-dev-shm-usage"]},
  "asyncCaptureLimit": 2,
  "asyncCompareLimit": 4
}
JSON
echo "$D/backstop.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `backstop` · danaco-id-1004 · plik `scripts/projekt-probny.sh`
