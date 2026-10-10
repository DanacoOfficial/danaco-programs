---
name: capacitor-assets
description: "Generuje komplet ikon aplikacji i ekranów startowych dla Androida (gęstości mdpi–xxxhdpi, ikony adaptacyjne, warianty nocne), iOS i PWA (ikony WebP 48–512 px wpisane do manifest.json) z jednego logo 1024 px (@capacitor/assets 3.0.5). Używaj zawsze, gdy zadanie brzmi: zrób ikony aplikacji z logo, ikona i splash dla Capacitora lub Ionic, ikony PWA do manifestu, ekran startowy jasny i ciemny, zmień ikonę aplikacji Android, także gdy użytkownik nie wymienia capacitor-assets. Favicon zwykłej strony robi favicons, ikony Fluttera flutter_launcher_icons."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0935
  program: capacitor-assets
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.0.5"
---

# capacitor-assets — ikony i ekrany startowe z jednego logo

Program czyta logo z katalogu `assets/` (albo `resources/`) i zapisuje gotowe pliki wprost do
projektu: `android/app/src/main/res/…`, `ios/App/App/Assets.xcassets/…` i `icons/` z wpisami
w `www/manifest.json`. Skalowanie robi biblioteka sharp, więc cały komplet powstaje w około sekundę.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `capacitor-assets` → Node + `/danaco-nexus/danaco-programs/grafika/ikony-eksport/program/node_modules/.bin/capacitor-assets` |
| wersja | 3.0.5 |
| pomoc | `--help` pokazuje tylko `--help` i `--version`; opcje `generate` wymienia tabela niżej (ze źródeł programu) |
| kod wyjścia | **0 także przy błędzie** (brak logo, brak platformy) — sprawdzaj podsumowanie `Totals` i pliki |

## Kiedy capacitor-assets, a kiedy inny program

- **capacitor-assets** — projekt Capacitor albo Ionic, ikony i splash Android/iOS, ikony PWA w manifeście.
- **capacitor** — samo pakowanie aplikacji web na Androida (po nim generujesz ikony tym programem).
- **favicons** — favicon i ikony zwykłej strony WWW (`favicon.ico`, `apple-touch-icon`).
- **flutter** — aplikacje Flutter mają własny generator (`flutter_launcher_icons`).
- **expo-nowy** — w projekcie Expo ikony wskazuje `app.json`, generuje je `expo prebuild`.

## Pliki wejściowe

| Plik w `assets/` | Rola |
|---|---|
| `logo.png` (albo `.svg`), min. 1024×1024 | jedno logo: ikony i splash z kolorem tła z opcji |
| `logo-dark.png` | logo na ciemny splash (opcjonalnie) |
| `icon-only.png`, `icon-foreground.png`, `icon-background.png` | ikona pełna albo warstwy ikony adaptacyjnej, gdy logo nie wystarcza |
| `splash.png`, `splash-dark.png` (2732×2732) | gotowy ekran startowy zamiast logo na tle |

Logo trzymaj na przezroczystym tle i z marginesem około 20%: ikona adaptacyjna Androida przycina
krawędzie maską (koło, kwadrat z zaokrągleniem), więc element dotykający brzegu zostanie ucięty.

## Opcje `generate`

| Opcja | Działanie |
|---|---|
| `--android`, `--ios`, `--pwa` | platformy; bez żadnej — wszystkie istniejące w projekcie |
| `--iconBackgroundColor`, `--iconBackgroundColorDark` | tło ikony z pojedynczego logo |
| `--splashBackgroundColor`, `--splashBackgroundColorDark` | tło ekranu startowego (jasny i ciemny) |
| `--logoSplashScale <liczba>` | wielkość logo na splashu (domyślnie 0.2 szerokości) |
| `--assetPath <katalog>` | katalog z plikami źródłowymi |
| `--pwaManifestPath <plik>` | manifest PWA inny niż `www/manifest.json` |
| `--androidFlavor <nazwa>` | wariant produktu Gradle (domyślnie `main`) |

## Przepisy

### Android: ikony, ikony adaptacyjne i ekrany startowe

```bash przepis
mkdir -p assets android/app/src/main/res
cp "$SKILL_DIR/assets/logo.png" assets/logo.png
# opcja-spoza-pomocy: --iconBackgroundColor, --splashBackgroundColor — opcje generate w dist/index.js programu
capacitor-assets generate --android --iconBackgroundColor '#12112a' --splashBackgroundColor '#12112a' 2>&1 | grep -o 'android: [0-9]* generated'
ls android/app/src/main/res/mipmap-anydpi-v26/
test -f android/app/src/main/res/drawable-port-night-xxxhdpi/splash.png && echo "splash nocny jest"
# oczekiwane: android: 74 generated
# oczekiwane: ic_launcher.xml
# oczekiwane: splash nocny jest
```

Wystarczy pusty katalog `android/app/src/main/res` — program sam tworzy podkatalogi gęstości.
W prawdziwym projekcie najpierw `capacitor add android`, potem ten program.

### PWA: ikony WebP wpisane do manifestu

```bash przepis
mkdir -p assets www
cp "$SKILL_DIR/assets/logo.png" assets/logo.png
echo '{"name":"Sklep","short_name":"Sklep","icons":[]}' > www/manifest.json
capacitor-assets generate --pwa 2>&1 | grep -o 'pwa: [0-9]* generated'
node -e 'const m=require("./www/manifest.json"); console.log(m.icons.length, m.icons[0].src, m.icons[0].type)'
# oczekiwane: pwa: 7 generated
# oczekiwane: 7 ../icons/icon-48.webp image/png
```

Program wpisuje `type: image/png` przy plikach WebP — przy ścisłej walidacji manifestu popraw na
`image/webp`. Ścieżki `../icons/…` są względne wobec `www/`; gdy strona serwuje `icons/` z innego
miejsca, przenieś katalog albo popraw wpisy.

### Kod 0 mimo braku logo — sprawdzaj wynik

```bash przepis
mkdir -p android/app/src/main/res
capacitor-assets generate --android > log.txt 2>&1; echo "kod $?"
grep -o 'Asset directory not found' log.txt
find android -type f | wc -l
# oczekiwane: kod 0
# oczekiwane: Asset directory not found
# oczekiwane: 0
```

W skryptach nie polegaj na kodzie wyjścia: sprawdź wiersz `Totals` albo liczbę plików w `res/`.

## iOS

Generowanie iOS wymaga katalogu `ios/App/App/Assets.xcassets` z plikami `Contents.json` w
`AppIcon.appiconset` i `Splash.imageset`, który tworzy `cap add ios` (Capacitor iOS, macOS).
Na tym serwerze nie ma paczki `@capacitor/ios`, więc ikony iOS generuj w projekcie przyniesionym
z macOS albo z repozytorium klienta; bez struktury program kończy się ostrzeżeniem
`iOS platform not found … skipping` albo błędem zapisu `unable to open for write`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No platforms found, exiting`, kod 0 | brak `android/`, `ios/App` lub manifestu | utwórz platformę albo podaj `--pwa` z manifestem |
| `ENOENT … www/manifest.json` | `--pwa` bez manifestu | utwórz manifest albo `--pwaManifestPath` |
| ikona ucięta na telefonie | logo bez marginesu | margines ok. 20% albo osobne `icon-foreground.png` |
| ikona na białym tle zamiast koloru marki | brak `--iconBackgroundColor` | podaj kolor tła albo `icon-background.png` |
| nowa ikona nie widać w aplikacji | nie przebudowano APK | `capacitor sync android` i ponowna budowa |

## Pliki paczki

- `assets/logo.png` — wzorcowe logo 1024×1024 z przezroczystym tłem; używaj do prób przepisów,
  nie jako logo klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor-assets` · danaco-id-0935 · plik `SKILL.md`
