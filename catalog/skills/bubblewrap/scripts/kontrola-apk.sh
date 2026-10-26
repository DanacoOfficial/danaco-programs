#!/usr/bin/env bash
# skill: bubblewrap
# danaco-id: danaco-id-0933
# program: bubblewrap
# plik: scripts/kontrola-apk.sh
# Raport z podpisanego APK: pakiet, wersja, poziom SDK, nazwa, weryfikacja podpisu i odcisk certyfikatu.
# Użycie: kontrola-apk.sh plik.apk
# Kod wyjścia: 0 podpis zgodny, 1 podpis niezgodny, 2 błąd użycia.
set -euo pipefail

if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj plik APK" >&2
  exit 2
fi

apk=$1
narzedzia=/danaco-nexus/danaco-programs/code/android/sdk/build-tools/36.0.0
dane=$("$narzedzia/aapt2" dump badging "$apk")

pakiet=$(printf '%s\n' "$dane" | sed -n "s/^package: name='\([^']*\)'.*/\1/p")
wersja=$(printf '%s\n' "$dane" | sed -n "s/^package: .*versionName='\([^']*\)'.*/\1/p")
kod=$(printf '%s\n' "$dane" | sed -n "s/^package: .*versionCode='\([^']*\)'.*/\1/p")
cel=$(printf '%s\n' "$dane" | sed -n "s/^targetSdkVersion:'\([^']*\)'.*/\1/p")
nazwa=$(printf '%s\n' "$dane" | sed -n "s/^application-label:'\([^']*\)'.*/\1/p")

echo "pakiet: $pakiet"
echo "wersja: $wersja (kod $kod)"
echo "targetSdkVersion: $cel"
echo "nazwa: $nazwa"

if ! certyfikaty=$("$narzedzia/apksigner" verify --print-certs "$apk" 2>&1); then
  echo "podpis: NIEZGODNY" >&2
  printf '%s\n' "$certyfikaty" >&2
  exit 1
fi
echo "podpis: zgodny"
skrot=$(printf '%s\n' "$certyfikaty" | sed -n 's/.*SHA-256 digest: //p' | head -1)
dwukropki=$(printf '%s' "$skrot" | tr 'a-f' 'A-F' | sed 's/../&:/g; s/:$//')
echo "sha256 certyfikatu: $skrot"
echo "odcisk do assetlinks: $dwukropki"
if [ -z "$wersja" ]; then
  echo "UWAGA: pusta nazwa wersji; w twa-manifest.json użyj pola appVersion" >&2
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bubblewrap` · danaco-id-0933 · plik `scripts/kontrola-apk.sh`
