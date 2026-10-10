#!/usr/bin/env bash
# skill: bubblewrap
# danaco-id: danaco-id-0933
# program: bubblewrap
# plik: scripts/proba-twa.sh
# Próbna budowa TWA od zera: lokalna PWA, klucz tymczasowy, twa-manifest.json, update i build.
# Użycie: proba-twa.sh pl.firma.proba [katalog-roboczy]
# Wynik: katalog-roboczy/projekt z app-release-signed.apk i app-release-bundle.aab; kod 0 gdy oba powstały.
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "BŁĄD: podaj identyfikator pakietu, np. pl.firma.proba" >&2
  exit 2
fi

pakiet=$1
roboczy=${2:-$PWD/proba-twa}
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
port=$((24000 + RANDOM % 4000))

mkdir -p "$roboczy/web" "$roboczy/projekt"
magick -size 512x512 xc:'#1A2B6D' "$roboczy/web/icon-512.png"
cp "$roboczy/web/icon-512.png" "$roboczy/web/icon-512-maskable.png"
cat > "$roboczy/web/manifest.json" <<MANIFEST
{"name":"Aplikacja próbna","short_name":"Próba","start_url":"/","display":"standalone","theme_color":"#1A2B6D","background_color":"#ffffff","icons":[{"src":"/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"/icon-512-maskable.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}
MANIFEST

python3 -m http.server "$port" --bind 127.0.0.1 --directory "$roboczy/web" > /dev/null 2>&1 &
serwer=$!
trap 'kill $serwer 2> /dev/null || true' EXIT
sleep 1

haslo=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n')
export HASLO=$haslo
keytool -genkeypair -keystore "$roboczy/projekt/klucz.keystore" -alias klucz -keyalg RSA -keysize 2048 \
  -validity 10000 -storepass:env HASLO -keypass:env HASLO -dname "CN=Proba, O=Danaco, C=PL" > /dev/null 2>&1

bash "$skrypty/twa-z-manifestu.sh" --manifest-url "http://127.0.0.1:$port/manifest.json" \
  --package-id "$pakiet" --keystore "$roboczy/projekt/klucz.keystore" --alias klucz --out "$roboczy/projekt"

cd "$roboczy/projekt"
bubblewrap update --skipVersionUpgrade < /dev/null 2>&1 | grep -o 'Project updated successfully'
export BUBBLEWRAP_KEYSTORE_PASSWORD=$haslo BUBBLEWRAP_KEY_PASSWORD=$haslo
nice -n 10 timeout 800 bubblewrap build --skipPwaValidation < /dev/null 2>&1 | grep -oE 'Generated Android (APK|App Bundle)'
ls app-release-signed.apk app-release-bundle.aab

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bubblewrap` · danaco-id-0933 · plik `scripts/proba-twa.sh`
