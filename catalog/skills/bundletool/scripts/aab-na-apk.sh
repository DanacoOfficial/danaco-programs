#!/usr/bin/env bash
# skill: bundletool
# danaco-id: danaco-id-0934
# program: bundletool
# plik: scripts/aab-na-apk.sh
# Waliduje AAB, buduje podpisany uniwersalny APK, sprawdza podpis i podaje rozmiar pobrania.
# Użycie: aab-na-apk.sh plik.aab magazyn.keystore alias   (hasło w zmiennej HASLO)
# Wynik: plik.apk obok AAB. Kod wyjścia: 0 poprawny APK, 1 błąd walidacji lub podpisu, 2 błąd użycia.
set -euo pipefail

if [ "$#" -ne 3 ] || [ ! -f "$1" ] || [ ! -f "$2" ] || [ -z "${HASLO:-}" ]; then
  echo "BŁĄD: użycie: aab-na-apk.sh plik.aab magazyn.keystore alias (hasło w zmiennej HASLO)" >&2
  exit 2
fi

aab=$1
magazyn=$2
alias_klucza=$3
apks="${aab%.aab}.apks"
apk="${aab%.aab}.apk"
apksigner=/danaco-nexus/danaco-programs/code/android/sdk/build-tools/36.0.0/apksigner

katalog=$(mktemp -d "${TMPDIR:-/tmp}/aab-na-apk.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT
umask 077
printf '%s' "$HASLO" > "$katalog/haslo.txt"

if ! bundletool validate --bundle="$aab" > "$katalog/walidacja.txt" 2>&1; then
  head -3 "$katalog/walidacja.txt" >&2
  echo "BŁĄD: AAB niepoprawny" >&2
  exit 1
fi
echo "walidacja: poprawny AAB"

bundletool build-apks --bundle="$aab" --output="$apks" --mode=universal --overwrite \
  --ks="$magazyn" --ks-key-alias="$alias_klucza" --ks-pass="file:$katalog/haslo.txt" --key-pass="file:$katalog/haslo.txt" \
  > "$katalog/budowa.txt" 2>&1 || { head -3 "$katalog/budowa.txt" >&2; exit 1; }
if grep -q WARNING "$katalog/budowa.txt"; then
  echo "BŁĄD: bundletool ostrzega: $(grep -m1 WARNING "$katalog/budowa.txt")" >&2
  exit 1
fi

unzip -p "$apks" universal.apk > "$apk"
if ! "$apksigner" verify --print-certs "$apk" > "$katalog/podpis.txt" 2>&1; then
  echo "podpis: NIEZGODNY" >&2
  exit 1
fi
echo "podpis: zgodny"
sed -n 's/^Signer #1 certificate SHA-256 digest: /sha256 certyfikatu: /p' "$katalog/podpis.txt"
echo "apk: $apk ($(stat -c %s "$apk") B)"
echo "rozmiar pobrania (min,max): $(bundletool get-size total --apks="$apks" | tail -1)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bundletool` · danaco-id-0934 · plik `scripts/aab-na-apk.sh`
