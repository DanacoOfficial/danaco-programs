#!/bin/sh
# skill: adb · danaco-id: danaco-id-0930 · program: adb · plik: scripts/apk-minimalny.sh
# Tworzy niepodpisany APK bez kodu (sam manifest) narzędziem aapt2 - wejście do prób podpisu,
# wyrównania i kontroli metadanych bez budowy projektu Gradle.
set -eu
wyjscie="${1:?użycie: apk-minimalny.sh <plik.apk> [pakiet] [uprawnienie]}"
pakiet="${2:-pl.danaco.proba}"
uprawnienie="${3:-CAMERA}"
SDK=/danaco-nexus/danaco-programs/code/android/sdk
robocze=$(mktemp -d "${TMPDIR:-/tmp}/apk-min.XXXXXX")
cat > "$robocze/AndroidManifest.xml" <<MANIFEST
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$pakiet" android:versionCode="7" android:versionName="1.2">
  <uses-sdk android:minSdkVersion="24" android:targetSdkVersion="36"/>
  <uses-permission android:name="android.permission.$uprawnienie"/>
  <application android:label="Proba" android:hasCode="false"/>
</manifest>
MANIFEST
"$SDK/build-tools/36.0.0/aapt2" link -o "$wyjscie" --manifest "$robocze/AndroidManifest.xml" -I "$SDK/platforms/android-36/android.jar"
rm -r "$robocze"
echo "$wyjscie"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
