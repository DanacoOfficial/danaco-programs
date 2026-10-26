---
skill: adb
danaco-id: danaco-id-0930
program: adb
plik: references/wydanie-i-rozmiar.md
temat: "Schematy podpisu, strony 16 KB, wybór APK lub AAB, odcisk certyfikatu i wymagania sklepu"
---

# Wydanie APK — schematy podpisu, strony 16 KB, rozmiar, odcisk certyfikatu

Kiedy czytać ten plik: gdy przygotowujesz APK do sklepu lub klienta i potrzebujesz zasad doboru schematu podpisu, wymagań dla bibliotek natywnych, decyzji APK czy AAB albo zastosowań odcisku certyfikatu.

## Schematy podpisu według minSdk (sprawdzone 02.10.2026)

| Schemat | Od Androida | Kiedy potrzebny |
|---|---|---|
| v1 (JAR) | wszystkie | tylko gdy `minSdkVersion` < 24 |
| v2 (cały plik) | 7.0 (API 24) | zawsze |
| v3 (z rotacją klucza) | 9 (API 28) | domyślnie włączany; pozwala zmienić klucz w przyszłości |
| v4 (`.idsig` obok APK) | 11 (API 30) | instalacja przyrostowa `adb install --incremental` |

`apksigner sign` dobiera schematy z `minSdkVersion` w manifeście: APK z minSdk 23 dostało v1+v2+v3,
APK z minSdk 24 — v2+v3 oraz plik `.idsig`. Publikuj tylko `.apk`. Podpisanie APK 105 MB trwało 1,7 s.
Gdy aplikacja ma działać na Androidzie 6, a manifest ma minSdk ≥ 24, obniż minSdk albo użyj
`--v1-signing-enabled true`.

## Klucz i odcisk certyfikatu

- Klucz podpisujący jest tożsamością aplikacji: aktualizacja musi być podpisana tym samym kluczem
  (albo kluczem po rotacji v3). Przy utracie klucza powstaje nowa aplikacja pod nową nazwą pakietu.
- W Google Play klucz aplikacji trzyma Google (Play App Signing), deweloper podpisuje kluczem
  przesyłania, który można zgłosić do wymiany.
- Zalecenia: RSA co najmniej 2048 (lepiej 4096), ważność co najmniej 25 lat, magazyn z hasłem w pliku
  o prawach 600, kopia w dwóch miejscach zatwierdzonych przez właściciela. Podpis kluczem debug
  (`CN=Android Debug`) nie nadaje się do wydania.
- Odcisk SHA-256 certyfikatu (`apksigner verify --print-certs` albo `keytool -list -v`) wpisuje się w
  Firebase, Google Sign-In i Digital Asset Links (`assetlinks.json` dla App Links).
- Hasło podawaj przez `--ks-pass file:PLIK` lub `env:ZMIENNA`; `pass:HASŁO` widać w `ps` i historii.

## Strony 16 KB

Google Play wymaga, by aplikacje z kodem natywnym (`lib/*/*.so`) celujące w Android 15 i nowszy działały
na urządzeniach ze stronami 16 KB: segmenty `LOAD` bibliotek wyrównane do co najmniej 0x4000 oraz
biblioteki nieskompresowane wyrównane w archiwum (`zipalign -P 16 4`). Szablon Godot 4.7.2 miał
segmenty 0x4000 i `zipalign -c -P 16 4` kończył się powodzeniem. Starsze NDK (poniżej r28) budują z
wyrównaniem 4 KB: aplikacja zainstaluje się, ale Play ją odrzuci. Naprawa: NDK r28 lub nowsze albo
flaga linkera `-Wl,-z,max-page-size=16384`.

## Rozmiar: APK czy AAB

Szablon Godot z czterema architekturami (`arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64`) ważył 105 MB, a po
rozpakowaniu biblioteki zajmowały ponad 290 MB (największe: `libgodot_android.so` dla x86 80,4 MB,
dla arm64-v8a 67,8 MB). Do sklepu buduj AAB (Play dostarczy każdemu urządzeniu jedną architekturę)
albo osobne APK na ABI; `x86` i `x86_64` są potrzebne tylko emulatorom i Chromebookom.

## Uprawnienia i wymagania sklepu

Uprawnienia niebezpieczne (lokalizacja, kamera, mikrofon, SMS, kontakty, zdjęcia) wymagają
uzasadnienia w Play i zapytania użytkownika w czasie działania; `QUERY_ALL_PACKAGES`,
`MANAGE_EXTERNAL_STORAGE` i `REQUEST_INSTALL_PACKAGES` wymagają formularza deklaracji. Minimalny
`targetSdkVersion`, format AAB i deklaracje zmieniają się co roku — przed wydaniem sprawdź aktualne
wymagania w Play Console i porównaj z `targetSdkVersion` wypisanym przez `scripts/kontrola-apk.sh`.

## Dodatkowe polecenia adb

| Zadanie | Polecenie |
|---|---|
| instalacja przyrostowa dużego APK (v4) | `adb install --incremental app.apk` |
| dane aplikacji do zera | `adb shell pm clear PAKIET` |
| zużycie pamięci | `adb shell dumpsys meminfo PAKIET` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `adb` · danaco-id-0930 · plik `references/wydanie-i-rozmiar.md`
