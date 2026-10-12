---
name: adb
description: "Android Debug Bridge 1.0.41 (platform-tools 37.0.1) i narzędzia Android SDK z tej samej instalacji: instalacja APK na telefonie lub emulatorze, logcat, zrzut ekranu, powłoka urządzenia, przekierowanie portów, a bez urządzenia — metadane APK (aapt2), wyrównanie (zipalign, strony 16 KB), podpis i weryfikacja podpisu (apksigner), lista składników SDK (sdkmanager) i emulatorów (avdmanager). Używaj zawsze, gdy zadanie brzmi: zainstaluj APK, pokaż logi aplikacji Android, zrób zrzut ekranu telefonu, podpisz APK, sprawdź podpis albo certyfikat APK, sprawdź APK przed wydaniem w Google Play, jakie wersje SDK są zainstalowane, także gdy użytkownik nie wymienia adb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom. Polecenia urządzenia wymagają telefonu (USB lub adb connect) albo emulatora."
metadata:
  danaco-id: danaco-id-0930
  program: adb
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "1.0.41 (37.0.1)"
---

# adb i narzędzia Android SDK

Jedna instalacja SDK w `/danaco-nexus/danaco-programs/kod/android/sdk` daje kilka poleceń. `adb`
rozmawia z urządzeniem; `aapt2`, `zipalign`, `apksigner`, `sdkmanager`, `avdmanager` (aliasy opisane
w tym skillu) działają na plikach i bez telefonu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| `adb` | 1.0.41, platform-tools 37.0.1; klucze i stan w `$DANACO_KONTO/android/adb-dom` (nakładka) |
| build-tools | 35.0.0 i 36.0.0 (`aapt2`, `zipalign`, `apksigner`, `d8`, `aidl`); nakładki w PATH używają 36.0.0 |
| platformy | `platforms/android-36` (do `aapt2 link -I …/android.jar`), NDK 28.2.13676358, CMake 3.22.1 |
| `sdkmanager` | działa przez katalog cieniowy konta (`$DANACO_KONTO/android-sdk-cien`); instaluje składniki tylko root |
| urządzenia | brak telefonu przy serwerze; `adb devices` zwraca pustą listę — to nie błąd |
| JDK | `apksigner` i `sdkmanager` potrzebują Javy; nakładki ustawiają JDK 21 |

Kiedy co innego: podgląd i nagrywanie ekranu telefonu — `scrcpy`; emulator — `android-emulator`;
AAB i zestawy APK — `bundletool`; rozbiór cudzego APK — `apktool`; podpis aplikacji Apple — `rcodesign`;
klucz podpisu — `keytool`; testy UI — `maestro`.

## Przepisy

### Metadane APK bez urządzenia (aapt2)

```bash przepis
"$SKILL_DIR/scripts/apk-minimalny.sh" app.apk pl.danaco.sklep CAMERA >/dev/null
aapt2 dump badging app.apk | grep -E "^package:|^minSdkVersion|^targetSdkVersion|uses-permission"
aapt2 dump permissions app.apk | tail -1
# oczekiwane: package: name='pl.danaco.sklep' versionCode='7' versionName='1.2'
# oczekiwane: targetSdkVersion:'36'
# oczekiwane: uses-permission: name='android.permission.CAMERA'
```

`dump badging` to najszybsza odpowiedź na pytania „jaki pakiet, jaka wersja, jakie uprawnienia,
jakie architektury (`native-code`)”. Porównanie dwóch wydań:
`diff <(aapt2 dump badging stara.apk) <(aapt2 dump badging nowa.apk)`.

### Wyrównanie i podpis wydania

```bash przepis
"$SKILL_DIR/scripts/apk-minimalny.sh" surowy.apk >/dev/null
zipalign -f -P 16 4 surowy.apk wyrownany.apk && zipalign -c 4 wyrownany.apk && echo "wyrównanie OK"
export HASLO=haslo-proby-123
keytool -genkeypair -keystore wydanie.p12 -alias wydanie -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=Danaco, O=Danaco, C=PL" -storepass:env HASLO 2>/dev/null
apksigner sign --ks wydanie.p12 --ks-key-alias wydanie --ks-pass env:HASLO --out podpisany.apk wyrownany.apk
apksigner verify -v --print-certs podpisany.apk | grep -E 'v2 scheme|v3 scheme \(|certificate DN'
# oczekiwane: wyrównanie OK
# oczekiwane: Verified using v2 scheme (APK Signature Scheme v2): true
# oczekiwane: Signer #1 certificate DN: CN=Danaco, O=Danaco, C=PL
```

Kolejność jest stała: najpierw `zipalign`, potem `apksigner` — zmiana pliku po podpisie unieważnia
podpis (`DOES NOT VERIFY`). Hasło podawaj `env:` albo `file:`; `pass:HASŁO` widać w `ps` i historii.
Schematy dobiera `apksigner` z `minSdkVersion`: minSdk 24 → v2+v3 i plik `.idsig` (v4, nie publikuj
go); minSdk poniżej 24 dodaje v1.

### Kontrola APK przed wydaniem

```bash przepis
"$SKILL_DIR/scripts/apk-minimalny.sh" app.apk pl.danaco.sklep RECORD_AUDIO >/dev/null
if "$SKILL_DIR/scripts/kontrola-apk.sh" app.apk > raport.txt; then echo "bez błędów"; else echo "kod $?"; fi
grep -E 'UWAGA|BŁĄD' raport.txt
# oczekiwane: kod 1
# oczekiwane: UWAGA: uprawnienia wymagające uzasadnienia: RECORD_AUDIO
# oczekiwane: BŁĄD: APK niepodpisany lub podpis niepoprawny
```

Skrypt zgłasza: `application-debuggable`, uprawnienia wymagające deklaracji w Google Play, schematy
podpisu, DN i SHA-256 certyfikatu, podpis kluczem debug, wyrównanie 4 B i 16 KB oraz segmenty
`LOAD` bibliotek `.so` arm64 i x86_64 (wymóg stron 16 KB dla aplikacji z kodem natywnym).

### Stan SDK i demon adb

```bash przepis
adb version | head -1
adb devices | head -1
adb kill-server
sdkmanager --list_installed 2>/dev/null | grep -oE 'ndk/[0-9.]+|platforms/android-[0-9]+' | sort -u
# oczekiwane: Android Debug Bridge version 1.0.41
# oczekiwane: List of devices attached
# oczekiwane: ndk/28.2.13676358
# oczekiwane: platforms/android-36
```

Nakładka `bin/adb` zatrzymuje demona (port 5037) po poleceniu, jeśli to właśnie to wywołanie go uruchomiło;
demon zostaje przy `connect`, `pair`, `forward`, `reverse`, `start-server`, `mdns`, `tcpip` i z `ADB_ZOSTAW_DEMONA=1` —
w takim razie po pracy `adb kill-server`, żeby nie blokował innych sesji. `sdkmanager` wypisuje ostrzeżenia Javy o preferencjach i propozycję
aktualizacji Android CLI — ignoruj je.

## Praca z urządzeniem

```bash przepis-bez-uruchomienia
# powód: wymaga telefonu przy serwerze (USB) albo w sieci (adb connect) lub działającego emulatora
adb connect 192.168.1.50:5555
adb -s 192.168.1.50:5555 install -r app-release.apk
adb -s 192.168.1.50:5555 logcat --pid="$(adb -s 192.168.1.50:5555 shell pidof -s pl.firma.app)" '*:E'
```

| Zadanie | Polecenie |
|---|---|
| aktualizacja z zachowaniem danych | `adb install -r app.apk` |
| dane aplikacji do zera | `adb shell pm clear PAKIET` |
| ślad awarii natywnej | `adb logcat -b crash` |
| uruchomienie aplikacji | `adb shell monkey -p PAKIET -c android.intent.category.LAUNCHER 1` |
| zrzut ekranu | `adb exec-out screencap -p > ekran.png` |
| przyznane uprawnienia | `adb shell dumpsys package PAKIET \| grep granted=true` |
| serwer deweloperski na telefonie | `adb reverse tcp:8081 tcp:8081` |

Błędy instalacji: `INSTALL_FAILED_UPDATE_INCOMPATIBLE` — inny klucz niż wersja zainstalowana
(odinstaluj albo podpisz tym samym kluczem); `INSTALL_FAILED_VERSION_DOWNGRADE` — niższy `versionCode`;
`INSTALL_PARSE_FAILED_NO_CERTIFICATES` — APK niepodpisany; `INSTALL_FAILED_NO_MATCHING_ABIS` — brak
biblioteki `.so` dla architektury telefonu. Telefon trzeba autoryzować osobno dla każdego konta
serwera (klucze w katalogu konta).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DOES NOT VERIFY` | APK zmieniony po podpisie albo niepodpisany | `zipalign` przed `apksigner`, ponowny podpis |
| Play: „does not support 16 KB” | biblioteki `.so` z wyrównaniem 4 KB | NDK r28+ (jest na serwerze), `zipalign -P 16` |
| `adb devices` pusta lista | brak telefonu lub emulatora | podłącz urządzenie albo `android-emulator` |
| `sdkmanager --install` odmawia zapisu | SDK w programach tylko do odczytu | składnik instaluje root przy instalacji programu |
| podpis kluczem debug w wydaniu | Gradle `assembleDebug` | `assembleRelease` z własnym kluczem; skrypt kontroli to wykrywa |

Klucz podpisujący to tożsamość aplikacji: utrata klucza uniemożliwia aktualizację (poza Play App
Signing, gdzie traci się tylko klucz przesyłania). Ważność klucza co najmniej 25 lat (`-validity 10000`).

## Pliki paczki

- `scripts/kontrola-apk.sh` — kontrola APK przed wydaniem (kod 0 bez błędów, 1 przy błędach); uruchamiaj
  przed każdą wysyłką do sklepu albo klientowi.
- `scripts/apk-minimalny.sh` — niepodpisany APK z samego manifestu; użyj do prób podpisu i kontroli,
  gdy nie masz zbudowanej aplikacji.
- `references/wydanie-i-rozmiar.md` — gdy przygotowujesz APK do sklepu lub klienta: schemat podpisu, biblioteki natywne 16 KB, APK czy AAB, odcisk certyfikatu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `adb` · danaco-id-0930 · plik `SKILL.md`
