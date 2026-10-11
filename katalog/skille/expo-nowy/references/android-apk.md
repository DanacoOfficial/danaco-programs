---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/android-apk.md
temat: "Prebuild Android i budowa APK z pomiarem czasu, rozmiaru, podpis"
---

# Android: prebuild i lokalna budowa APK z pomiarem

## Kiedy czytać ten plik

Gdy budujesz APK, mierzysz czas i rozmiar, podpisujesz wydanie albo Gradle pada (NDK, `gradle.properties`, SDK tylko do odczytu).

Budowa APK to najdroższy krok i **ciężka próba** na serwerze współdzielonym: Gradle, kompilacja C++
(ninja), bundlowanie Hermes. Nie uruchamiaj jej na pierwszym planie ani równolegle z innymi; wymaga
zajęcia miejsca przez `ciezka-proba.sh` (agenci domknięcia katalogu) albo `nice -n 10` z `timeout`
(inne sesje), w tle, z zapisem PID.

## Prebuild: z `app.json` do projektu natywnego

```bash
export __UNSAFE_EXPO_HOME_DIRECTORY="$TMPDIR/expo-dom" EXPO_NO_TELEMETRY=1 CI=1
./node_modules/.bin/expo prebuild --platform android --no-install     # ok. 20 s, tworzy android/
```

Zasady: `android/` jest **wynikiem**, nie źródłem — każda ręczna zmiana zniknie przy `prebuild --clean`.
Konfigurację natywną zmieniasz w `app.json` (`android.package`, `adaptiveIcon`, `permissions`, `plugins`)
albo w wtyczce konfiguracji. Przed pierwszym prebuildem ustaw `android.package` (`pl.danaco.nazwa`); bez
niego dostaniesz `com.anonymous.<slug>`, a po publikacji nie zmienisz go bez utraty aplikacji.
Ostrzeżenie „userInterfaceStyle: Install expo-system-ui” znaczy, że brakuje pakietu
(`npx expo install expo-system-ui`).

## Budowa z pomiarem

```bash
D=/danaco-nexus/danaco-projects/przebudowa-katalogu-programow/docs/wznowienie-2026-10-10
$D/ciezka-proba.sh $SKILL_DIR/scripts/pomiar-apk.sh "$PWD" arm64-v8a > apk.log 2>&1 &   # PID w $!
```

`pomiar-apk.sh` robi prebuild (gdy brak `android/`), dopisuje `ndkVersion` zainstalowanego NDK do
`android/gradle.properties`, buduje `assembleRelease` z `--max-workers=4 --no-daemon` (bez demona Gradle,
który inaczej zostaje w pamięci), jedną architekturę, i wypisuje czas, rozmiar, najcięższe pliki i podpis.
Argument architektury: `arm64-v8a` dla telefonów, `x86_64` dla emulatora.

### Zmierzone na serwerze (aplikacja z szablonu tej paczki: expo-router, 3 trasy)

| Pomiar | Wartość |
|---|---|
| prebuild | ok. 20 s |
| `assembleRelease`, arm64-v8a, **ciepła pamięć Gradle** | **158 s** |
| `assembleRelease`, pierwsza budowa po pobraniu zależności | ok. 6 min (łącznie z prebuildem i konkurencją o rdzenie) |
| rozmiar `app-release.apk` (arm64-v8a) | **39,0 MB** (40 926 328 B) |
| rozbicie po kompresji | biblioteki natywne 20,0 MB, kod dex 13,7 MB, zasoby JS 2,1 MB, reszta 2,7 MB |
| najcięższe pliki | `libreactnative.so` 6,8 MB, `classes.dex` 4,6 MB, `libhermesvm.so` 2,4 MB |
| podpis | `CN=Android Debug` (klucz debug szablonu) |
| szablon pusty (x86_64, wcześniejszy pomiar) | 26 MB |

Dla porównania nie ufaj liczbom z pamięci: „aplikacja Reacta waży 8 MB” dotyczyło dawnych wersji.
Z `expo-router`, `react-native-screens` i Hermes aplikacja arm64 to ok. 39 MB; więcej o rozmiarze niżej.

## Rozmiar: co go tworzy i jak go zmniejszyć

| Dźwignia | Efekt | Uwaga |
|---|---|---|
| jedna architektura (`-PreactNativeArchitectures=arm64-v8a`) | APK 39 MB zamiast kilkudziesięciu MB więcej z czterema | APK uniwersalny dla wszystkich telefonów wymaga czterech |
| AAB zamiast APK do sklepu | Google dostarcza użytkownikowi tylko jego architekturę i język | AAB przez `eas build` lub `./gradlew bundleRelease`, test `bundletool` |
| usunąć niepotrzebne pakiety i moduły natywne | każdy moduł natywny to biblioteka `.so` | po usunięciu `prebuild --clean` |
| zasoby: obrazy WebP lub AVIF zamiast PNG | `assets` | `ssimulacra2` pilnuje jakości (dziedzina `obraz`) |
| minifikacja i skrócenie zasobów (`android.enableMinifyInReleaseBuilds`, `android.enableShrinkResourcesInReleaseBuilds` w pluginie `expo-build-properties`) | dex i zasoby mniejsze o 10–25% | przetestuj aplikację, bo agresywna minifikacja potrafi zepsuć refleksję |

Pomiar „co waży” bez budowy: `python3 -I` na `zipfile` (patrz fragment w `pomiar-apk.sh`) albo
`aapt2 dump badging` (skill `adb`).

## Podpis i wydanie

APK z szablonu jest podpisany kluczem **debug** — działa na telefonie i w emulatorze, ale sklep go
odrzuci. Drogi:

1. **AAB w chmurze Expo**: `eas build -p android` (konto Expo, klucz zarządzany) — program `eas`.
2. **Własny klucz lokalnie**: `keytool -genkeypair` (klucz przesyłania poza repozytorium, w `/etc/danaco/secrets`
   lub pamięci właściciela, nigdy w projekcie), `signingConfigs` w pluginie konfiguracji, kontrola
   `apksigner verify --print-certs plik.apk` i instalacja `adb install`.
3. **PWA zamiast aplikacji natywnej** (gdy aplikacja jest stroną): `bubblewrap`.

Sekrety (hasło klucza) przekazujesz zmienną środowiskową lub plikiem 0600, nie w `app.json`
ani `gradle.properties` w repozytorium.

## Pułapki budowy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to install … ndk;27.1.12297006`, `The SDK directory is not writable` | RN 0.86 wskazuje NDK 27.1, serwer ma 28.2, SDK tylko do odczytu | `ndkVersion=28.2.13676358` w `android/gradle.properties` (skrypt) |
| `Process 'command 'node'' finished with non-zero exit value 1` | uszkodzony `gradle.properties` (linia doklejona bez znaku nowej linii) | każdy wpis w osobnym wierszu |
| budowa trwa ponad 10 min | cztery architektury i zimna pamięć Gradle | jedna architektura; nie czyść `~/.gradle` konta |
| zostaje proces Gradle po budowie | demon | `--no-daemon` (skrypt); własny proces zatrzymuj po PID, nigdy `pkill gradle` |
| w `build-expo-apk.log` same ostrzeżenia `w:` | Kotlin | ignoruj; szukaj `FAILED` i `What went wrong` |
| APK nie instaluje się na telefonie | architektura inna niż urządzenia | `arm64-v8a` dla telefonów, `x86_64` dla emulatora |
| błąd `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | ten sam pakiet z innym kluczem | `adb uninstall pakiet`, instalacja od nowa |

## Szybka kontrola bez budowy natywnej

`./node_modules/.bin/expo export --platform android` (19 s) buduje pakiet JavaScript dla Androida
(Hermes) i wykrywa błędy rozwiązywania modułów, zanim Gradle zajmie kilka minut. Pierwsza linia
obrony przed „6 minut na błąd importu”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/android-apk.md`
