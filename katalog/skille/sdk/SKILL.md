---
name: sdk
description: "Android SDK — build-tools (aapt2, d8, apksigner, zipalign, aidl), platform-tools (adb, fastboot) i cmdline-tools. Sięgaj po ten skill zawsze, gdy trzeba zdiagnozować/zainstalować APK na urządzeniu Android (`adb`), podpisać albo zweryfikować podpis APK (`apksigner`), sprawdzić wyrównanie/metadane APK (`zipalign`, `aapt2 dump badging`), ocenić APK przed wydaniem (podpis, uprawnienia, strony 16 KB), albo gdy zadanie dotyczy budowy/dystrybucji aplikacji Android Danaco (np. `nexus-android.apk`). NIE uruchamiaj `sdkmanager` na tym serwerze — jest przestarzały i przy pierwszym wywołaniu automatycznie pobiera z sieci NOWE narzędzie „Android CLI” z własnym JRE (ok. 250 MB do `~/.android/`), czego nie da się uniknąć samą flagą; sprawdzaj zainstalowane pakiety bezpośrednio przez `ls` w katalogach SDK zamiast przez `sdkmanager --list_installed`."
---

# sdk — Android SDK: kontrola, podpis i wydanie APK

Android SDK w `/danaco-nexus/danaco-programs/kod/android/sdk`: platform-tools (`adb` 1.0.41/37.0.1, `fastboot`
37.0.1), build-tools 35.0.0 i 36.0.0 (`aapt2`, `apksigner`, `zipalign`, `d8`, `aidl`),
platforms/android-36, cmdline-tools. Obok: `bundletool` 1.18.3 (AAB), `keytool` z JDK 21.
Sprawdzone 02.10.2026 na danaco-nexus na dwóch prawdziwych APK (MeshCentral agent 9,2 MB, szablon
Godot 105 MB z bibliotekami natywnymi).

```bash
B=/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0
export JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21        # apksigner (Java) tego wymaga
export ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk     # dla Gradle/Flutter
```
`adb`, `fastboot`, `aapt2`, `apksigner`, `zipalign`, `bundletool` mają nakładki w PATH; `d8`, `aidl`
— przez `$B/`. **Nie uruchamiaj `sdkmanager`** (pobiera ok. 250 MB do `~/.android`); stan SDK:
`ls $ANDROID_HOME/build-tools $ANDROID_HOME/platforms`.

## 1. Wiedza: co decyduje o jakości wydania APK

**Podpis — schematy według minSdk:**

| Schemat | Od Androida | Kiedy potrzebny |
|---|---|---|
| v1 (JAR) | wszystkie | tylko gdy `minSdkVersion` < 24 |
| v2 (cały plik) | 7.0 (API 24) | zawsze |
| v3 (z rotacją klucza) | 9 (API 28) | domyślnie włączany; umożliwia zmianę klucza w przyszłości |
| v4 (`.idsig` obok APK) | 11 (API 30) | instalacja przyrostowa `adb install --incremental` |

`apksigner sign` sam dobiera schematy z `minSdkVersion` w manifeście — sprawdzone: APK z
minSdk 23 → v1+v2+v3, APK z minSdk 24 → v2+v3 (bez v1) + plik `.idsig`.

**Klucz podpisujący to tożsamość aplikacji.** Aktualizacja zainstalowanej aplikacji musi być
podpisana tym samym kluczem (albo kluczem po rotacji v3). Utrata klucza = nowa aplikacja pod nową
nazwą pakietu. Google Play: klucz aplikacji trzyma Google (Play App Signing), deweloper podpisuje
**kluczem przesyłania** (upload key) — jego utratę można zgłosić i wymienić. Klucz: RSA ≥ 2048
(lepiej 4096), ważność ≥ 25 lat, magazyn z hasłem w pliku 600, kopia w dwóch miejscach. Podpis
kluczem debug (`CN=Android Debug`) nie nadaje się do wydania.

**Strony 16 KB.** Google Play wymaga, by aplikacje z kodem natywnym (`lib/*/*.so`) celujące w
Android 15+ działały na urządzeniach ze stronami 16 KB: segmenty `LOAD` bibliotek wyrównane do
≥ 0x4000 i biblioteki nieskompresowane wyrównane w archiwum (`zipalign -P 16`). Sprawdzone na
szablonie Godot 4.7.2: segmenty `0x4000`, `zipalign -c -P 16 4` — OK. Starsze NDK (< r28) budują
z wyrównaniem 4 KB — taka aplikacja przejdzie instalację, ale Play ją odrzuci.

**Wymagania Google Play zmieniają się co roku** (minimalny `targetSdkVersion` dla nowych aplikacji
i aktualizacji, format AAB zamiast APK dla nowych aplikacji, deklaracje uprawnień) — przed wydaniem
sprawdź aktualne wymagania w Play Console; skrypt kontroli pokazuje `targetSdkVersion`, porównaj go
z wymaganiem.

**Uprawnienia.** Uprawnienia niebezpieczne (lokalizacja, kamera, mikrofon, SMS, kontakty, zdjęcia)
wymagają uzasadnienia w Play i zapytania użytkownika w czasie działania; `QUERY_ALL_PACKAGES`,
`MANAGE_EXTERNAL_STORAGE`, `REQUEST_INSTALL_PACKAGES` — formularza deklaracji. Każde zbędne
uprawnienie to ryzyko odrzucenia i gorsza ocena prywatności.

## 2. Przepis główny — kontrola APK przed wydaniem

```bash
/danaco-nexus/danaco-programs/katalog/skille/sdk/references/kontrola_apk.sh aplikacja.apk; echo $?
```
Skrypt wypisuje pakiet, wersje, minSdk/targetSdk, architektury; zgłasza `application-debuggable`,
uprawnienia wymagające uzasadnienia, schematy podpisu, DN i SHA-256 certyfikatu, podpis debug,
`zipalign` 4 B i 16 KB, wyrównanie segmentów ELF bibliotek arm64/x86_64 i pięć największych plików.
Kod 0 — bez błędów, 1 — błędy. Wyniki sprawdzone:

```
### MeshCentral agent (kod 0)
  minSdkVersion:'23'  targetSdkVersion:'34'
UWAGA: uprawnienia wymagajace uzasadnienia: CAMERA POST_NOTIFICATIONS READ_MEDIA_IMAGES READ_MEDIA_VIDEO
  podpis: v1 v2
  zipalign 4 B: OK
  najwieksze pliki (po rozpakowaniu): 8.5 MB classes3.dex, 8.3 MB classes.dex …
### szablon Godot (kod 1)
  native-code: 'arm64-v8a' 'armeabi-v7a' 'x86' 'x86_64'
BLAD: APK niepodpisany lub podpis niepoprawny: DOES NOT VERIFY
  zipalign 16 KB: OK
  najwieksze pliki: 80.4 MB lib/x86/libgodot_android.so … 67.8 MB lib/arm64-v8a/…
```
Wnioski z drugiego: APK z czterema architekturami waży 105 MB, z czego ponad 290 MB bibliotek po
rozpakowaniu — do sklepu buduj AAB (Play dostarczy każdemu urządzeniu jedną architekturę) albo osobne
APK na ABI; `x86`/`x86_64` są potrzebne tylko emulatorom i Chromebookom.

## 3. Podpisywanie

```bash
keytool -genkeypair -keystore wydanie.jks -alias wydanie -keyalg RSA -keysize 4096 -validity 10000 \
  -dname "CN=Firma, O=Firma, C=PL"                     # hasła w monicie, nie w poleceniu
zipalign -f -P 16 4 niepodpisany.apk wyrownany.apk     # NAJPIERW wyrównanie (po podpisie zmiana unieważnia podpis)
apksigner sign --ks wydanie.jks --ks-key-alias wydanie --ks-pass file:"$HASLO_PLIK" \
  --out podpisany.apk wyrownany.apk
apksigner verify -v --print-certs podpisany.apk        # schematy + odcisk SHA-256
```
Sprawdzone: podpis 105 MB APK 1,7 s; powstaje też `podpisany.apk.idsig` (v4) — publikuj tylko
`.apk`. Hasło: `--ks-pass file:PLIK` lub `env:ZMIENNA`; `pass:HASŁO` widać w `ps` i historii.
Odcisk SHA-256 certyfikatu (`apksigner verify --print-certs` albo `keytool -list -v`) wpisuje się
w Firebase, Google Sign-In, Digital Asset Links (`assetlinks.json` dla App Links).

AAB do Google Play podpisuje się `jarsigner` kluczem przesyłania (zwykle robi to Gradle:
`signingConfigs`), a z AAB powstają APK do testów: `bundletool build-apks --bundle app.aab
--output app.apks --ks … --mode universal`.

## 4. Urządzenie: adb

Na serwerze nie ma podłączonego urządzenia (`adb devices` → pusta lista); emulator — skill
`android-emulator`. Polecenia do pracy z telefonem klienta (przez USB lub `adb connect IP:5555`):

| Zadanie | Polecenie |
|---|---|
| instalacja / aktualizacja z zachowaniem danych | `adb install -r app.apk` |
| instalacja przyrostowa dużego APK (v4) | `adb install --incremental app.apk` |
| dane aplikacji do zera | `adb shell pm clear PAKIET` |
| awaria — tylko błędy aplikacji | `adb logcat --pid=$(adb shell pidof -s PAKIET) *:E` |
| ślad awarii natywnej | `adb logcat -b crash` |
| uruchomienie | `adb shell monkey -p PAKIET -c android.intent.category.LAUNCHER 1` |
| zrzut ekranu | `adb exec-out screencap -p > ekran.png` |
| uprawnienia przyznane | `adb shell dumpsys package PAKIET \| grep granted=true` |
| zużycie pamięci | `adb shell dumpsys meminfo PAKIET` |

Typowe błędy instalacji: `INSTALL_FAILED_UPDATE_INCOMPATIBLE` (inny klucz niż zainstalowana wersja
— odinstaluj albo podpisz tym samym), `INSTALL_FAILED_VERSION_DOWNGRADE` (niższy `versionCode`; `-d`
tylko dla debug), `INSTALL_PARSE_FAILED_NO_CERTIFICATES` (niepodpisany), `INSTALL_FAILED_NO_MATCHING_ABIS`
(brak biblioteki dla architektury telefonu).

`fastboot` (bootloader): `devices`, `getvar all` są bezpieczne; `flash`, `erase`, `flashing unlock`,
`-w` zmieniają lub wymazują telefon — tylko na wyraźne polecenie właściciela urządzenia.

## 5. Inne narzędzia build-tools

- `aapt2 dump badging app.apk` — metadane; `aapt2 dump permissions`, `aapt2 dump resources`.
- `d8 --release --min-api 24 --output out/ klasy.jar` — bajtkod Java → DEX.
- `zipalign -c -v 4 app.apk` — szczegółowy wykaz wyrównania wpisów.
- Porównanie dwóch wersji: `diff <(aapt2 dump badging stara.apk) <(aapt2 dump badging nowa.apk)`
  i `diff <(unzip -l stara.apk | sort -k4) <(unzip -l nowa.apk | sort -k4)` — nowe uprawnienia,
  zmiana minSdk, przyrost rozmiaru.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DOES NOT VERIFY` | APK niepodpisany albo zmieniony po podpisie | `zipalign` przed `apksigner`, ponowny podpis |
| `apksigner`: brak Javy / zła wersja | `JAVA_HOME` | `JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21` |
| Play: „does not support 16 KB” | `.so` z wyrównaniem 4 KB | NDK r28+ lub flaga linkera `-Wl,-z,max-page-size=16384`; `zipalign -P 16` |
| v1 brakuje, a aplikacja ma działać na Androidzie 6 | minSdk ≥ 24 w manifeście | obniż minSdk albo `--v1-signing-enabled true` |
| pobranie 250 MB do `~/.android` | uruchomiono `sdkmanager` | `ls` katalogów SDK |
| ostrzeżenie o haśle w historii | `--ks-pass pass:` | `file:` lub `env:` |

## 7. Łączenie z innymi programami

- `flutter`, `gradle`, `tauri`, `godot` — budowa APK/AAB (używają tego SDK przez `ANDROID_HOME`).
- `android-emulator` — uruchomienie aplikacji bez telefonu (wymaga KVM).
- `dekompilacja-android` (apktool, jadx) — analiza cudzego APK; `fastlane` — wydanie do Play.
- `rcodesign` — odpowiednik dla aplikacji Apple.

Licencja: Android SDK — Android Software Development Kit License Agreement (Google), bezpłatne
użycie do tworzenia aplikacji; bundletool — Apache-2.0; JDK — GPL-2.0 z wyjątkiem Classpath.
