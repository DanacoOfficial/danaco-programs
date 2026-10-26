---
skill: appium
danaco-id: danaco-id-1001
program: appium
plik: references/urzadzenie-i-diagnoza.md
temat: "Wymagania sprzętowe Appium, równoległe sesje, nagrywanie ekranu i diagnoza błędów utworzenia sesji"
---
# Urządzenie i diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy sesja się nie tworzy, gdy planujesz testy na kilku urządzeniach albo gdy trzeba ocenić, czy
zadanie da się wykonać na tym serwerze.

## Co jest potrzebne

1. Urządzenie fizyczne (USB, debugowanie włączone, klucz zaakceptowany) albo emulator. Emulator wymaga KVM i pakietu
   `emulator` z obrazem systemu; ten serwer ich nie ma, więc `appium driver doctor` zgłasza brak `emulator`.
2. `adb devices -l` pokazuje stan `device`.
3. Dostępna aplikacja: plik APK podpisany (dla `appium:app`) albo zainstalowany pakiet (`appPackage`, `appActivity`).
4. Zadanie z urządzeniem klienta wymaga jego podłączenia do serwera; bez tego pozostaje przygotowanie testów i
   diagnostyka środowiska, o czym informujesz w raporcie.

## Komunikaty

| Komunikat | Przyczyna | Działanie |
|---|---|---|
| `'platformName' is required to be present` | brak capability | uzupełnij capabilities (błąd klienta, od razu) |
| `Could not find a connected Android device in 20000ms` | brak urządzenia | podłącz urządzenie; po 20 s |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | APK podpisany innym kluczem niż zainstalowany | odinstaluj lub podpisz tym samym kluczem |
| `A session is either terminated or not started` | sesja wygasła (`newCommandTimeout`) | podnieś timeout, utwórz nową sesję |
| `Cannot find Activity` | zła nazwa aktywności | `aapt2 dump badging aplikacja.apk` pokazuje launchable-activity |
| `The server is not ready` / odmowa połączenia | serwer zatrzymany albo zły port | `curl http://127.0.0.1:PORT/status` |

## Równoległe sesje

Każda sesja potrzebuje własnego `appium:udid` i `appium:systemPort` (a dla przeglądarki w aplikacji `chromedriverPort`).
Jeden demon `adb` (port 5037) obsługuje wszystkie konta serwera, więc nie uruchamiaj `adb kill-server` w trakcie
cudzych testów. Serwer Appium uruchamiaj osobno dla każdego zadania, na własnym porcie i na pętli zwrotnej.

## Nagrywanie i logi

`startRecordingScreen` i `stopRecordingScreen` nagrywają ekran (używają `ffmpeg`, który jest na serwerze); logi
urządzenia: `getLogs('logcat')`. Log serwera ma poziom `--log-level`, a format `--log-format json` ułatwia parsowanie.

## Alternatywy

Przepływy prostsze i bez kodu zapisuje `maestro` (YAML). Stronę w przeglądarce testuje `playwright`. Podgląd i nagranie
ekranu telefonu bez sterowania daje `scrcpy`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `appium` · danaco-id-1001 · plik `references/urzadzenie-i-diagnoza.md`
