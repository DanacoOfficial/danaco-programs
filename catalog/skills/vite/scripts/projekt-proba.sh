#!/usr/bin/env bash
# skill: vite · danaco-id: danaco-id-1114 · program: vite · plik: scripts/projekt-proba.sh
# Minimalny projekt Vite bez zależności: index.html, moduł z importem, CSS, leniwie ładowany panel, plik .env.
set -euo pipefail
KATALOG="${1:?użycie: projekt-proba.sh <katalog>}"
[ -e "$KATALOG" ] && { echo "istnieje: $KATALOG" >&2; exit 1; }
mkdir -p "$KATALOG/src"
printf '{ "name": "projekt-proba", "private": true, "type": "module" }\n' > "$KATALOG/package.json"
cat > "$KATALOG/index.html" <<'HTML'
<!doctype html>
<html lang="pl">
<head><meta charset="utf-8"><title>Projekt próbny</title></head>
<body><div id="app"></div><script type="module" src="/src/main.js"></script></body>
</html>
HTML
cat > "$KATALOG/src/main.js" <<'JS'
import { powitanie } from './powitanie.js';
import './style.css';

document.getElementById('app').textContent = `${powitanie()} ${import.meta.env.VITE_API_URL} ${import.meta.env.TAJNE}`;
window.otworzPanel = () => import('./panel.js');
JS
printf "export const powitanie = () => 'Dzień dobry';\n" > "$KATALOG/src/powitanie.js"
printf "export default 'panel';\n" > "$KATALOG/src/panel.js"
printf 'body { color: #222; font-family: sans-serif; }\n' > "$KATALOG/src/style.css"
printf 'VITE_API_URL=https://api.klient.pl\nTAJNE=nie-powinno-wyciec\n' > "$KATALOG/.env"
echo "gotowe: $KATALOG"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
