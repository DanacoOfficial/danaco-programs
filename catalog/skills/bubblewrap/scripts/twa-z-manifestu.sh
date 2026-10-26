#!/usr/bin/env bash
# skill: bubblewrap
# danaco-id: danaco-id-0933
# program: bubblewrap
# plik: scripts/twa-z-manifestu.sh
# Tworzy twa-manifest.json z manifestu PWA, bez interaktywnego kreatora bubblewrap init.
# Użycie: twa-z-manifestu.sh --manifest-url URL --package-id pl.firma.aplikacja --keystore ŚCIEŻKA --alias ALIAS --out KATALOG
# Kod wyjścia: 0 plik zapisany, 1 manifest PWA niepoprawny, 2 błąd użycia.
set -euo pipefail

url=""
pakiet=""
keystore=""
alias_klucza="klucz"
wyjscie="."

while [ "$#" -gt 0 ]; do
  case "$1" in
    --manifest-url) url=$2; shift 2 ;;
    --package-id) pakiet=$2; shift 2 ;;
    --keystore) keystore=$2; shift 2 ;;
    --alias) alias_klucza=$2; shift 2 ;;
    --out) wyjscie=$2; shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done

if [ -z "$url" ] || [ -z "$pakiet" ] || [ -z "$keystore" ]; then
  echo "BŁĄD: wymagane --manifest-url, --package-id i --keystore" >&2
  exit 2
fi

manifest=$(curl -fsS "$url") || { echo "BŁĄD: nie pobrano $url" >&2; exit 1; }
printf '%s' "$manifest" | jq -e '.name' > /dev/null || { echo "BŁĄD: manifest PWA bez pola name" >&2; exit 1; }

zrodlo=${url%%\?*}
protokol=${zrodlo%%://*}
reszta=${zrodlo#*://}
host=${reszta%%/*}
origin="$protokol://$host"
katalog_url=${zrodlo%/*}

mkdir -p "$wyjscie"
printf '%s' "$manifest" | jq \
  --arg pakiet "$pakiet" --arg host "$host" --arg origin "$origin" --arg katalog "$katalog_url" \
  --arg manifest_url "$url" --arg keystore "$keystore" --arg alias "$alias_klucza" '
  def rozwiaz($sciezka):
    if ($sciezka | test("^https?://")) then $sciezka
    elif ($sciezka | startswith("/")) then $origin + $sciezka
    else $katalog + "/" + $sciezka end;
  def ikona($maskowalna):
    [.icons[]? | select((.sizes // "") | contains("512x512"))
      | select(((.purpose // "any") | contains("maskable")) == $maskowalna)] | first | .src // empty;
  (ikona(false)) as $zwykla
  | (ikona(true)) as $maskowalna
  | {
      packageId: $pakiet,
      host: $host,
      name: .name,
      launcherName: ((.short_name // .name) | .[0:12]),
      display: (.display // "standalone"),
      themeColor: (.theme_color // "#000000"),
      themeColorDark: (.theme_color // "#000000"),
      navigationColor: (.theme_color // "#000000"),
      navigationColorDark: (.theme_color // "#000000"),
      navigationDividerColor: (.theme_color // "#000000"),
      navigationDividerColorDark: (.theme_color // "#000000"),
      backgroundColor: (.background_color // "#FFFFFF"),
      enableNotifications: false,
      startUrl: (.start_url // "/"),
      iconUrl: rozwiaz($zwykla // $maskowalna // ""),
      maskableIconUrl: rozwiaz($maskowalna // $zwykla // ""),
      splashScreenFadeOutDuration: 300,
      signingKey: {path: $keystore, alias: $alias},
      appVersion: "1.0.0",
      appVersionCode: 1,
      shortcuts: [],
      generatorApp: "bubblewrap-cli",
      webManifestUrl: $manifest_url,
      fallbackType: "customtabs",
      features: {},
      alphaDependencies: {enabled: false},
      enableSiteSettingsShortcut: true,
      isChromeOSOnly: false,
      isMetaQuest: false,
      fullScopeUrl: ($origin + (.scope // "/")),
      minSdkVersion: 23,
      orientation: "default",
      additionalTrustedOrigins: [],
      retainedBundles: [],
      displayOverride: []
    }' > "$wyjscie/twa-manifest.json"

if ! jq -e '(.iconUrl | length) > (.host | length) + 8' "$wyjscie/twa-manifest.json" > /dev/null; then
  echo "BŁĄD: manifest PWA bez ikony 512x512" >&2
  exit 1
fi
echo "zapisano $wyjscie/twa-manifest.json"
echo "dalej: bubblewrap update --skipVersionUpgrade < /dev/null, potem bubblewrap build --skipPwaValidation < /dev/null"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bubblewrap` · danaco-id-0933 · plik `scripts/twa-z-manifestu.sh`
