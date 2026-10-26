---
skill: scrcpy
danaco-id: danaco-id-0945
program: scrcpy
plik: references/nagrywanie-i-sterowanie.md
temat: "Nagrywanie ekranu i dźwięku, formaty i kodeki, wyłączony ekran, sterowanie, drugi ekran i zrzut klatki"
---
# Nagrywanie i sterowanie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy nagranie ma konkretne wymagania: format, jakość, dźwięk, brak sterowania, albo gdy
chcesz zachować ekran telefonu wyłączony podczas pracy. Opcje pochodzą z `scrcpy --help` wersji 3.3.4;
na tym serwerze nie wykonano ich na urządzeniu.

## Format i jakość

| Potrzeba | Opcje |
|---|---|
| MP4 (domyślny dla `.mp4`) | `--record=ekran.mp4` |
| MKV (odporny na przerwanie) | `--record=ekran.mkv` albo `--record-format=mkv` |
| ograniczenie rozmiaru obrazu | `-m 1280` |
| przepływność wideo | `-b 4M` (`--video-bit-rate`) |
| liczba klatek | `--max-fps 30` |
| kodek | `--video-codec=h264` (domyślny), `h265`, `av1`; `--list-encoders` pokazuje dostępne kodery urządzenia |
| orientacja | `--record-orientation=0|90|180|270` |

MKV dobrze znosi przerwanie nagrania, a MP4 wymaga domknięcia pliku. Gdy proces może zostać przerwany
twardo, nagrywaj do MKV i przekoduj później `ffmpeg -i ekran.mkv -c copy ekran.mp4`.

## Dźwięk

Android 11 i nowszy przekazuje dźwięk urządzenia. `--audio-source=output` (cały dźwięk, domyślnie; wycisza telefon), `playback` (dźwięk aplikacji), `mic` (mikrofon),
`--no-audio` wyłącza ścieżkę. `--audio-codec=opus` jest domyślny, dostępne też `aac`, `flac` i `raw`.

## Sterowanie i ekran

| Potrzeba | Opcja |
|---|---|
| tylko podgląd, bez wpływu na telefon | `-n` (`--no-control`) |
| wyłączenie ekranu telefonu przy pracy | `-S` (`--turn-screen-off`) |
| ekran telefonu nie gaśnie | `-w` (`--stay-awake`) |
| lista ekranów | `--list-displays`, wybór `--display-id=N` |
| wirtualny ekran | `--new-display=1920x1080/420` |

Nagranie na serwerze bez okna używa `--no-window`; opcja `-N` (`--no-playback`) wyłącza odtwarzanie,
ale nie nagrywanie.

## Zrzut klatki z nagrania

```bash
ffmpeg -ss 00:00:03 -i ekran.mp4 -frames:v 1 klatka.png
```

Pojedynczy zrzut bez nagrywania robi szybciej `adb exec-out screencap -p > ekran.png`.

## Obciążenie

Kodowanie odbywa się na telefonie, a serwer tylko zapisuje strumień, więc nagranie jest tanie dla procesora.
Wysoka przepływność obciąża łącze USB lub Wi-Fi; przy sieci zacznij od `-m 1024 -b 2M`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scrcpy` · danaco-id-0945 · plik `references/nagrywanie-i-sterowanie.md`
