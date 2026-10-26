#!/usr/bin/env bash
# skill: bundletool
# danaco-id: danaco-id-0934
# program: bundletool
# plik: scripts/probny-aab.sh
# Buduje minimalny poprawny AAB (sam moduł bazowy, bez kodu) przez aapt2 i bundletool, bez Gradle.
# Użycie: probny-aab.sh wyjscie.aab [pakiet]   (domyślny pakiet pl.danaco.proba)
# Kod wyjścia: 0 AAB zapisany, 1 błąd budowy, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
  echo "BŁĄD: użycie: probny-aab.sh wyjscie.aab [pakiet]" >&2
  exit 2
fi

wyjscie=$(realpath -m "$1")
pakiet=${2:-pl.danaco.proba}
sdk=/danaco-nexus/danaco-programs/code/android/sdk
aapt2=$sdk/build-tools/36.0.0/aapt2
androidjar=$sdk/platforms/android-36/android.jar

katalog=$(mktemp -d "${TMPDIR:-/tmp}/probny-aab.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

cat > "$katalog/AndroidManifest.xml" <<MANIFEST
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$pakiet" android:versionCode="1" android:versionName="1.0">
  <application android:label="Aplikacja próbna" android:hasCode="false"/>
</manifest>
MANIFEST

"$aapt2" link --proto-format -o "$katalog/baza-surowa.zip" --manifest "$katalog/AndroidManifest.xml" \
  -I "$androidjar" --min-sdk-version 24 --target-sdk-version 36

mkdir -p "$katalog/rozpakowany/manifest"
(
  cd "$katalog/rozpakowany"
  unzip -q ../baza-surowa.zip
  mv AndroidManifest.xml manifest/
  zip -q -r ../baza.zip .
)

rm -f "$wyjscie"
bundletool build-bundle --modules="$katalog/baza.zip" --output="$wyjscie" 2> "$katalog/blad.txt" || {
  head -3 "$katalog/blad.txt" >&2
  exit 1
}
echo "zapisano $wyjscie ($(stat -c %s "$wyjscie") B), pakiet $pakiet"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bundletool` · danaco-id-0934 · plik `scripts/probny-aab.sh`
