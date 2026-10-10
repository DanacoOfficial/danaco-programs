---
name: ffmpeg-normalize
description: "Normalizuje głośność nagrań i ścieżek dźwiękowych filmów do wybranej wartości LUFS według EBU R128, dwuprzebiegowo filtrem loudnorm z ffmpeg, z sufitem true peak (ffmpeg-normalize 1.42.0); obraz kopiuje bez kodowania. Sięgaj po ten skill zawsze przy: końcowy eksport wideo promo, wyrównaj głośność lektora do -16 LUFS, podcast do -16 albo -19 LUFS, seria nagrań o równej głośności, dźwięk filmu pod YouTube -14 LUFS, zmierz głośność bez zapisu. Zawsze podawaj -o albo -ext (bez nich wynik trafia do normalized/ jako .mkv), -ar (w trybie dynamicznym wynik ma 192 kHz) i do MP4 -c:a aac. Normalizację szczytową robi sox, pomiar LUFS w kodzie pyloudnorm w python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0496
  program: ffmpeg-normalize
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.42.0"
---

# ffmpeg-normalize — głośność dostawy do LUFS

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Procedury krok po kroku
10. Słownik pojęć
11. Najczęstsze pytania
12. Lista kontrolna przed oddaniem
13. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`ffmpeg-normalize` ustawia głośność nagrań i ścieżek wideo do normy platformy.
Używa filtra `loudnorm` z ffmpeg w dwóch przebiegach (pomiar, potem korekta), według EBU R128, z limitem szczytów (true peak).
Wynik zapisuje do nowych plików; oryginały zostają bez zmian.

### Kiedy użyć `ffmpeg-normalize`

- końcowy eksport wideo promo;
- wyrównanie głośności lektora;
- dźwięk w filmie klienta;
- podcast, który ma mieć równą głośność z innymi;
- seria nagrań o jednakowej głośności.

### Kiedy nie używać

- Normalizacja szczytowa i proste przycięcie: `sox` (`norm`).
- Pomiar LUFS w kodzie: `pyloudnorm` w `python-dzwiek`.
- Zachowanie pełnej dynamiki muzyki: `mastering.py` ze skillu `python-dzwiek`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| normalizacja szczytowa, przycięcie | `sox` | `norm` |
| pomiar LUFS w kodzie Pythona | `pyloudnorm` w `python-dzwiek` | |
| mastering z kontrolą zakresu głośności | `mastering.py` w `python-dzwiek` | limiter tylko na szczytach |
| nadanie barwy przed normalizacją | `airwindows` | najpierw barwa, na końcu głośność |
| obróbka wideo | `ffmpeg` | `ffmpeg-normalize` kopiuje obraz bez kodowania |
| automatyczne cięcie ciszy | `auto-editor` | |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/ffmpeg-normalize` |
| Wersja | 1.42.0 |
| Zależność | `ffmpeg` (nakładka ustawia `FFMPEG_PATH`) |
| Opis w rejestrze | `danaco-id-0496`, dział `dzwiek` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-programy`.
- Własne środowisko; operacje są lekkie (film 6 s w 0,2 s).

## 4. Opcje i wzorce wywołań

```
ffmpeg-normalize WEJŚCIE [WEJŚCIE …] [-o WYJŚCIE | -of KATALOG -ext ROZSZERZENIE] [-t LUFS] [-tp dBTP] [-ar HZ] [-c:a KODEK] [-b:a BITRATE] [-f]
```

| Opcja | Znaczenie |
|---|---|
| `-o PLIK` | plik wyjściowy |
| `-of KATALOG` | katalog wyjściowy dla serii (powstaje sam) |
| `-ext ROZSZERZENIE` | rozszerzenie wyniku, np. `wav` |
| `-t LUFS` | cel głośności; domyślnie −23 |
| `-tp dBTP` | sufit true peak; domyślnie −2,0 |
| `-ar HZ` | częstotliwość próbkowania wyniku |
| `-c:a KODEK`, `-b:a BITRATE` | kodek i przepływność ścieżki audio |
| `-f` | nadpisuje istniejący plik wyjściowy |
| `--print-stats -n` | tylko pomiar (JSON), bez zapisu |
| `--keep-lra-above-loudness-range-target` | zachowuje zakres głośności powyżej celu |
| `--version` | wersja programu |

Cele głośności i pułapki trybu dynamicznego: `references/cele-glosnosci-i-tryb-dynamiczny.md`. Wideo, serie i kontrola: `references/wideo-serie-i-pomiar.md`.

### Wzorce wywołań

Normalizacja nagrania:

```
ffmpeg-normalize we.wav -o wy.wav -t -16 -tp -1 -ar 48000 -f
```

Wideo promo do MP4:

```
ffmpeg-normalize promo.mp4 -o out.mp4 -c:a aac -b:a 192k -ar 48000 -t -14 -tp -1
```

Seria nagrań:

```
ffmpeg-normalize *.wav -of znormalizowane/ -ext wav -t -16 -tp -1.5 -ar 48000 -f
```

Sam pomiar:

```
ffmpeg-normalize we.wav --print-stats -n
```

## 5. Zasady pracy

- **Zawsze `-o` albo `-ext`.** Bez nich wynik trafia do `normalized/` jako `.mkv`, także dla audio.
- **Zawsze `-ar`.** Bez niego wynik w trybie dynamicznym ma 192 kHz; użyj 48000 dla wideo, 44100 dla muzyki.
- **Do MP4 `-c:a aac -b:a 192k`.** Domyślny PCM nie mieści się w MP4.
- **Cel według przeznaczenia.** −14 (YouTube, Spotify), −16 (podcast, Apple), −19 (lektor mono), −23 (telewizja).
- **Sufit o 0,5 dB niżej niż wymóg.** Tryb dynamiczny nie trzyma sufitu co do 0,3 dB.
- **Barwa przed głośnością.** Efekty zmieniają głośność, więc normalizuj na końcu.
- **Sprawdź wynik.** Pomiar `ebur128` lub raport audio.

### Cele według przeznaczenia

| Przeznaczenie | `-t` | `-tp` |
|---|---|---|
| YouTube, Spotify | −14 | −1 |
| podcast, Apple | −16 | −1 do −1,5 |
| lektor mono | −19 | −1 do −1,5 |
| telewizja (EBU R128) | −23 | −1 |
| MP3, AAC o niskiej przepływności | zgodnie z platformą | −2 |

### Jak działa normalizacja w dwóch przebiegach

1. Pierwszy przebieg mierzy głośność całkowitą, zakres głośności (LRA) i true peak pliku.
2. Na podstawie pomiaru program wylicza wzmocnienie potrzebne do celu `-t`.
3. Jeśli po wzmocnieniu szczyt nie przekroczy sufitu `-tp`, stosuje wzmocnienie liniowe.
4. W przeciwnym razie przechodzi w tryb dynamiczny: kompresuje sygnał i ostrzega komunikatem.
5. Drugi przebieg zapisuje wynik w wybranym kodeku, kontenerze i częstotliwości.

### Kiedy normalizacja jest liniowa, a kiedy dynamiczna

| Sytuacja | Tryb |
|---|---|
| szczyty mieszczą się pod sufitem po wzmocnieniu | liniowy, bez zmiany dynamiki |
| źródło bardzo głośne ze szczytami powyżej celu | dynamiczny, spłaszcza dynamikę |
| cel dużo głośniejszy niż źródło | często dynamiczny |
| cel cichszy niż źródło | zwykle liniowy |

### Co zmienia się w pliku wynikowym

- głośność całkowita zbliża się do celu (w próbie: cel −16 LUFS, wynik −16,2 LUFS);
- true peak jest ograniczony do sufitu (z tolerancją około 0,3 dB w trybie dynamicznym);
- zakres głośności może się zmniejszyć w trybie dynamicznym (walc 12,9 LU spadł do 6,5 LU);
- częstotliwość próbkowania zależy od `-ar` (bez niego w trybie dynamicznym 192 kHz, w liniowym jak wejście);
- kodek i kontener zależą od `-c:a`, `-o` i `-ext`.

## 6. Przepisy

Przepisy tworzą sygnał testowy poleceniem `sox` (różowy szum) albo `ffmpeg` (wideo).

### 6.1. Próba działania z rejestru

```bash przepis
ffmpeg-normalize --version > /dev/null 2>&1 && echo normalize-dziala
# oczekiwane: normalize-dziala
```

### 6.2. Normalizacja do −16 LUFS

```bash przepis
sox -n -r 48000 -b 16 szum.wav synth 5 pinknoise vol -20dB
ffmpeg-normalize szum.wav -o wy.wav -t -16 -tp -1 -ar 48000 -f > /dev/null 2>&1
ffmpeg -nostats -i wy.wav -af ebur128 -f null - 2>&1 | awk '/^ +I:/ {v = $2} END {print (v > -17 && v < -15) ? "w-celu" : "poza-celem"}'
# oczekiwane: w-celu
```

### 6.3. Tryb dynamiczny bez `-ar` daje 192 kHz

```bash przepis
sox -n -r 44100 -b 16 glosny.wav synth 5 pinknoise vol -3dB
ffmpeg-normalize glosny.wav -o wy.wav -t -10 -tp -1 -f 2>&1 | grep -c 'reverted to dynamic'
echo "czestotliwosc: $(sox --i -r wy.wav)"
# oczekiwane: czestotliwosc: 192000
```

Głośne źródło z wysokim celem nie zmieści się pod sufitem po samym wzmocnieniu, więc `loudnorm`
przechodzi w tryb dynamiczny, a ten pracuje i zapisuje w 192 kHz. Przy normalizacji liniowej
częstotliwość zostaje taka jak na wejściu — dlatego wynik bez `-ar` raz ma 44,1 kHz, a raz 192 kHz.

### 6.4. Z `-ar 48000` wynik ma 48 kHz

```bash przepis
sox -n -r 44100 -b 16 szum.wav synth 5 pinknoise vol -20dB
ffmpeg-normalize szum.wav -o wy.wav -t -16 -ar 48000 -f > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r wy.wav)"
# oczekiwane: czestotliwosc: 48000
```

### 6.5. Domyślne miejsce wyniku

```bash przepis
sox -n -r 48000 -b 16 szum.wav synth 3 pinknoise vol -20dB
ffmpeg-normalize szum.wav -f > /dev/null 2>&1
ls normalized
# oczekiwane: szum.mkv
```

Bez `-o` i `-ext` wynik trafia do katalogu `normalized/` jako plik `.mkv`.

### 6.6. Wynik WAV w katalogu serii

```bash przepis
sox -n -r 48000 -b 16 szum.wav synth 3 pinknoise vol -20dB
ffmpeg-normalize szum.wav -of znormalizowane -ext wav -t -16 -ar 48000 -f > /dev/null 2>&1
test -s znormalizowane/szum.wav && echo wav-gotowy
# oczekiwane: wav-gotowy
```

### 6.7. Sam pomiar

```bash przepis
sox -n -r 48000 -b 16 szum.wav synth 3 pinknoise vol -20dB
ffmpeg-normalize szum.wav --print-stats -n 2>&1 | awk '/input_i/ {print "jest-input_i"; exit}'
# oczekiwane: jest-input_i
```

### 6.8. Dźwięk w filmie

```bash przepis
ffmpeg -nostats -loglevel error -f lavfi -i testsrc=duration=3:size=320x240:rate=25 -f lavfi -i sine=frequency=440:duration=3 -c:v libx264 -c:a aac film.mp4
ffmpeg-normalize film.mp4 -o film_n.mp4 -t -16 -tp -1.5 -ar 48000 -c:a aac -b:a 160k -f > /dev/null 2>&1
ffprobe -v error -show_entries stream=codec_name,sample_rate -of csv=p=0 film_n.mp4
# oczekiwane: h264
# oczekiwane: aac,48000
```

### 6.9. Seria plików

```bash przepis
sox -n -r 48000 -b 16 a.wav synth 3 pinknoise vol -18dB
sox -n -r 48000 -b 16 b.wav synth 3 pinknoise vol -26dB
ffmpeg-normalize a.wav b.wav -of znormalizowane -ext wav -t -16 -tp -1.5 -ar 48000 -f > /dev/null 2>&1
ls znormalizowane | awk 'END {print "plikow: " NR}'
# oczekiwane: plikow: 2
```

### 6.10. Utwór muzyczny klienta

```bash przepis-bez-uruchomienia
# powód: wymaga utworu muzycznego klienta o dużej dynamice
ffmpeg-normalize utwor.wav -o utwor_n.wav -t -18 -tp -1.5 -ar 44100 --keep-lra-above-loudness-range-target -f
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik 192 kHz albo AAC 96 kHz | brak `-ar` przy trybie dynamicznym | `-ar 48000` |
| wynik w `normalized/*.mkv` | brak `-o` i `-ext` | `-o plik.wav` albo `-ext wav` |
| błąd kontenera MP4 | domyślny kodek PCM | `-c:a aac -b:a 192k` |
| dynamiczny utwór „spłaszczony” | tryb dynamiczny loudnorm | niższy cel plus `--keep-lra-above-loudness-range-target` |
| true peak ponad wymaganiem | tryb dynamiczny nie trzyma sufitu co do 0,3 dB | `-tp` o 0,5 dB niżej |
| seria o różnej dynamice | każdy plik osobno do celu | jedno wzmocnienie dla albumu |
| plik wyjściowy istnieje | brak `-f` | dodaj `-f` |

## 8. Weryfikacja wyniku

- Głośność całkowita wyniku mieści się w celu ±1 LU (pomiar `ebur128`).
- True peak nie przekracza wymaganego sufitu.
- Częstotliwość próbkowania zgodna z zamówieniem (`sox --i -r`, `ffprobe`).
- Kodek i kontener zgodne z przeznaczeniem.
- Oryginały zostały bez zmian.
- W katalogu nie zostały niepotrzebne pliki `normalized/`.

## 9. Procedury krok po kroku

### 9.1. Lektor do −16 LUFS

1. Wykonaj barwę i efekty przed normalizacją.
2. Uruchom `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
3. Zmierz wynik `ebur128` albo raportem audio.
4. Upewnij się, że true peak nie przekracza −1,5 dBTP.

### 9.2. Film promo

1. Wybierz cel według platformy (−14 YouTube).
2. Uruchom z `-c:a aac -b:a 192k -ar 48000`.
3. Sprawdź kodek i częstotliwość: `ffprobe`.
4. Obraz powinien być skopiowany bez ponownego kodowania.

### 9.3. Seria nagrań o równej głośności

1. Zbierz pliki w jednym katalogu.
2. Uruchom z `-of` i `-ext`.
3. Policz wyniki i zmierz losowe pliki.
4. Dla albumu z celowo cichymi utworami normalizuj całość jednym wzmocnieniem.

### 9.4. Muzyka z dużą dynamiką

1. Zmierz plik (`--print-stats -n`) i odczytaj `input_lra`.
2. Obniż cel do −16…−18 LUFS.
3. Dodaj `--keep-lra-above-loudness-range-target`.
4. Zmierz wynik; jeśli dynamika nadal ucierpiała, użyj `mastering.py`.

### 9.5. Podkład pod lektora

1. Sprawdź true peak utworu przed obróbką.
2. Normalizuj do −20…−24 LUFS z sufitem −1,5 dBTP.
3. Dla ruchomego ściszania pod głosem użyj `ffmpeg sidechaincompress`.

### 9.6. Sam pomiar

1. Uruchom `ffmpeg-normalize we.wav --print-stats -n`.
2. Odczytaj `input_i`, `input_tp`, `input_lra`.
3. Zdecyduj o celu i trybie na podstawie wyniku.

### 9.7. Kontrola true peak po normalizacji

1. Zmierz wynik: `ffmpeg -nostats -i wy.wav -af ebur128=peak=true -f null -`.
2. Odczytaj true peak w podsumowaniu.
3. Jeśli przekracza sufit, powtórz z `-tp` o 0,5 dB niższym.
4. Zapisz parametry w raporcie dostawy.

### 9.8. Wyrównanie głośności lektora i podkładu

1. Lektor normalizuj do −16 LUFS (stereo) albo −19 LUFS (mono).
2. Podkład normalizuj do −20…−24 LUFS.
3. Zmiksuj i zmierz całość.
4. Całość normalizuj do celu platformy.

### 9.9. Przygotowanie wideo do platformy

1. Wybierz cel i sufit według platformy.
2. Zachowaj obraz bez ponownego kodowania.
3. Zakoduj dźwięk jawnie: `-c:a aac -b:a 192k -ar 48000`.
4. Sprawdź kodek, częstotliwość i głośność.

### 9.10. Usunięcie pozostałości po wyniku domyślnym

1. Jeśli uruchomiono bez `-o` i `-ext`, sprawdź katalog `normalized/`.
2. Przenieś potrzebne pliki do docelowego katalogu projektu.
3. Usuń katalog `normalized/` poleceniem `rm`.

## 10. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| LUFS | jednostka głośności całkowitej |
| LRA | zakres głośności w LU |
| true peak | szczytowa wartość próbki po interpolacji (dBTP) |
| EBU R128 | norma głośności dla telewizji i radia |
| `loudnorm` | filtr ffmpeg normalizujący głośność |
| tryb liniowy | normalizacja samym wzmocnieniem |
| tryb dynamiczny | normalizacja z kompresją, gdy liniowa nie jest możliwa |
| kontener | format pliku (MP4, MKV, WAV) |
| `-ar` | częstotliwość próbkowania wyniku |

## 11. Najczęstsze pytania

**Dlaczego wynik ma 192 kHz?**
Brakuje `-ar`, a normalizacja przeszła w tryb dynamiczny, który pracuje w 192 kHz.

**Dlaczego plik jest w `normalized/` jako `.mkv`?**
Brakuje `-o` i `-ext`.

**Jaki cel wybrać dla YouTube?**
−14 LUFS i sufit −1 dBTP.

**Czym jest komunikat o trybie dynamicznym?**
Normalizacja liniowa nie jest możliwa; dynamika zostanie skompresowana.

**Jak zmierzyć głośność bez zapisu?**
`--print-stats -n`.

**Czy obraz jest ponownie kodowany?**
Nie, domyślnie jest kopiowany.

**Jak zachować dynamikę muzyki?**
Niższy cel plus `--keep-lra-above-loudness-range-target` albo `mastering.py`.

**Czy oryginał zostaje bez zmian?**
Tak. Wynik trafia do nowego pliku.

**Jaki sufit true peak wybrać?**
−1 dBTP dla większości platform, −2 dBTP przy MP3 i AAC o niskiej przepływności.

**Czy mogę normalizować wiele plików naraz?**
Tak, podaj je jako kolejne argumenty z `-of` i `-ext`.

**Czy `-f` jest konieczne?**
Tak, gdy plik wyjściowy już istnieje.

**Co oznacza `Normalization will revert to dynamic mode`?**
Liniowa normalizacja nie jest możliwa; dynamika zostanie skompresowana.

**Czy program obsługuje wideo?**
Tak, normalizuje ścieżkę dźwiękową i kopiuje obraz.

**Jak sprawdzić wynik w wideo?**
`ffprobe` pokazuje kodek i częstotliwość, a `ebur128` głośność.

**Czy cel domyślny pasuje do internetu?**
Nie. Domyślne −23 LUFS jest dla telewizji; dla internetu podaj −14 lub −16.

## 12. Lista kontrolna przed oddaniem

- [ ] Podano `-o` albo `-ext` i `-ar`.
- [ ] Cel i sufit dobrano do platformy.
- [ ] Do MP4 podano `-c:a aac -b:a`.
- [ ] Wynik zmierzono (`ebur128` lub raport audio).
- [ ] True peak mieści się w suficie.
- [ ] Kodek i częstotliwość zgodne z zamówieniem.
- [ ] Oryginały nie zostały zmienione.
- [ ] Komunikat o trybie dynamicznym oceniono pod kątem wpływu na dynamikę.
- [ ] Dla muzyki o dużej dynamice rozważono niższy cel albo `mastering.py`.
- [ ] Katalog `normalized/` usunięto, jeśli powstał przypadkiem.
- [ ] Parametry normalizacji zapisano w raporcie dostawy.
- [ ] Częstotliwość próbkowania i kodek zgodne z wymaganiami platformy.
- [ ] Oryginały zachowane w osobnym katalogu.
- [ ] Wynik przesłuchano w całości lub w próbkach z początku, środka i końca.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 13. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/cele-glosnosci-i-tryb-dynamiczny.md](references/cele-glosnosci-i-tryb-dynamiczny.md) | gdy dobierasz cel i sufit, wynik ma złą częstotliwość lub dynamikę albo true peak przekracza sufit |
| [references/wideo-serie-i-pomiar.md](references/wideo-serie-i-pomiar.md) | gdy normalizujesz film, mierzysz bez zapisu, przetwarzasz serię lub sprawdzasz wynik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg-normalize` · danaco-id-0496 · plik `SKILL.md`
