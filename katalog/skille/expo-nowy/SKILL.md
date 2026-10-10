---
name: expo-nowy
description: "Zakłada nową aplikację mobilną Expo SDK 57 (React Native 0.86, TypeScript, obsługa web przez react-native-web) z gotowego szablonu z kompletem zależności, bez sieci, i prowadzi lokalną pracę w projekcie: eksport wersji web, prebuild projektu Android, budowa APK przez Gradle, konfiguracja app.json. Używaj zawsze, gdy zadanie brzmi: napisz aplikację mobilną w React Native, załóż projekt Expo, aplikacja na Androida i iPhone'a z jednego kodu TypeScript, zbuduj wersję web aplikacji Expo, zbuduj APK z projektu Expo lokalnie, także gdy użytkownik nie wymienia Expo. Budowa iOS i wysyłka do sklepów to eas."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1250
  program: expo-nowy
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "Expo SDK 57.0.27"
---

# expo-nowy — nowa aplikacja Expo (React Native)

`expo-nowy <katalog>` kopiuje szablon `blank-typescript` z zainstalowanymi zależnościami, ustawia
nazwę i `slug` z nazwy katalogu (małe litery, `_` i spacje na `-`). Dalej pracujesz poleceniem
`expo` projektu: `./node_modules/.bin/expo …` (w dokumentacji Expo: `npx expo …`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| szablon | `/danaco-nexus/danaco-programs/kod/expo/szablon`: expo 57.0.27, react-native 0.86.3, react 19.2.3, react-native-web 0.21, TypeScript 6 |
| stan Expo | `expo` zapisuje `~/.expo`; dom konta jest tylko do odczytu — ustaw `__UNSAFE_EXPO_HOME_DIRECTORY` na katalog zapisywalny, inaczej `EACCES … mkdir '…/.expo'` |
| Android | SDK z NDK 28.2 (bez 27.1 wymaganego przez RN 0.86) — `scripts/expo-apk.sh` dopisuje `ndkVersion` |
| iOS | nie na tym serwerze — `eas build -p ios` (konto Expo) |
| czas | eksport web ok. 6 s; pierwsza budowa APK release (jedna architektura) ok. 6 min |

## Układ projektu

| Plik | Rola |
|---|---|
| `App.tsx` | pierwszy ekran; tu zaczynasz pisać interfejs (komponenty `View`, `Text`, `Pressable`) |
| `app.json` | nazwa, ikony, ekran startowy, identyfikatory pakietów — źródło dla `prebuild` i `eas` |
| `assets/` | ikony i obraz ekranu startowego wskazane w `app.json` |
| `package.json` | zależności; wersje pakietów Expo muszą pasować do SDK 57 |

Każdą zmianę w kodzie sprawdzaj najszybszą drogą: eksport web i podgląd w przeglądarce, a dopiero
potem kosztowna budowa APK. Kod natywny (moduły w Kotlinie lub Swifcie) wymaga ponownej budowy
aplikacji, zmiany w samym JavaScripcie — nie.

## Kiedy expo-nowy, a kiedy inny program

- **expo-nowy** — nowa aplikacja natywna pisana w React Native i TypeScript, wspólny kod Android, iOS i web.
- **eas** — budowa w chmurze (iOS), wysyłka do sklepów, aktualizacje OTA tego projektu.
- **capacitor** — istniejąca aplikacja web opakowana w WebView.
- **flutter** — aplikacja z interfejsem rysowanym silnikiem Fluttera, język Dart.
- **bubblewrap** — PWA na publicznym HTTPS jako aplikacja Google Play.

## Przepisy

### Nowy projekt i eksport wersji web

```bash przepis
# limit: 240
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1
expo-nowy Sklep_Kawowy
grep -o '"slug": "[^"]*"' Sklep_Kawowy/app.json
cd Sklep_Kawowy && ./node_modules/.bin/expo export --platform web 2>&1 | grep -o 'Exported: dist'
grep -o '<div id="root">' dist/index.html
# oczekiwane: gotowe: Sklep_Kawowy
# oczekiwane: "slug": "sklep-kawowy"
# oczekiwane: Exported: dist
# oczekiwane: <div id="root">
```

`dist/` to statyczna strona (jeden pakiet JS ok. 330 KB) do serwowania przez Caddy. Ostrzeżenie
`Expo supports version "^5.2.0" of sharp-cli` jest nieszkodliwe (`EXPO_IMAGE_UTILS_NO_SHARP=1` je wycisza).

### Konfiguracja projektu (app.json → config publiczny)

```bash przepis
# limit: 180
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1
expo-nowy apka >/dev/null && cd apka
node -e 'const f="app.json",a=require("./"+f); a.expo.name="Apka Danaco"; a.expo.android={...a.expo.android, package:"pl.danaco.apka"}; require("fs").writeFileSync(f, JSON.stringify(a,null,2))'
./node_modules/.bin/expo config --type public --json | node -e 'const c=JSON.parse(require("fs").readFileSync(0)); console.log(c.name, c.android.package, c.sdkVersion)'
# oczekiwane: Apka Danaco pl.danaco.apka 57.0.0
```

Ustal `android.package` (i `ios.bundleIdentifier`) przed pierwszym wydaniem — po publikacji
w sklepie zmiana oznacza nową aplikację. Bez tego pola `prebuild` nadaje `com.anonymous.<slug>`.

### Prebuild: natywny projekt Android

```bash przepis
# limit: 240
export __UNSAFE_EXPO_HOME_DIRECTORY="$PWD/.expo-dom" EXPO_NO_TELEMETRY=1 CI=1
expo-nowy apka >/dev/null && cd apka
./node_modules/.bin/expo prebuild --platform android --no-install 2>&1 | grep -o 'Finished prebuild'
grep -o "applicationId 'com.anonymous.apka'" android/app/build.gradle
test -x android/gradlew && echo "gradlew jest"
# oczekiwane: Finished prebuild
# oczekiwane: applicationId 'com.anonymous.apka'
# oczekiwane: gradlew jest
```

`prebuild` generuje `android/` z `app.json`; każda zmiana konfiguracji natywnej wymaga ponownego
`prebuild --clean` (ręczne zmiany w `android/` zostaną nadpisane — rób je wtyczką konfiguracji).

## Budowa APK lokalnie

```bash
"$SKILL_DIR/scripts/expo-apk.sh" apka arm64-v8a    # telefon; x86_64 dla emulatora
```

Skrypt robi `prebuild` (gdy nie ma `android/`), dopisuje `ndkVersion` zainstalowanego NDK do
`android/gradle.properties` (bez tego Gradle próbuje doinstalować NDK 27.1 i kończy się
`The SDK directory is not writable`), buduje `assembleRelease` z 4 wątkami i wypisuje ścieżkę APK.
Sprawdzone 10.10.2026: `app-release.apk` 26 MB (x86_64), 6 min. Wynik jest podpisany **kluczem
debug** szablonu — do sklepu buduj AAB przez `eas build` albo dodaj własny `signingConfigs`
(klucz `keytool`, kontrola `apksigner verify`, skill `adb`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES: permission denied, mkdir '…/.expo'` | dom konta tylko do odczytu | `__UNSAFE_EXPO_HOME_DIRECTORY` na katalog zapisywalny |
| `Failed to install … ndk;27.1.12297006` | RN 0.86 domyślnie chce NDK 27.1 | `ndkVersion=28.2.13676358` w `android/gradle.properties` (skrypt) |
| `Process 'command 'node'' finished with non-zero exit value 1` przy Gradle | uszkodzony `gradle.properties` (doklejona linia bez znaku nowego wiersza) | każdy wpis w osobnym wierszu |
| `npx expo install pakiet` wisi lub pada | potrzebna sieć do npm | instaluj zależności z dostępem do sieci, wersje zgodne z SDK 57 |
| `istnieje: <katalog>` | `expo-nowy` nie nadpisuje katalogu | nowa nazwa |

## Pliki paczki

- `scripts/expo-apk.sh` — lokalna budowa APK release z projektu Expo ze zmiennymi serwera, NDK
  i limitem wątków; używaj zamiast ręcznego `./gradlew`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `SKILL.md`
