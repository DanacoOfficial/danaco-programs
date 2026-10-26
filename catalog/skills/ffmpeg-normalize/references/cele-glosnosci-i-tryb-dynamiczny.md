---
skill: ffmpeg-normalize
danaco-id: danaco-id-0496
program: ffmpeg-normalize
plik: references/cele-glosnosci-i-tryb-dynamiczny.md
temat: "Cele głośności dla platform, normalizacja liniowa i dynamiczna loudnorm, true peak, LRA, opcja -ar i kontener wyjściowy, pułapki ffmpeg-normalize 1.42"
---

# Cele głośności, tryb dynamiczny i pułapki

**Kiedy czytać ten plik.** Sięgnij po niego, gdy dobierasz wartości `-t` i `-tp` dla platformy, wynik ma inną częstotliwość niż oczekiwano, dynamika utworu została spłaszczona albo true peak przekracza sufit. Pomiary z 01–02.10.2026 (ffmpeg-normalize 1.42.0) na zdaniu syntezatora mowy (48 kHz) oraz utworach z `/danaco-nexus/danaco-programs/assets/media/muzyka`.

## Jak działa normalizacja

- Program używa filtra `loudnorm` w dwóch przebiegach: najpierw pomiar, potem korekta (EBU R128).
- Gdy się da, stosuje normalizację liniową, czyli samo wzmocnienie.
- Gdy szczyt nie pozwala, przechodzi w tryb dynamiczny (kompresuje) i wypisuje ostrzeżenie `Normalization will revert to dynamic mode`.
- Opcja `-t` ustawia cel głośności w LUFS, a `-tp` sufit true peak w dBTP.

## Cele według przeznaczenia

| Przeznaczenie | Cel `-t` | Sufit `-tp` |
|---|---|---|
| YouTube, Spotify | −14 LUFS | −1 dBTP |
| podcast, Apple | −16 LUFS | −1 do −1,5 dBTP |
| lektor mono | −19 LUFS | −1 do −1,5 dBTP |
| telewizja (EBU R128) | −23 LUFS | −1 dBTP |
| MP3 lub AAC o niskiej przepływności | zgodnie z platformą | −2 dBTP |
| podkład pod lektora | −20 do −24 LUFS | −1,5 dBTP |

Domyślne ustawienia programu to cel −23 (telewizja) i `-tp` −2,0. Przy innym przeznaczeniu podaj `-t` jawnie.

## Pułapki zmierzone na serwerze

### Częstotliwość próbkowania

- Bez `-ar` wynik w trybie dynamicznym ma 192 kHz (plik 4 razy większy); przy normalizacji liniowej zostaje częstotliwość wejścia.
- Sprawdzone 10.10.2026: wejście 44,1 kHz w trybie dynamicznym dało 192000.
- W filmie bez `-ar` ścieżka AAC wyszła 96 kHz.
- Zawsze podawaj `-ar 48000` (wideo) albo `-ar 44100` (muzyka).

### Spłaszczenie dynamiki

- Tryb dynamiczny skraca zakres głośności (LRA) do około 7 LU.
- Walc o LRA 12,9 po normalizacji do −14 LUFS miał LRA 6,5 LU.
- Komunikat `Normalization will revert to dynamic mode` jest sygnałem, że zmienisz charakter utworu.

### True peak ponad sufitem

- Utwór Cloud Dancer (true peak wejścia +3,0 dBTP) przy −14 LUFS przeszedł w tryb dynamiczny.
- Wynik miał −14,2 LUFS, ale true peak −0,77 dBTP, czyli ponad sufitem −1.
- Przy surowych wymaganiach ustaw `-tp` o 0,5 dB niżej niż wymóg i skontroluj wynik raportem.

### Domyślny kontener

- Bez `-o` i bez `-ext` wynik trafia do katalogu `normalized/` jako plik `.mkv`, także dla wejścia audio.
- Podawaj `-o plik.wav` albo `-ext wav`.
- Do kontenera MP4 podaj `-c:a aac -b:a 192k`; domyślny kodek PCM nie mieści się w MP4.

## Muzyka dynamiczna (LRA powyżej 10)

- Obniż cel do −16…−18 LUFS.
- Dodaj `--keep-lra-above-loudness-range-target`.
- Walc do −18 LUFS dał w ten sposób LRA 10,5 i true peak −0,99 dBTP.
- Jeśli liczy się każdy LU dynamiki, użyj `mastering.py` ze skillu `python-dzwiek`: ten sam walc do −18 LUFS zachował LRA 11,8 przy true peak −1,3 dBTP.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik 192 kHz albo AAC 96 kHz | brak `-ar` przy trybie dynamicznym | `-ar 48000` |
| dynamiczny utwór „spłaszczony” | tryb dynamiczny loudnorm | niższy cel plus `--keep-lra-above-loudness-range-target` albo `mastering.py` |
| true peak ponad wymaganiem | loudnorm dynamiczny nie trzyma sufitu co do 0,3 dB | `-tp` o 0,5 dB niżej, kontrola raportem |
| wynik w `normalized/*.mkv` | brak `-o` i `-ext` | `-o plik.wav` albo `-ext wav` |
| MP4 bez dźwięku lub błąd kontenera | domyślny kodek PCM | `-c:a aac -b:a 192k` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg-normalize` · danaco-id-0496 · plik `references/cele-glosnosci-i-tryb-dynamiczny.md`
