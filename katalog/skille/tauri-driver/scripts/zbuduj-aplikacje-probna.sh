#!/bin/bash
# skill: tauri-driver
# danaco-id: danaco-id-1056
# program: tauri-driver
# plik: scripts/zbuduj-aplikacje-probna.sh
# Buduje minimalną aplikację Tauri 2 z assets/aplikacja-probna w podanym katalogu i wypisuje ścieżkę binarki.
# Użycie: APP=$(zbuduj-aplikacje-probna.sh KATALOG)   pierwsza budowa ok. 2 min i ok. 1,5 GB w KATALOG/target
set -euo pipefail
kat=$(realpath -m "${1:?katalog roboczy}")
zrodlo="$(dirname "$(realpath "$0")")/../assets/aplikacja-probna"
mkdir -p "$kat"
mkdir -p "$kat/app/capabilities" "$kat/app/icons"
cp -a "$zrodlo/." "$kat/app/"
# Pliki JSON i ikona powstają tutaj, bo konfiguracja Tauri nie przyjmuje obcych pól na nagłówek paczki.
cat >"$kat/app/tauri.conf.json" <<'JSON'
{"productName": "probna", "version": "0.1.0", "identifier": "pl.danaco.probna",
 "build": {"frontendDist": "dist"},
 "app": {"withGlobalTauri": true, "windows": [{"title": "Próbna", "width": 800, "height": 600}], "security": {"csp": null}}}
JSON
echo '{"identifier": "default", "windows": ["main"], "permissions": ["core:default"]}' >"$kat/app/capabilities/default.json"
# Ikona musi mieć kanał alfa, inaczej makro generate_context! przerywa budowę („is not RGBA”).
magick -size 64x64 xc:'#1f4e78' -alpha set -define png:color-type=6 "$kat/app/icons/icon.png"
export CARGO_TARGET_DIR="$kat/target"
# Bez informacji debugowych binarka ma ok. 25 MB zamiast 200 MB, a target/ jest mniejszy.
export CARGO_PROFILE_DEV_DEBUG=0
(cd "$kat/app" && nice -n 10 cargo build -j "${ZADANIA:-4}" --quiet) >&2
echo "$CARGO_TARGET_DIR/debug/probna"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tauri-driver` · danaco-id-1056 · plik `scripts/zbuduj-aplikacje-probna.sh`
