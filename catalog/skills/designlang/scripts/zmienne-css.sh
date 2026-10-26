#!/usr/bin/env bash
# skill: designlang
# danaco-id: danaco-id-1075
# program: designlang
# plik: scripts/zmienne-css.sh
# Wypisuje zmienne CSS zadeklarowane w :root arkuszy strony, czyli źródło prawdy dla tokenów (designlang pomija stany i część odstępów).
# Użycie: zmienne-css.sh URL    Wynik: obiekt JSON nazwa -> wartość. Arkusze z innej domeny są niedostępne dla przeglądarki (CORS).
set -euo pipefail
url=${1:?podaj adres strony}
exec env -u DISPLAY shot-scraper javascript "$url" "Object.fromEntries([...document.styleSheets].flatMap(s => { try { return [...s.cssRules]; } catch (e) { return []; } }).filter(r => r.selectorText === ':root').flatMap(r => [...r.style].filter(p => p.startsWith('--')).map(p => [p, r.style.getPropertyValue(p).trim()])))"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `designlang` · danaco-id-1075 · plik `scripts/zmienne-css.sh`
