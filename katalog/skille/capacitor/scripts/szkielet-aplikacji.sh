#!/bin/bash
# skill: capacitor
# danaco-id: danaco-id-1248
# program: capacitor
# plik: scripts/szkielet-aplikacji.sh
# Zakłada projekt Capacitor 8 z gotowej strony wzorcowej: wtyczki, platforma Android, ikony i ekran startowy z jednego
# źródła, podpis wydania z zmiennych środowiskowych, minimalne uprawnienia w manifeście, synchronizacja.
# Użycie: szkielet-aplikacji.sh KATALOG [appId] [nazwa] [--bez-wtyczek]
set -euo pipefail
KAT="${1:?podaj katalog projektu (poza ~ i poza katalogiem paczki)}"
APP_ID="${2:-pl.danaco.dziennik}"
NAZWA="${3:-Dziennik wizyt}"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SZABLON="$SKILL_DIR/assets/szablon-aplikacji"
WERSJA="$(capacitor --version)"

[ -e "$KAT/package.json" ] && { echo "w $KAT jest już projekt" >&2; exit 1; }
mkdir -p "$KAT"
cd "$KAT"
cp -r "$SZABLON/www" www
mkdir -p assets

cat > package.json <<JSON
{
  "name": "$(echo "$NAZWA" | tr 'A-Z ' 'a-z-' | tr -cd 'a-z0-9-')",
  "version": "1.0.0",
  "private": true
}
JSON
capacitor init "$NAZWA" "$APP_ID" --web-dir www >/dev/null

PAKIETY="@capacitor/core@$WERSJA @capacitor/android@$WERSJA"
[ "${4:-}" = "--bez-wtyczek" ] || PAKIETY="$PAKIETY @capacitor/app @capacitor/camera @capacitor/filesystem @capacitor/local-notifications @capacitor/splash-screen"
# shellcheck disable=SC2086
npm install --save-exact --prefer-offline --no-audit --no-fund $PAKIETY >/dev/null 2>&1

cat > capacitor.config.json <<JSON
{
  "appId": "$APP_ID",
  "appName": "$NAZWA",
  "webDir": "www",
  "backgroundColor": "#f4efe6",
  "plugins": {
    "SystemBars": { "insetsHandling": "css", "style": "DEFAULT", "initialViewportFitValueHint": "cover" },
    "SplashScreen": { "launchShowDuration": 0 },
    "LocalNotifications": { "smallIcon": "ic_stat_icon", "iconColor": "#c2410c" }
  }
}
JSON

capacitor add android >/dev/null
node "$SKILL_DIR/scripts/ikony-z-znaku.mjs" "$SZABLON/ikony/znak.svg" assets >/dev/null
capacitor-assets generate --android >/dev/null 2>&1

RES=android/app/src/main/res
cat > "$RES/drawable/ic_stat_icon.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFFFF" android:pathData="M5,4h2v16h-2zM9,6h10v2h-10zM9,11h7v2h-7zM9,16h5v2h-5z"/>
</vector>
XML

python3 -I - "$PWD" <<'PY'
import pathlib, re, sys
korzen = pathlib.Path(sys.argv[1]) / "android" / "app"
manifest = korzen / "src/main/AndroidManifest.xml"
tekst = manifest.read_text(encoding="utf-8")
tekst = tekst.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
                      '<manifest xmlns:android="http://schemas.android.com/apk/res/android"\n    xmlns:tools="http://schemas.android.com/tools">')
tekst = tekst.replace('android:allowBackup="true"', 'android:allowBackup="false"')
tekst = tekst.replace('<uses-permission android:name="android.permission.INTERNET" />',
    '<uses-permission android:name="android.permission.INTERNET" />\n'
    '    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" tools:node="remove" />')
manifest.write_text(tekst, encoding="utf-8")

gradle = korzen / "build.gradle"
tekst = gradle.read_text(encoding="utf-8")
podpis = '''    signingConfigs {
        release {
            def plikKlucza = System.getenv("KS_PLIK")
            if (plikKlucza) {
                storeFile file(plikKlucza)
                storePassword System.getenv("KS_HASLO")
                keyAlias System.getenv("KS_ALIAS")
                keyPassword System.getenv("KS_HASLO")
            }
        }
    }
    buildTypes {
        release {
            signingConfig System.getenv("KS_PLIK") ? signingConfigs.release : null
'''
tekst = re.sub(r"    buildTypes \{\n        release \{\n", podpis, tekst, count=1)
gradle.write_text(tekst, encoding="utf-8")
PY
capacitor sync android >/dev/null 2>&1
echo "gotowe: $KAT (Capacitor $WERSJA, $APP_ID)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `capacitor` · danaco-id-1248 · plik `scripts/szkielet-aplikacji.sh`
