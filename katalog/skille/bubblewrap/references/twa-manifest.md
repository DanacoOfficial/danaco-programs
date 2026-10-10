---
skill: bubblewrap
danaco-id: danaco-id-0933
program: bubblewrap
plik: references/twa-manifest.md
temat: "Pola twa-manifest.json, wartości zalecane i pełny wzór pliku"
---
# twa-manifest.json

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy edytujesz `twa-manifest.json` ręcznie albo poprawiasz wynik
`scripts/twa-z-manifestu.sh`.

## Pola, które decydują o jakości

| Pole | Znaczenie i decyzja |
|---|---|
| `packageId` | `pl.firma.aplikacja`; po publikacji nie do zmiany |
| `host`, `startUrl`, `fullScopeUrl` | domena PWA i zakres; linki spoza zakresu otwierają się w karcie przeglądarki |
| `name`, `launcherName` | pełna nazwa i nazwa pod ikoną (do ok. 12 znaków, dłuższa jest ucięta) |
| `themeColor`, `navigationColor`, `backgroundColor` (+ `…Dark`) | kolory marki: pasek systemowy, pasek nawigacji, ekran startowy |
| `iconUrl`, `maskableIconUrl` | PNG co najmniej 512 × 512; maskowalna z logo w środkowych 80% |
| `appVersion` | nazwa wersji (`1.0.0`); pole `appVersionName` w pliku jest ignorowane, a APK dostaje wtedy `versionName=''` |
| `appVersionCode` | liczba rosnąca przy każdym wydaniu do Play |
| `signingKey.path`, `signingKey.alias` | magazyn kluczy aplikacji (ścieżka bezwzględna) |
| `fallbackType` | `customtabs` (zalecane) albo `webview` |
| `minSdkVersion` | 23 (Android 6); niżej nie schodź |
| `enableNotifications` | `true` tylko gdy PWA używa powiadomień |
| `fingerprints` | odciski SHA-256 do `assetlinks.json` |

## Wzór

```json
{
  "packageId": "pl.przyklad.aplikacja",
  "host": "www.przyklad.pl",
  "name": "Nazwa aplikacji",
  "launcherName": "Nazwa",
  "display": "standalone",
  "themeColor": "#1A2B6D",
  "themeColorDark": "#1A2B6D",
  "navigationColor": "#1A2B6D",
  "navigationColorDark": "#1A2B6D",
  "navigationDividerColor": "#1A2B6D",
  "navigationDividerColorDark": "#1A2B6D",
  "backgroundColor": "#FFFFFF",
  "enableNotifications": false,
  "startUrl": "/",
  "iconUrl": "https://www.przyklad.pl/icon-512.png",
  "maskableIconUrl": "https://www.przyklad.pl/icon-512-maskable.png",
  "splashScreenFadeOutDuration": 300,
  "signingKey": {"path": "/sciezka/projektu/klucz.keystore", "alias": "klucz"},
  "appVersion": "1.0.0",
  "appVersionCode": 1,
  "shortcuts": [],
  "generatorApp": "bubblewrap-cli",
  "webManifestUrl": "https://www.przyklad.pl/manifest.json",
  "fallbackType": "customtabs",
  "features": {},
  "alphaDependencies": {"enabled": false},
  "enableSiteSettingsShortcut": true,
  "isChromeOSOnly": false,
  "isMetaQuest": false,
  "fullScopeUrl": "https://www.przyklad.pl/",
  "minSdkVersion": 23,
  "orientation": "default",
  "additionalTrustedOrigins": [],
  "retainedBundles": [],
  "displayOverride": []
}
```

Po każdej edycji ręcznej uruchom `bubblewrap update --skipVersionUpgrade < /dev/null`, bo `build`
porównuje sumę SHA-1 pliku z `manifest-checksum.txt` i przy różnicy pyta o aktualizację.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bubblewrap` · danaco-id-0933 · plik `references/twa-manifest.md`
