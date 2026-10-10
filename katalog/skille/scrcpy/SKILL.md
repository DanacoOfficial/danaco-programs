---
name: scrcpy
description: "scrcpy 3.3.4 pokazuje, steruje i nagrywa ekran oraz dźwięk telefonu Android przez adb, także bez okna (--no-window --record plik.mp4 --time-limit N), przez USB albo sieć (--tcpip). Używaj zawsze, gdy trzeba nagrać test aplikacji na prawdziwym urządzeniu, sfilmować zachowanie błędu, podejrzeć lub zdalnie obsłużyć telefon klienta, albo rozpoznać, czemu scrcpy zgłasza Could not find any ADB device. Pojedynczy zrzut ekranu robi adb, testy interfejsu maestro lub appium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0945
  program: scrcpy
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.3.4"
---

# scrcpy

scrcpy uruchamia na telefonie Android serwer wideo przez `adb` i odbiera strumień na komputerze:
podgląd, sterowanie myszą i klawiaturą oraz nagranie do MP4 lub MKV. Na serwerze bez ekranu używasz
wyłącznie trybu bez okna. Całość wymaga urządzenia widocznego w `adb devices`; bez niego program
kończy się natychmiast, czytelnym błędem.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| wersja | scrcpy 3.3.4 (SDL, libavcodec) |
| tryb pracy | tylko `--no-window` z `--record`; okno wymaga `DISPLAY`, którego brak |
| urządzenie | brak telefonu i emulatora (emulator wymaga KVM) |
| bez urządzenia | `ERROR: Could not find any ADB device`, `ERROR: Server connection failed`, kod 1 |
| demon adb | pierwsze uruchomienie startuje `adb` na `tcp:5037` w tle (`adb kill-server` kończy go) |
| nagranie | plik MP4 zamyka się poprawnie przy `--time-limit` albo po SIGINT |

Nagrania wideo z urządzenia nie wykonano z braku sprzętu; opcje pochodzą z `scrcpy --help` wersji 3.3.4.

## Nagranie bez okna

```bash
scrcpy --no-window --record ekran.mp4 --time-limit 60 --no-audio
```

- `--time-limit SEKUNDY` kończy nagranie samo; bez niego zatrzymaj proces sygnałem SIGINT (numer procesu, który uruchomiłeś), żeby plik został domknięty.
- `--no-audio` pomija dźwięk (Android 11 i nowszy nagrywa dźwięk urządzenia).
- `-m 1280` ogranicza dłuższy bok obrazu, `-b 4M` ustawia przepływność, `--max-fps 30` limit klatek: mniejszy plik i mniej pracy procesora.
- Wynik sprawdź `ffprobe -v error -show_entries format=duration -of csv=p=0 ekran.mp4`.

`scripts/nagraj-ekran.sh` robi to z kontrolą urządzenia i wyniku.

## Przepisy

### Wersja

```bash przepis
scrcpy --version | head -1 | cut -d' ' -f1,2
# oczekiwane: scrcpy 3.3.4
```

### Bez urządzenia: czytelny błąd

```bash przepis
scrcpy --no-window --record ekran.mp4 --time-limit 5 2>&1 | grep -o 'Could not find any ADB device' || true
# oczekiwane: Could not find any ADB device
```

### Opcje trybu bez okna istnieją w tej wersji

```bash przepis
scrcpy --help 2>&1 | grep -oE '(--no-window|--record=file.mp4|--time-limit=seconds|--tcpip|--no-audio)' | sort -u
# oczekiwane: --no-audio
# oczekiwane: --no-window
# oczekiwane: --record=file.mp4
# oczekiwane: --time-limit=seconds
```

### Skrypt zatrzymuje się, gdy nie ma urządzenia

```bash przepis
bash "$SKILL_DIR/scripts/nagraj-ekran.sh" ekran.mp4 5 || echo "kod=$?"
# oczekiwane: brak urządzenia
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not find any ADB device` | brak telefonu w `adb devices`, USB bez debugowania, brak autoryzacji | `adb devices`; włącz debugowanie USB i zaakceptuj klucz na telefonie |
| plik MP4 niemożliwy do odtworzenia | proces zabity bez domknięcia pliku | `--time-limit` albo SIGINT |
| błąd SDL/DISPLAY | tryb z oknem na serwerze bez ekranu | `--no-window` |
| kilka urządzeń | scrcpy wymaga wskazania | `-s SERIAL`, `-d` (USB), `-e` (sieć) |
| duży plik, wysokie obciążenie | pełna rozdzielczość i przepływność | `-m`, `-b`, `--max-fps` |
| pusty dźwięk | Android starszy niż 11 | `--no-audio` |
| demon `adb` zostaje po pracy | scrcpy uruchomił go sam | `adb kill-server`, gdy nikt inny z niego nie korzysta |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/nagrywanie-i-sterowanie.md` | formaty, kodeki, ekran wyłączony, sterowanie, wiele ekranów, zrzut klatki |
| `references/polaczenie-i-diagnoza.md` | USB, sieć (`--tcpip`), autoryzacja, wiele urządzeń, błędy połączenia |
| `scripts/nagraj-ekran.sh` | nagranie bez okna z kontrolą urządzenia, limitem czasu i sprawdzeniem pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scrcpy` · danaco-id-0945 · plik `SKILL.md`
