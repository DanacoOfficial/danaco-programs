---
name: audiowaveform
description: "Generuje z pliku MP3, WAV, FLAC, Ogg Vorbis albo Opus dane fali dźwięku (JSON albo binarny .dat dla odtwarzaczy peaks.js i wavesurfer.js) oraz statyczny obraz fali PNG w kolorach marki, ciągły albo słupkowy, z przezroczystym tłem, kanały osobno, wycinek czasu (BBC audiowaveform 1.10.3). Używaj zawsze, gdy trzeba przygotować wizualizację fali do odtwarzacza podcastu na stronie, miniaturę fali utworu albo lektora, obraz fali do posta lub okładki, dane fali do edytora cięcia. Spektrogram i analizę daje sox, wideo z falą ffmpeg (showwaves), analizę muzyczną python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0487
  program: audiowaveform
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.10.3"
---

# audiowaveform — dane i obraz fali dźwięku

`audiowaveform` (BBC R&D, 1.10.3, `/danaco-nexus/danaco-programs/bin/audiowaveform` → program
zbudowany ze źródeł w `dzwiek/audiowaveform/program`) czyta plik dźwiękowy i zapisuje dane fali
(`.json`, `.dat`) albo obraz (`.png`). Format wyniku wynika z rozszerzenia `-o`. Bez sieci i modeli;
5 s nagrania liczy się w setnych sekundy, utwór 220 s w 0,35 s (dekodowanie MP3 dominuje).

## Kiedy `audiowaveform`, a kiedy inny program

| Zadanie | Program |
|---|---|
| dane fali do peaks.js, wavesurfer.js | `audiowaveform` (`.dat` albo `.json`) |
| obraz fali w kolorach marki | `audiowaveform` (`.png`) |
| spektrogram, statystyki sygnału | `sox … spectrogram`, `sox … stat` |
| film z animowaną falą | `ffmpeg -filter_complex showwaves` |
| tempo, głośność, analiza muzyczna | `python-dzwiek` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-i`, `-o` | wejście (`.mp3`, `.wav`, `.flac`, `.ogg`, `.opus`, `.dat`, `.json`) i wyjście (`.png`, `.json`, `.dat`, `.wav`) |
| `-z N` / `--zoom auto` / `--pixels-per-second N` | próbki na piksel (domyślnie 256) / cały plik w szerokości obrazu / gęstość danych |
| `-b 8\|16` | rozdzielczość danych (domyślnie 16) |
| `-s`, `-e` | zakres czasu w sekundach |
| `-w`, `-h` | wymiary PNG (domyślnie 800×250) |
| `--waveform-color`, `--background-color`, `--border-color`, `--axis-label-color` | kolory `rrggbb` albo `rrggbbaa` |
| `--waveform-style bars --bar-width --bar-gap --bar-style rounded` | styl słupkowy |
| `--no-axis-labels` | bez podpisów osi |
| `--split-channels` | osobny tor na kanał |
| `--amplitude-scale N` | mnożnik amplitudy (w 1.10.3 tylko liczba, `log` daje błąd) |
| `-q` | bez komunikatów |

## Przepisy

### Przepis 1. Miniatura całego nagrania w kolorach marki

```bash przepis
sox -n -r 44100 -c 1 -b 16 we.wav synth 20 sine 220 tremolo 0.5 80 2>/dev/null
audiowaveform -q -i we.wav -o fala.png -w 1200 -h 200 --zoom auto --waveform-style bars --bar-width 3 --bar-gap 2 --bar-style rounded --no-axis-labels --background-color ffffff00 --waveform-color 1a2b6dff
file fala.png
# oczekiwane: PNG image data, 1200 x 200
```

Bez `--zoom auto` obraz pokazuje tylko początek: przy domyślnych 256 próbkach na piksel 1200 px to
ok. 7 s nagrania 44,1 kHz. Tło `ffffff00` jest przezroczyste — falę położysz na dowolnym tle strony.
Mocno zmasterowana muzyka daje „cegłę” równych słupków; to prawdziwy obraz nagrania.

### Przepis 2. Dane dla odtwarzacza: JSON i .dat

```bash przepis
sox -n -r 44100 -c 1 -b 16 we.wav synth 5 sine 440 2>/dev/null
audiowaveform -q -i we.wav -o dane.json --pixels-per-second 20 -b 8
audiowaveform -q -i we.wav -o dane.dat --pixels-per-second 20 -b 8
jq -c '{samples_per_pixel, length, bits, n: (.data | length)}' dane.json
echo "dat=$(stat -c %s dane.dat) json=$(stat -c %s dane.json)"
# oczekiwane: {"samples_per_pixel":2205,"length":100,"bits":8,"n":200}
```

`data` zawiera naprzemiennie minimum i maksimum każdego kubełka (`2 × length` liczb) — format opcji
`dataUri` w peaks.js i danych wavesurfer.js. `.dat` jest 3–4× mniejszy niż JSON (po gzip różnica
maleje: 8,3 wobec 10,5 KB dla utworu 220 s przy 20 px/s). Gęstość dobieraj do największego powiększenia
w odtwarzaczu: pasek 1000 px dla 4 min to ok. 4 px/s, więc 10–20 px/s wystarcza; edytor cięcia co
0,1 s potrzebuje 50–100 px/s. 8 bitów wystarcza do wyświetlania.

### Przepis 3. Kanały osobno i wycinek czasu

```bash przepis
sox -n -r 44100 -c 2 -b 16 stereo.wav synth 5 sine 300 sine 600 2>/dev/null
audiowaveform -i stereo.wav -o kanaly.png --split-channels -w 800 -h 300 2>&1 | grep -E 'Output channels'
audiowaveform -i stereo.wav -o wycinek.png -s 1 -e 3 2>&1 | grep 'Samples per pixel'
# oczekiwane: Output channels: 2
# oczekiwane: Samples per pixel: 110
```

Z `-s`/`-e` bez `--zoom` program sam dopasowuje gęstość do szerokości obrazu (2 s w 800 px →
110 próbek na piksel). Porównując kilka wycinków tego samego nagrania, podawaj `--zoom` jawnie.

### Przepis 4. Opus, FLAC i błędne wejście

```bash przepis
sox -n -r 48000 -c 1 -b 16 we.wav synth 3 sine 440 2>/dev/null
opusenc --quiet we.wav we.opus && flac -s we.wav -o we.flac
for f in we.opus we.flac; do audiowaveform -q -i "$f" -o "$f.json" --pixels-per-second 10 && jq -r '.length' "$f.json"; done
kod=0; audiowaveform -q -i brak.wav -o zly.png 2>/dev/null || kod=$?; echo "kod=$kod"
# oczekiwane: 30
# oczekiwane: kod=1
```

MP3, WAV, FLAC, Ogg Vorbis i Opus czyta bez konwersji. Inne źródła (AAC, ścieżka z filmu) najpierw
`ffmpeg -i wejscie -vn wynik.wav`. Błąd wejścia kończy się kodem 1 bez pliku wyniku.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| obraz pokazuje tylko kilka sekund | domyślny `--zoom 256` | `--zoom auto` |
| `Invalid amplitude scale: must be a number` | `--amplitude-scale log` | liczba, np. `2.0` |
| różna gęstość wycinków | automatyczne dopasowanie przy `-s`/`-e` | `--zoom` jawnie |
| kolory nie pasują do marki | gotowe schematy `-c audacity/audition` | kolory `rrggbbaa` jawnie |
| katalog nagrań | program bierze jeden plik | pętla w powłoce (`references/format-and-batch.md`) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/format-and-batch.md` | gdy potrzebny jest pełny opis pól JSON i `.dat`, konwersja między formatami danych, przetwarzanie całego katalogu albo paleta kolorów marki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiowaveform` · danaco-id-0487 · plik `SKILL.md`
