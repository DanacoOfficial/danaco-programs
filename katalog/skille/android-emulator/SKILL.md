---
name: android-emulator
description: "android-emulator — Android 15 (API 35, Google APIs x86_64, bez Sklepu Play) strefy środowisk Danaco: jednorazowe urządzenie z czystego wzorca w ok. 12 s, dwa urządzenia na jednym wzorcu, kolejka z priorytetami (produkcja Nexusa > admin > agent > danaco-server > przedsionek). Profil telefon (1080×2400, 420 dpi) albo tablet (1600×2560, 320 dpi). Instalacja APK i AAB (bundletool), uruchomienie aplikacji, zrzut ekranu, dotyk i przesunięcia, drzewo interfejsu (UIAutomator), logcat z buforem awarii, powłoka urządzenia z uprawnieniami roota (adb root przy każdym starcie sesji), pobranie plików, program z /danaco-nexus/danaco-programs do urządzenia. Użyj, gdy pada „przetestuj APK bez telefonu”, „zrzut ekranu aplikacji Android”, „sprawdź na tablecie”, „logcat aplikacji”, „test interfejsu Android”. Konta serwera: android-emulator / danaco-srodowisko android; Nexus: narzędzie srodowisko (strefa android). Nie zakładaj własnych AVD ani emulatorów obok strefy."
strefa: android
system: "Android 15"
opis_maszyny: "Emulator Android 15 (API 35, Google APIs, bez Sklepu Play) z powłoką roota, telefon albo tablet: instalacja APK/AAB, uruchomienie aplikacji, zrzuty, dotyk, drzewo interfejsu i logcat."
nakladka: android-emulator
license: "Android Emulator – Apache-2.0; obraz systemu Google APIs – Android Software Development Kit License Agreement (Google): wyłącznie do tworzenia i testowania aplikacji na Androida, bez redystrybucji; bundletool – Apache-2.0."
---

# android-emulator — Android 15 strefy środowisk

## 1. Zasada: jeden wzorzec, dwa urządzenia, sesje jednorazowe, kolejka z priorytetami

Emulator działa w **strefie środowisk `android`** usługi `danaco-srodowiska` (konto techniczne,
kontener z bibliotekami systemu; emulator i obraz systemu podpięte tylko do odczytu z
`/danaco-nexus/danaco-programs/kod/android-emulator/program/sdk`). Strefa ma jeden **wzorzec AVD** (płaskie obrazy
dysków, tylko do odczytu, ok. 1 GB) i dwa **gniazda**: każde urządzenie startuje zimno z wzorca na własnych
nakładkach qcow2 (kilkadziesiąt MB) i po `stop` znika razem z nimi. Czego nie pobierzesz przed końcem,
przepada.

- We wzorcu: polski język, strefa Europe/Warsaw, wyłączone animacje (powtarzalne testy UI), ekran nie
  gaśnie, instalacja z adb bez weryfikacji Play Protect.
- **Dwa SDK.** Urządzenia strefy działają z SDK emulatora `/danaco-nexus/danaco-programs/kod/android-emulator/program/sdk`
  (emulator 37.1.11, obraz `android-35;google_apis;x86_64`). APK/AAB budujesz na serwerze z SDK budowy
  `/danaco-nexus/danaco-programs/kod/android/sdk` (`ANDROID_HOME`; build-tools, platforma 36, NDK, CMake 3.22.1 —
  skill `android-sdk`). Nie mieszaj ich: SDK budowy nie ma emulatora ani obrazów, SDK emulatora nie służy
  do budowy.
- **Uprawnienia administratora.** Obraz `google_apis` w wersji `userdebug`; usługa wykonuje `adb root`
  przy każdym starcie sesji (wynik `start` ma pole `"root": true`). `shell` działa jako
  `uid=0(root)` (kontekst `u:r:su:s0`): zapis w `/data`, `/data/local`, `setprop`, `pm grant`,
  `settings put global`. Wszystko znika po `stop`.
- Kolejka: produkcja Nexusa > `admin` > `agent` > danaco-server > przedsionek; `agent`, danaco-server
  i przedsionek zajmują najwyżej jedno urządzenie naraz.
- Zasoby: urządzenie widzi wszystkie wątki serwera i do 8 GB RAM (pamięć zajmowana leniwie); przy
  rywalizacji ustępuje produkcji (niska waga plastra `danaco-srodowiska.slice`).
- Sieć: urządzenie ma internet przez kontener; `10.0.2.2` w Androidzie to pętla zwrotna kontenera, nie
  serwera — usługi serwera na 127.0.0.1 są poza zasięgiem aplikacji.
- **Nie zakładaj własnych AVD ani emulatorów** (każde AVD poza `/danaco/srodowiska` to duplikat na dysku;
  kontrola `danaco-srodowiska-kontrola` je zgłasza). Nakładka `android-emulator` z `-avd` odmawia.

| Zadanie | Narzędzie |
|---|---|
| Instalacja i test APK/AAB, zrzuty, logcat, test UI | **android-emulator** (strefa android) |
| Budowa APK/AAB | na serwerze: `flutter build apk`, `flutter build appbundle`, `./gradlew assembleDebug` |
| Dekompilacja, podpis, wyrównanie | `apktool`, `jadx`, `apksigner` (skill `dekompilacja-android`, `narzedzia-java-android`) |
| Przeróbka programu z `/danaco-nexus/danaco-programs` | tylko w maszynie: `danaco-srodowisko linux przeslij-program …` |

## 2. Polecenia (konta admin i agent)

`android-emulator <op>` to skrót `danaco-srodowisko android <op>`.

| Polecenie | Działanie |
|---|---|
| `android-emulator start [--profil tablet] [--czekaj S]` | urządzenie z czystego wzorca (ok. 12 s); czeka w kolejce |
| `android-emulator stop` | koniec sesji: urządzenie i jego dane znikają |
| `android-emulator stan` | gniazda, sesje, kolejka, wzorzec, port adb gniazda |
| `android-emulator przeslij <katalog>` | pliki (APK, AAB, dane testów) do przesłanych sesji |
| `android-emulator instaluj <plik.apk|plik.aab>` | `adb install -r -t -g`; AAB: `bundletool build-apks` dla tego urządzenia → `install-multiple` |
| `android-emulator uruchom <pakiet> [aktywność]` | aktywność startowa (albo wskazana), `am start -W`, czas startu |
| `android-emulator ekran plik.png` | zrzut ekranu (PNG w rozdzielczości profilu) |
| `android-emulator ui` | elementy interfejsu: tekst, opis, id, klasa, `srodek` [x, y] do kliknięcia |
| `android-emulator dotknij X Y` / `przesun X1 Y1 X2 Y2` / `pisz TEKST` / `klawisz wstecz home enter` | sterowanie (`pisz` — tylko ASCII) |
| `android-emulator logcat [pakiet] [--linie N] [--filtr 'flutter:V *:S']` | dziennik aplikacji i bufor awarii |
| `android-emulator shell '<polecenie>'` | powłoka urządzenia, kod wyjścia; np. `am instrument -w pl.firma.app.test/androidx.test.runner.AndroidJUnitRunner` |
| `android-emulator pobierz /sdcard/Download/plik --do <katalog>` | pliki z `/sdcard/`, `/storage/emulated/0/`, `/data/local/tmp/` |
| `danaco-srodowisko android przeslij-program <kod/program>` | program z `/danaco-nexus/danaco-programs` do `/data/local/tmp/programy/<nazwa>` |
| `danaco-srodowisko android wzorzec-zbuduj` | admin, pusta strefa: nowy wzorzec od zera (ok. 45 s; poprzedni do migawki) |
| `danaco-srodowisko android sumy-wzorca` | admin: SHA-256 plików wzorca (kontrola czystości) |

Nexus: narzędzie `srodowisko` ze `strefa: android` — `start` (`profil`), `przeslij` (ze `sciezki`),
`instaluj`, `uruchom`, `ekran`, `ui`, `sterowanie` (akcje `klik`, `dlugi`, `przesun`, `pisz`,
`klawisz`), `dziennik`, `polecenie` (powłoka urządzenia), `pobierz`, `koniec`. Zasady wspólne wszystkich
maszyn: skill `maszyny-wirtualne`; limity: wykaz maszyny (`maszyna`, strefa `android`).

Podgląd na żywo (admin): `ADB_SERVER_SOCKET=tcp:127.0.0.1:<port_adb> adb devices` (port gniazda 1:
15037, gniazda 2: 15038) — serwer adb sesji, tylko na 127.0.0.1.

## 3. Typowy przebieg (Flutter)

```bash
flutter build apk --release                         # na serwerze, w projekcie
android-emulator start
android-emulator przeslij build/app/outputs/flutter-apk
android-emulator instaluj app-release.apk          # → "pakiet": "pl.firma.app"
android-emulator uruchom pl.firma.app
android-emulator ekran ekran.png
android-emulator ui                                 # współrzędne przycisków
android-emulator dotknij 540 1600 && android-emulator ekran po-kliknieciu.png
android-emulator logcat pl.firma.app --filtr 'flutter:V *:S'
android-emulator stop
```

## 4. Pułapki

- `shell` jako root: pliki utworzone w `/sdcard` albo `/data/local/tmp` mają właściciela `root` — aplikacja
  może ich nie odczytać; nadaj prawa (`chmod 644`, `chown`) albo zapisuj jako użytkownik `shell`
  (`su shell -c '…'`). Gdy `id` nie pokazuje `uid=0`, sesja wystartowała bez roota — zgłoś to administratorowi.

- `start` wraca dopiero po pulpicie (launcher), nie po samym `sys.boot_completed`.
- `pisz` korzysta z `input text`: bez polskich znaków. Tekst z ogonkami wpisz w aplikacji testowej
  (Espresso, integration_test Fluttera) albo przez schowek aplikacji.
- Brak Sklepu Play i logowania kontem Google; usługi Google Play (Mapy, FCM) działają w ograniczonym zakresie.
- AAB podpisuje bundletool kluczem debug usługi — wynik tylko do testów, nie do publikacji.
- Wzorzec zależy od emulatora 37.1.11 i obrazu `android-35;google_apis;x86_64` z SDK emulatora
  (`/danaco-nexus/danaco-programs/kod/android-emulator/program/sdk`); po ich aktualizacji: `wzorzec-zbuduj`.
