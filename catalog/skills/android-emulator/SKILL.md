---
name: android-emulator
description: "Daje jednorazowy Android 15 (API 35, Google APIs x86_64, bez Sklepu Play) ze strefy środowisk Danaco: urządzenie z czystego wzorca w 12–45 s, telefon 1080×2400 albo tablet 1600×2560, dwa gniazda i kolejka z priorytetami, powłoka roota. Instaluje APK i AAB (bundletool), uruchamia aplikację, robi zrzut ekranu, czyta drzewo interfejsu UIAutomator ze współrzędnymi, steruje dotykiem i klawiszami, czyta logcat i pobiera pliki z urządzenia przed końcem sesji. Używaj zawsze, gdy pada „przetestuj APK bez telefonu”, „zrzut ekranu aplikacji Android”, „sprawdź na tablecie”, „logcat aplikacji”, „test interfejsu Android”, także gdy użytkownik nie wymienia emulatora. Nie zakładaj własnych AVD; podgląd ekranu na żywo to scrcpy, testy UI w plikach YAML maestro, budowa APK flutter i gradle."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0931
  program: android-emulator
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "37.1.11"
  pool: android
  system: "Android 15"
  vm_description: "Emulator Android 15 (API 35, Google APIs, bez Sklepu Play) z powłoką roota, telefon albo tablet: instalacja APK/AAB, uruchomienie aplikacji, zrzuty, dotyk, drzewo interfejsu i logcat."
  wrapper: android-emulator
---

# android-emulator

Emulator działa w strefie środowisk `android` usługi `danaco-vm-broker`: jeden wzorzec AVD
(płaskie obrazy tylko do odczytu, ok. 1 GB) i dwa gniazda. Każde urządzenie startuje zimno z wzorca
na własnych nakładkach i po `stop` znika razem z nimi — czego nie pobierzesz przed końcem, przepada.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `android-emulator <op>` = `danaco-vm android <op>` (nakładka `/danaco-nexus/danaco-programs/bin/android-emulator`) |
| emulator i obraz | 37.1.11, `android-35;google_apis;x86_64` w SDK emulatora `/danaco-nexus/danaco-programs/code/android-emulator/program/sdk`; KVM dostępny |
| wzorzec | pl-PL, Europe/Warsaw, animacje wyłączone, ekran nie gaśnie, instalacja z adb bez Play Protect |
| start | 12–45 s zależnie od obciążenia serwera (10.10.2026: 42 s); wraca po pulpicie, nie po samym `boot_completed` |
| uprawnienia | obraz `userdebug`, `adb root` przy każdym starcie: `shell` działa jako `uid=0(root)`, kontekst `u:r:su:s0` |
| kolejka | produkcja Nexusa > `danaco-official` > przedsionek; `danaco-official` zajmuje najwyżej 2 gniazda strefy, sesja do 4 h (strefa może ją skrócić), bezczynność 30 min (limity roli z `vm-pools.json`) |
| sieć | Wi-Fi `AndroidWifi` łączone przy każdym `start` (od 14.10.2026; wcześniej urządzenie startowało bez sieci): router 10.0.2.2, DNS 10.0.2.3, internet przez kontener; wynik `start` ma pole `siec` (`internet: true`); łącza komórkowego brak; `10.0.2.2` to pętla kontenera, usługi serwera na 127.0.0.1 są poza zasięgiem aplikacji |
| narzędzia w urządzeniu | `curl` 8.23 (statyczny, DoH 1.1.1.1) w `/data/local/tmp/bin`, w PATH `shell` (pole `narzedzia` w `start`); z obrazu: `ping`, `nc`, `traceroute`, `uiautomator dump`, `screencap`, `screenrecord`, Chrome i WebView 124; frida — brak |

APK i AAB budujesz na serwerze z SDK budowy `/danaco-nexus/danaco-programs/code/android/sdk`
(`flutter build apk`, `./gradlew assembleDebug`, skill `adb` dla aapt2, zipalign, apksigner).
SDK emulatora nie służy do budowy, a SDK budowy nie ma emulatora. Nakładka odmawia `-avd`
i `-no-window`: własne AVD to duplikat na dysku, który zgłasza `danaco-vm-check`.

Kiedy co innego: podgląd i nagrywanie ekranu na żywo — `scrcpy` (przez `ADB_SERVER_SOCKET` sesji);
testy interfejsu zapisane w YAML — `maestro`; testy WebDriver — `appium`; zestawy APK z AAB —
`bundletool`; rozbiór cudzego APK — `apktool`; maszyny innych systemów — skill `maszyny-wirtualne`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `start [--profil tablet] [--czekaj S]` | urządzenie z czystego wzorca; czeka w kolejce; JSON z `gniazdo`, `root`, `ekran` |
| `stop` | koniec sesji: urządzenie i dane znikają |
| `stan` | gniazda, sesje, kolejka, wzorzec, port adb gniazda (bez uruchamiania maszyny) |
| `przeslij <katalog>` | pliki do katalogu `wejscie` sesji |
| `instaluj <plik.apk\|plik.aab>` | `adb install -r -t -g`; AAB przez `bundletool build-apks` dla tego urządzenia (klucz debug) |
| `uruchom <pakiet> [aktywność]` | `am start -W` aktywności startowej |
| `ekran plik.png` | zrzut w rozdzielczości profilu |
| `ui` | elementy interfejsu: tekst, opis, id, klasa, `srodek` [x, y] do kliknięcia |
| `dotknij X Y`, `przesun X1 Y1 X2 Y2`, `pisz TEKST`, `klawisz wstecz\|home\|enter` | sterowanie; `pisz` tylko ASCII |
| `logcat [pakiet] [--linie N] [--filtr 'flutter:V *:S']` | dziennik i bufor awarii; `--filtr` przyjmuje tylko znaczniki logcat |
| `shell '<polecenie>'` | powłoka urządzenia jako root, kod wyjścia |
| `pobierz /sdcard/… --do <katalog>` | pliki z `/sdcard/`, `/storage/emulated/0/`, `/data/local/tmp/` |
| `-version`, `-accel-check` | wersja emulatora i dostęp do KVM, bez maszyny |

Nexus: narzędzie `srodowisko` ze `strefa: android`. Admin: `danaco-vm android
wzorzec-zbuduj` (pusta strefa, nowy wzorzec ok. 45 s) i `sumy-wzorca` (SHA-256 wzorca).

## Przepisy

### Wersja, KVM i stan strefy (bez uruchamiania maszyny)

```bash przepis
android-emulator -version | head -n 1
android-emulator -accel-check 2>&1 | grep -o 'KVM.*usable'
# oczekiwane: Android emulator version 37.1.11
# oczekiwane: is installed and usable
```

```bash przepis
android-emulator stan | jq -r '"wzorzec: Android \(.wzorzec.android), emulator \(.wzorzec.emulator), gniazda \(.gniazda)"'
android-emulator stan | jq -r '"sesje: \(.sesje | length), kolejka: \(.kolejka | length)"'
# oczekiwane: wzorzec: Android 15, emulator 37.1.11, gniazda 2
# oczekiwane: sesje:
```

`stan` pokaż przed `start`: pole `sesje` i `kolejka` mówią, czy urządzenie wystartuje od razu.

### Własne AVD jest zablokowane

```bash przepis
android-emulator -avd moj-emulator 2>&1 || echo "kod=$?"
# oczekiwane: emulator uruchamia wylacznie strefa srodowisk
# oczekiwane: kod=2
```

### Test APK: instalacja, start, zrzut, interfejs, logcat

```bash przepis-bez-uruchomienia
# powód: uruchamia maszynę wirtualną strefy android (zakazane w przepisach uruchamianych); sprawdzone ręcznie 10.10.2026
android-emulator start
android-emulator przeslij ./apk                          # katalog z app-release.apk
android-emulator instaluj app-release.apk                # {"zainstalowano": …, "pakiet": "pl.firma.app"}
android-emulator uruchom pl.firma.app
android-emulator ekran ekran.png                         # PNG 1080 x 2400
android-emulator ui | jq -r '.elementy[] | "\(.tekst // .opis) \(.srodek)"'
android-emulator dotknij 540 1600 && android-emulator ekran po-kliknieciu.png
android-emulator logcat pl.firma.app --filtr 'flutter:V *:S'
# opcja-spoza-pomocy: --filtr — usługa strefy, srodowiska/strefa_android.py (_dziennik, znaczniki logcat)
android-emulator stop
```

### Pliki z urządzenia przed końcem sesji

```bash przepis-bez-uruchomienia
# powód: wymaga trwającej sesji maszyny wirtualnej strefy android
android-emulator shell 'screenrecord --time-limit 5 /sdcard/Download/film.mp4'
android-emulator pobierz /sdcard/Download/film.mp4 --do ./wyniki   # → wyniki/sdcard/Download/film.mp4
android-emulator stop
```

`pobierz` odtwarza ścieżkę urządzenia pod katalogiem docelowym (sprawdzone:
`pob/sdcard/Download/w.txt`).

### Tablet i AAB

```bash przepis-bez-uruchomienia
# powód: uruchamia maszynę wirtualną strefy android; AAB podpisuje bundletool kluczem debug usługi
android-emulator start --profil tablet                   # 1600 x 2560, 320 dpi
android-emulator przeslij ./build/app/outputs/bundle/release
android-emulator instaluj app-release.aab                # bundletool build-apks → install-multiple
android-emulator ekran tablet.png
android-emulator stop
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyniki zniknęły | `stop` albo bezczynność kończy sesję | `pobierz … --do` przed `stop` |
| `start` długo czeka | oba gniazda zajęte, produkcja ma pierwszeństwo | `stan`, `--czekaj S` |
| `pisz: od 1 do 500 znaków ASCII` | `input text` nie przyjmuje polskich znaków | tekst z ogonkami w teście aplikacji (Espresso, integration_test) |
| aplikacja nie czyta pliku z `/sdcard` | `shell` działa jako root, plik ma właściciela root | `chmod 644` albo `su shell -c '…'` |
| aplikacja nie łączy się z serwerem testowym | `10.0.2.2` to kontener, nie serwer | usługa dostępna z internetu albo dane w aplikacji |
| funkcje Google Play nie działają | obraz bez Sklepu Play | test na urządzeniu z Play |
| AAB z usługi nie nadaje się do sklepu | podpis kluczem debug | podpis kluczem przesyłania właściciela |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `android-emulator` · danaco-id-0931 · plik `SKILL.md`
