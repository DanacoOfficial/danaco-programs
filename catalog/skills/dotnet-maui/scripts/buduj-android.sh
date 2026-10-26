#!/usr/bin/env bash
# skill: dotnet-maui
# danaco-id: danaco-id-0937
# program: dotnet-maui
# plik: scripts/buduj-android.sh
# Buduje projekt MAUI na Androida (Release), opcjonalnie z podpisem własnym kluczem, i drukuje raport z APK.
# Użycie: buduj-android.sh KATALOG_PROJEKTU [--keystore ŚCIEŻKA --alias ALIAS] [--application-id ID] [--version NAZWA] [--version-code N]
# Hasło klucza w zmiennej HASLO. Kod wyjścia: 0 pakiet powstał i podpis jest zgodny, 1 błąd budowy lub podpisu, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 1 ] || [ ! -d "$1" ]; then
  echo "BŁĄD: podaj katalog projektu MAUI" >&2
  exit 2
fi

projekt=$1
shift
keystore=""
alias_klucza=""
opcje=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    --keystore) keystore=$2; shift 2 ;;
    --alias) alias_klucza=$2; shift 2 ;;
    --application-id) opcje+=("-p:ApplicationId=$2"); shift 2 ;;
    --version) opcje+=("-p:ApplicationDisplayVersion=$2"); shift 2 ;;
    --version-code) opcje+=("-p:ApplicationVersion=$2"); shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done

if [ -n "$keystore" ]; then
  if [ -z "$alias_klucza" ] || [ -z "${HASLO:-}" ]; then
    echo "BŁĄD: podpis wymaga --alias i hasła w zmiennej HASLO" >&2
    exit 2
  fi
  opcje+=("-p:AndroidKeyStore=true" "-p:AndroidSigningKeyStore=$keystore" "-p:AndroidSigningKeyAlias=$alias_klucza"
    "-p:AndroidSigningKeyPass=env:HASLO" "-p:AndroidSigningStorePass=env:HASLO" "-p:AndroidPackageFormat=apk")
fi

export DOTNET_CLI_UI_LANGUAGE=en
dziennik=$(mktemp "${TMPDIR:-/tmp}/maui-budowa.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -f "$dziennik"' EXIT

if ! nice -n 10 timeout 900 dotnet-maui build "$projekt" -f net10.0-android -c Release -nologo -v q -m:2 "${opcje[@]}" > "$dziennik" 2>&1; then
  grep -E 'error [A-Z]+[0-9]+' "$dziennik" | sort -u | head -10 >&2
  echo "BŁĄD: budowa nie powiodła się" >&2
  exit 1
fi

wynik="$projekt/bin/Release/net10.0-android"
apk=$(ls -t "$wynik"/*-Signed.apk 2> /dev/null | head -1 || true)
if [ -z "$apk" ]; then
  apk=$(ls -t "$wynik"/*.apk 2> /dev/null | head -1 || true)
fi
if [ -z "$apk" ]; then
  echo "BŁĄD: brak APK w $wynik" >&2
  exit 1
fi

narzedzia=/danaco-nexus/danaco-programs/code/android/sdk/build-tools/36.0.0
dane=$("$narzedzia/aapt2" dump badging "$apk")
echo "plik: $apk ($(stat -c %s "$apk") B)"
echo "pakiet: $(printf '%s\n' "$dane" | sed -n "s/^package: name='\([^']*\)'.*/\1/p")"
echo "wersja: $(printf '%s\n' "$dane" | sed -n "s/^package: .*versionName='\([^']*\)'.*/\1/p") (kod $(printf '%s\n' "$dane" | sed -n "s/^package: .*versionCode='\([^']*\)'.*/\1/p"))"
echo "nazwa: $(printf '%s\n' "$dane" | sed -n "s/^application-label:'\([^']*\)'.*/\1/p")"

if certyfikaty=$("$narzedzia/apksigner" verify --print-certs "$apk" 2>&1); then
  echo "podpis: zgodny"
  printf '%s\n' "$certyfikaty" | sed -n 's/^Signer #1 certificate DN: /certyfikat: /p; s/^Signer #1 certificate SHA-256 digest: /sha256: /p'
else
  echo "podpis: NIEZGODNY" >&2
  exit 1
fi
if [ -z "$keystore" ]; then
  echo "UWAGA: pakiet podpisany kluczem debug; do sklepu użyj --keystore" >&2
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dotnet-maui` · danaco-id-0937 · plik `scripts/buduj-android.sh`
