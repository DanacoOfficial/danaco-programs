---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: testy widżetów, złote zrzuty, analiza, budowa Androida i web"
---

# Diagnoza

## Kiedy czytać ten plik

Gdy `flutter` zgłasza błąd albo wynik jest dziwny. Najpierw znajdź objaw w tabeli, potem naprawa.
Zasady sprzętowe serwera (warstwa zapisu SDK, pamięć Gradle) są w `android-wydanie.md`.

## Testy i zrzuty

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Illegal character '243'` | polska litera w identyfikatorze Dart | nazwa ASCII |
| `A RenderFlex overflowed by N pixels` w teście | prawdziwe przepełnienie (przy załadowanym kroju) | układ wąski/pionowy, `Wrap`, `FittedBox` |
| ten sam błąd tylko przy testach, nie na telefonie | krój niezaładowany (prostokąty szersze od liter) | `flutter_test_config.dart` |
| zrzut ma prostokąty zamiast tekstu | j.w. | j.w. |
| `Test failed … masterImage.png` | zmiana wyglądu lub brak wzorca | obejrzyj `*_testImage.png`, `*_isolatedDiff.png` w `test/failures/`; odśwież świadomie |
| wzorce lądują w katalogu projektu zamiast `test/zlote` | ścieżka `'../zlote/…'` liczona od pliku testu | `'zlote/…'` |
| `pumpAndSettle timed out` | animacja nieskończona | `pump(const Duration(milliseconds: 100))` |
| `meetsGuideline` pada bez widocznej przyczyny | brak `ensureSemantics()` | uchwyt na czas testu, `dispose()` na końcu |
| `Unable to load asset: assets/kroje/…` | brak wpisu w `pubspec.yaml` lub inny katalog roboczy | wpis `fonts:` i `flutter pub get`; test uruchamiaj z katalogu projektu |

## Analiza i pakiety

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `flutter analyze` kod 1 przy samych `info` | każda uwaga fatalna | `--no-fatal-infos` |
| `pub get` wisi lub `Failed host lookup` | brak sieci, pakiet spoza pamięci | `--offline`; zależność z dostępem do sieci |
| `dart pub get` w projekcie Flutter: brak SDK | projekt zależy od `flutter` | `flutter pub get` |
| `Because … depends on … which doesn't exist` | wersji nie ma w pamięci pub | wersja z pamięci (`ls /danaco-nexus/danaco-cache/packages/pub/hosted/pub.dev`) |
| `Permission denied` w `~/.dart*` | nakładka nie użyta | wołaj `flutter` z `bin` (PATH) |

## Budowa Androida

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `The settings are not yet available for build` | wołasz `kod/flutter/bin/flutter` wprost | polecenie `flutter` z `bin` |
| `bwrap niedostepny` na stderr | piaskownica Nexusa nie podpięła warstwy | dalej według `android-wydanie.md` |
| `--analyze-size` zgłasza brak `--target-platform` | Android wymaga jawnej platformy | `--target-platform android-arm64` |
| APK ma 44 MB | trzy architektury w jednym pliku | `--split-per-abi` albo AAB |
| Google Play odrzuca plik | podpis kluczem debug | `android-wydanie.md` |
| aktualizacja nie instaluje się na telefonie | inny klucz lub nierosnący `versionCode` | ten sam klucz, wyższy numer po `+` w `version:` |

## Web

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| biała strona w podkatalogu | brak `--base-href` | `--base-href /ścieżka/` |
| `Cannot find Chrome executable` | inna nazwa | `CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome` |
| pierwsze wejście 6–9 MB | serwer nie kompresuje `.wasm` i `.js` | Caddy `encode zstd gzip` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/diagnoza.md`
