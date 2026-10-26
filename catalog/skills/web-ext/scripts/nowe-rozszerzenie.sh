#!/usr/bin/env bash
# skill: web-ext · danaco-id: danaco-id-1117 · program: web-ext · plik: scripts/nowe-rozszerzenie.sh
# Szkielet rozszerzenia MV3 dla Firefoksa i Chrome: manifest, tło, skrypt treści, popup, ikony 48 i 128 px.
set -euo pipefail
KATALOG="${1:?użycie: nowe-rozszerzenie.sh <katalog> [nazwa] [domena] [id-gecko]}"
NAZWA="${2:-Nexus Notatki}"
DOMENA="${3:-danaco.example}"
ID="${4:-notatki@$DOMENA}"
[ -e "$KATALOG" ] && { echo "istnieje: $KATALOG" >&2; exit 1; }
mkdir -p "$KATALOG/icons"

cat > "$KATALOG/manifest.json" <<JSON
{
  "manifest_version": 3,
  "name": "$NAZWA",
  "version": "1.0.0",
  "description": "Zapisuje zaznaczony tekst jako notatkę.",
  "permissions": ["storage", "activeTab", "scripting"],
  "host_permissions": ["https://*.$DOMENA/*"],
  "background": { "service_worker": "bg.js", "scripts": ["bg.js"] },
  "action": { "default_popup": "popup.html" },
  "content_scripts": [{ "matches": ["https://*.$DOMENA/*"], "js": ["cs.js"] }],
  "browser_specific_settings": {
    "gecko": {
      "id": "$ID",
      "strict_min_version": "140.0",
      "data_collection_permissions": { "required": ["none"] }
    },
    "gecko_android": { "strict_min_version": "142.0" }
  },
  "icons": { "48": "icons/48.png", "128": "icons/128.png" }
}
JSON

cat > "$KATALOG/bg.js" <<'JS'
chrome.runtime.onMessage.addListener((wiadomosc) => {
  chrome.storage.local.set({ ostatnia: wiadomosc.tekst });
});
JS

cat > "$KATALOG/cs.js" <<'JS'
document.addEventListener('mouseup', () => {
  const tekst = window.getSelection().toString();
  if (tekst) chrome.runtime.sendMessage({ tekst });
});
JS

cat > "$KATALOG/popup.js" <<'JS'
chrome.storage.local.get('ostatnia').then((wynik) => {
  document.getElementById('ostatnia').textContent = wynik.ostatnia || 'Brak notatek';
});
JS

printf '<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><title>Notatki</title></head>\n<body><p id="ostatnia"></p><script src="popup.js"></script></body></html>\n' > "$KATALOG/popup.html"

python3 - "$KATALOG/icons" <<'PY'
import struct, sys, zlib
def png(sciezka, bok):
    wiersz = b"\x00" + bytes((11, 95, 255, 255)) * bok
    dane = zlib.compress(wiersz * bok)
    def blok(typ, tresc):
        return struct.pack(">I", len(tresc)) + typ + tresc + struct.pack(">I", zlib.crc32(typ + tresc))
    naglowek = struct.pack(">IIBBBBB", bok, bok, 8, 6, 0, 0, 0)
    open(sciezka, "wb").write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", naglowek) + blok(b"IDAT", dane) + blok(b"IEND", b""))
for bok in (48, 128):
    png(f"{sys.argv[1]}/{bok}.png", bok)
PY
echo "gotowe: $KATALOG (manifest.json, bg.js, cs.js, popup.html, popup.js, icons/48.png, icons/128.png)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
