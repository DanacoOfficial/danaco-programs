---
name: flutter
description: "Tworzy, sprawdza i buduje aplikacje Flutter 3.47.5 (Dart 3.13.4) na Androida i web z jednego kodu Dart: nowy projekt bez sieci, flutter analyze, testy widżetów i golden, pokrycie lcov, budowa web (JavaScript lub Wasm, --base-href) z oceną realnej wagi pobierania, APK i AAB z podpisem kluczem przesyłania, flutter doctor. Używaj zawsze, gdy zadanie brzmi: napisz aplikację mobilną w Flutterze, zbuduj wersję web aplikacji Flutter, uruchom testy Fluttera, sprawdź jakość kodu Dart w projekcie Flutter, zbuduj APK lub AAB z projektu Flutter, podpisz wydanie Androida, ile waży aplikacja Flutter web, także gdy użytkownik nie wymienia Fluttera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0940
  program: flutter
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.47.5"
---

# flutter — aplikacje Android i web z jednego kodu Dart

Flutter rysuje cały interfejs własnym silnikiem (CanvasKit, Skwasm, Impeller), więc aplikacja wygląda
tak samo na każdej platformie. Ceną jest waga i start wersji web: przeglądarka pobiera silnik
graficzny, a treść nie jest zwykłym HTML (słabe SEO, czytniki ekranu tylko przez warstwę semantyczną).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flutter` → nakładka na SDK `/danaco-nexus/danaco-programs/kod/flutter` (stable 3.47.5, Dart 3.13.4) |
| Android | SDK `kod/android/sdk` (build-tools 35/36, android-36, NDK 28.2), JDK 21 |
| zapis | SDK tylko do odczytu; nakładka zakłada warstwę zapisu konta (szczegóły w `references/android-wydanie.md`) |
| pamięć pub | `PUB_CACHE=/danaco-nexus/danaco-cache/pub` — szablon `flutter create` działa z `--offline` |
| czasy (serwer pod obciążeniem) | `create` 4 s, `analyze` 30 s, `test` 23 s, `build web` 55 s |
| urządzenia | brak; `flutter run` tylko jako `-d web-server` |

Ciężkie operacje uruchamiaj z `nice -n 10` i `timeout`, jedna naraz. Dodaj `--no-version-check`,
żeby Flutter nie sprawdzał aktualizacji w sieci przy każdym poleceniu.

## Kiedy flutter, a kiedy inny program

| Potrzeba | Wybór |
|---|---|
| jedna aplikacja interaktywna na Androida i web (panel klienta, aplikacja terenowa) | **flutter** |
| nowa aplikacja w React Native i TypeScript, iOS przez chmurę | `expo-nowy`, `eas` |
| istniejąca strona web jako aplikacja Android | `capacitor` |
| strona treściowa lub sklep (SEO, szybki pierwszy ekran) | `hugo`, `zola`, `vite` |
| sam Dart bez interfejsu (skrypt, narzędzie wiersza poleceń) | `dart` |
| kontrola i podpis gotowego APK | `adb` (aapt2, apksigner) |

## Przepisy

### Nowy projekt i analiza statyczna

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web,android --org pl.danaco sklep_app >/dev/null
cd sklep_app
grep -o 'applicationId = "pl.danaco.sklep_app"' android/app/build.gradle.kts
nice -n 10 flutter --no-version-check analyze 2>&1 | grep -o 'No issues found!'
# oczekiwane: applicationId = "pl.danaco.sklep_app"
# oczekiwane: No issues found!
```

`--org` ustala identyfikator pakietu; po publikacji w sklepie zmiany nie ma. `--offline` bierze
pakiety z pamięci pub serwera — nowe zależności z pub.dev wymagają sieci. Platformę do istniejącego
projektu dodaje `flutter create --platforms=web .` (nie nadpisuje `lib/`).

### Bramka jakości: uwagi `info` a ostrzeżenia

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web --empty proj >/dev/null && cd proj
printf "import 'dart:math';\nvoid f() { print('x'); }\n" > lib/pomoc.dart
# opcja-spoza-pomocy: --no-fatal-infos — flutter analyze --help: --[no-]fatal-infos
# opcja-spoza-pomocy: --no-fatal-warnings — flutter analyze --help: --[no-]fatal-warnings
if flutter --no-version-check analyze > a.txt 2>&1; then echo "kod 0"; else echo "kod $?"; fi
grep -oE "warning • Unused import|info • Don't invoke 'print'" a.txt | sort -u
flutter --no-version-check analyze --no-fatal-infos --no-fatal-warnings >/dev/null 2>&1 && echo "bez fatalnych: kod 0"
# oczekiwane: kod 1
# oczekiwane: warning • Unused import
# oczekiwane: info • Don't invoke 'print'
# oczekiwane: bez fatalnych: kod 0
```

Warunek oddania kodu: błędy i ostrzeżenia = 0 (`flutter analyze --no-fatal-infos` z kodem 0).
Uwagi `info` poprawiaj albo wyłączaj świadomie w `analysis_options.yaml`, nie masowo. Formatowanie:
`dart format --output=none --set-exit-if-changed .`; poprawki automatyczne: `dart fix --apply`.

### Testy widżetów z pokryciem

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web testy_app >/dev/null && cd testy_app
nice -n 10 flutter --no-version-check test --coverage 2>&1 | grep -o 'All tests passed!'
awk -F: '/^LF/{lf+=$2}/^LH/{lh+=$2}END{printf "pokrycie linii: %.0f%%\n",100*lh/lf}' coverage/lcov.info
# oczekiwane: All tests passed!
# oczekiwane: pokrycie linii:
```

| Test | Do czego | Uwaga |
|---|---|---|
| jednostkowy (`test()`) | logika bez UI: wyliczenia, walidacja | najszybszy, najwięcej |
| widżetu (`testWidgets`) | ekran: klik → zmiana stanu | `tester.pump()` po akcji |
| golden (`matchesGoldenFile`) | wygląd piksel w piksel | pierwszy raz `--update-goldens`; tekst rysuje czcionka zastępcza (prostokąty) |
| integracyjny (`integration_test/`) | cała aplikacja na urządzeniu | wymaga urządzenia lub emulatora — na serwerze niedostępny |

Próg dla kodu klienta: logika biznesowa co najmniej 80% linii, każdy ekran co najmniej jeden test widżetu.

### Budowa web pod podkatalog

```bash przepis
# limit: 600
# opcja-spoza-pomocy: --no-version-check — opcja globalna flutter (flutter -h -v), sprawdzona 10.10.2026
nice -n 10 flutter --no-version-check create --offline --platforms=web web_app >/dev/null && cd web_app
nice -n 10 flutter --no-version-check build web --release --base-href /aplikacja/ 2>&1 | grep -o 'Built build/web'
grep -o '<base href="/aplikacja/"' build/web/index.html
gzip -9c build/web/main.dart.js | wc -c | awk '{printf "main.dart.js po gzip: %.1f MB\n", $1/1048576}'
# oczekiwane: Built build/web
# oczekiwane: <base href="/aplikacja/"
# oczekiwane: main.dart.js po gzip:
```

`--base-href` jest obowiązkowe, gdy aplikacja nie stoi w katalogu głównym domeny — bez niego biała
strona i błędy 404 zasobów. `--wasm` buduje wersję WebAssembly z powrotem do JS w starszych
przeglądarkach.

## Waga wersji web

`build/web` zajmuje około 40 MB, ale przeglądarka pobiera jeden wariant silnika. Zmierzone po gzip -9:
`main.dart.js` 0,56 MB, `canvaskit/canvaskit.wasm` 2,9 MB, `canvaskit/chromium/canvaskit.wasm` 2,1 MB,
`main.dart.wasm` 0,56 MB, `skwasm.wasm` 1,5 MB — realnie 2,1–3,5 MB przy pierwszym wejściu. Serwer WWW
musi kompresować `.wasm` i `.js` (Caddy: `encode zstd gzip`), inaczej pierwsze wejście jest 2–3 razy
cięższe. Po budowie zrób zrzut ekranu w przeglądarce bez okna (`chrome`, `playwright`) — sama udana
kompilacja nie dowodzi, że ekran się rysuje.

## Tryb deweloperski w przeglądarce

```bash
CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome flutter run -d web-server --web-port 13010 --web-hostname 127.0.0.1
```

`web-server` nie potrzebuje okna; port wybierz z przydzielonego zakresu i po pracy zatrzymaj proces.
`flutter doctor` pokazuje Chrome tylko z `CHROME_EXECUTABLE`; ostrzeżenie o ścieżce
`/danaco-nexus/danaco-programs/bin/flutter` wynika z dowiązań i jest nieszkodliwe.

## Android

`flutter build apk --release` i `flutter build appbundle --release` działają (szablon: 44 MB APK,
pierwsza budowa konta ok. 67 s). Szablon podpisuje wydanie kluczem debug — przed oddaniem przeczytaj
`references/android-wydanie.md` (klucz przesyłania, `key.properties`, kontrola `apksigner`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `flutter analyze` kod 1 przy samych `info` | każda uwaga jest domyślnie fatalna | `--no-fatal-infos` w bramce |
| golden pada przy pierwszym uruchomieniu | brak wzorca | `flutter test --update-goldens`, wzorzec do repozytorium |
| biała strona po wdrożeniu web | brak `--base-href` przy podkatalogu | `--base-href /ścieżka/` |
| `Cannot find Chrome executable at google-chrome` | inna nazwa przeglądarki | `CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome` |
| `pub get` przy `create` wisi | brak sieci, pakiet spoza pamięci | `--offline` albo zależności z dostępem do sieci |
| błędy Gradle, NDK, uprawnień przy APK | zapis w SDK, pamięć Gradle | `references/android-wydanie.md` |

## Pliki paczki

- `references/android-wydanie.md` — czytaj przed budową APK lub AAB, przy błędach Gradle i przed
  oddaniem wydania (podpis kluczem przesyłania, pamięć Gradle, warstwa zapisu SDK).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `SKILL.md`
