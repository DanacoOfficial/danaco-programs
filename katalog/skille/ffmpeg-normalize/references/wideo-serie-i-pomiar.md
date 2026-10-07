---
skill: ffmpeg-normalize
danaco-id: danaco-id-0496
program: ffmpeg-normalize
plik: references/wideo-serie-i-pomiar.md
temat: "ffmpeg-normalize: dźwięk w filmie MP4, sam pomiar bez zapisu, seria plików i katalog wyjściowy, normalizacja albumu, kontrola wyniku ebur128 i ffprobe"
---

# Wideo, serie plików i pomiar

**Kiedy czytać ten plik.** Sięgnij po niego, gdy normalizujesz ścieżkę dźwiękową w pliku wideo, mierzysz głośność bez zapisu, przetwarzasz wiele plików naraz albo sprawdzasz wynik narzędziami pomiarowymi. Pomiary z 01–02.10.2026.

## Dźwięk w filmie

```
ffmpeg-normalize film.mp4 -o film_n.mp4 -t -16 -tp -1.5 -ar 48000 -c:a aac -b:a 160k -f
ffprobe -v error -show_entries stream=codec_name,sample_rate -of csv=p=0 film_n.mp4
```

Wynik kontroli: `h264` oraz `aac,48000`.

- Obraz jest kopiowany bez ponownego kodowania (domyślnie `-c:v copy`).
- Normalizacja filmu 6 s trwała 0,2 s.
- Bez `-c:a` MP4 dostaje AAC z domyślną przepływnością, a dla WAV domyślny jest PCM o głębi wejścia. Podawaj `-c:a` i `-b:a` jawnie, żeby kontrolować jakość ścieżki.
- Opcja `-f` pozwala nadpisać istniejący plik wyjściowy.

## Sam pomiar, bez zapisu

```
ffmpeg-normalize we.wav --print-stats -n
```

- Wynik to JSON z polami `input_i`, `input_tp`, `input_lra` (głośność, true peak, zakres głośności).
- Opcja `-n` oznacza, że nic nie jest zapisywane.
- Pomiar nadaje się do decyzji, jaki cel dobrać i czy normalizacja będzie liniowa.

## Seria plików

```
ffmpeg-normalize *.wav -of znormalizowane/ -ext wav -t -16 -tp -1.5 -ar 48000 -f
```

- Katalog podany w `-of` powstaje sam.
- Każdy plik jest normalizowany osobno do celu: seria ma równą głośność, ale różną dynamikę.
- Dla albumu, w którym ciche utwory mają zostać ciche, normalizuj całość jednym wzmocnieniem: zmierz sumę, policz wzmocnienie i zastosuj `sox gain`.

## Kontrola wyniku

| Narzędzie | Co sprawdza |
|---|---|
| `ffmpeg -i wy.wav -af ebur128 -f null -` | głośność całkowita (wiersz `I:` w podsumowaniu), LRA, true peak |
| `ffprobe -v error -show_entries stream=codec_name,sample_rate -of csv=p=0 plik` | kodek i częstotliwość próbkowania |
| `sox --i -r plik.wav` | częstotliwość próbkowania pliku audio |
| raport audio z `python-dzwiek` | LUFS, true peak, LRA, próbki obcięte |

Próba: `ffmpeg-normalize mowa48.wav -o norm.wav -f -t -16 -tp -1` dała −16,2 LUFS w pomiarze `ebur128`, z ostrzeżeniem o przejściu na tryb dynamiczny.

## Kolejność w obróbce dźwięku

1. Najpierw barwa i efekty (`airwindows`), bo zmieniają głośność.
2. Na końcu normalizacja do celu platformy.
3. Na końcu kontrola raportem.

## Łańcuchy

| Zadanie | Kolejność |
|---|---|
| lektor reklamowy | synteza, efekty barwy, `ffmpeg-normalize -t -16 -tp -1.5 -ar 48000`, raport |
| podcast | nagranie, odszumianie, `PodcastDeluxe`, normalizacja (−16 stereo, −19 mono) |
| film klienta | normalizacja ścieżki w MP4 z `-c:a aac -b:a 160k -ar 48000` |
| podkład pod lektora | utwór, kontrola true peak, normalizacja −20…−24 |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik wyjściowy istnieje i błąd zapisu | brak `-f` | dodaj `-f` |
| zła głośność serii | każdy plik normalizowany osobno | jedno wzmocnienie dla albumu |
| MP4 ma ścieżkę PCM | brak `-c:a` | `-c:a aac -b:a 160k` |
| pomiar bez zapisu zapisał plik | brak `-n` | `--print-stats -n` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg-normalize` · danaco-id-0496 · plik `references/wideo-serie-i-pomiar.md`
