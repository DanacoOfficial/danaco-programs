---
skill: pyav
danaco-id: danaco-id-1152
program: pyav
plik: references/reading-frames-and-sound.md
temat: "PyAV: otwieranie plików, dekodowanie klatek do numpy, seek i czas klatki, miniatury, dźwięk do 16 kHz mono, błędy otwarcia"
---

# Odczyt klatek i dźwięku

## Kiedy czytać ten plik

Czytaj, gdy skrypt Pythona ma wczytać klatki lub próbki z pliku bez podprocesu `ffmpeg`: analiza klatek, miniatury, dźwięk
dla modelu mowy, szukanie klatki w konkretnej sekundzie. Sprawdzone 10.10.2026 na PyAV 18.1.0 (libavcodec 62).

## 1. Interpreter i otwarcie pliku

Biblioteka `av` jest w środowiskach `python-animacja` (z numpy i Pillow) oraz `python-mowa`. Wołaj skrypt jednym z nich;
polecenie `pyav` nie przetwarza plików.

```python
import av
with av.open("film.mp4") as kontener:
    wideo = kontener.streams.video[0]
    wideo.thread_type = "AUTO"                      # dekodowanie wielowątkowe
    for klatka in kontener.decode(wideo):
        tablica = klatka.to_ndarray(format="rgb24")  # (wysokość, szerokość, 3) uint8; klatka.time to sekunda
```

`scripts/info-pliku.py PLIK` wypisuje kontener, czas, ścieżki z parametrami i liczbą klatek (`h264 320x180 yuv420p 25.000 kl./s
klatek 150`). Plik nieczytelny kończy się wyjątkiem `av.error.FFmpegError` (tu: „Invalid data found when processing input”),
a skrypt zamienia go na komunikat i kod 1. Liczba klatek (`strumien.frames`) bywa 0 dla kontenerów bez indeksu (MKV po remuksie):
wtedy zlicz klatki dekodowaniem.

## 2. Seek i czas klatki

Czas klatki w sekundach to `klatka.time`; jednostka strumienia to `strumien.time_base`. Seek do czasu:

```python
kontener.seek(int(sekunda / strumien.time_base), stream=strumien)
```

Seek ląduje na najbliższej klatce kluczowej **przed** żądanym czasem, więc dekoduj dalej do `klatka.time >= sekunda`.
`scripts/miniatury.py FILM KATALOG 2 160` zapisuje miniatury co 2 s (3 pliki dla filmu 6 s). Dla wielu klatek obok siebie
dekodowanie całości bywa szybsze niż wiele seeków; dla kilku klatek z długiego filmu seek wygrywa.

## 3. Dźwięk do modeli mowy

Modele mowy oczekują 16 kHz mono; dane w innej częstotliwości dają gorszy tekst bez żadnego błędu. Resampler PyAV robi to w procesie:

```python
resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
kawalki = [p.to_ndarray() for ramka in kontener.decode(audio=0) for p in resampler.resample(ramka)]
```

Po pętli opróżnij resampler (`resampler.resample(None)`), inaczej ostatnie próbki przepadają. `scripts/audio-16k.py WEJSCIE WYJSCIE.wav`
zapisuje WAV 16 kHz mono 16 bitów z pliku audio lub wideo (6 s wejścia dało 6,01 s). Tablica `float32` dla modelu:
`probki.astype("float32") / 32768`.

## 4. Obrazy i formaty pikseli

`klatka.to_ndarray(format="rgb24")` daje obraz RGB, `format="gray"` odcienie szarości, `klatka.to_image()` obraz Pillow. Zmiana
rozmiaru i formatu w jednym kroku: `klatka.reformat(width=…, height=…, format="rgb24")`.


---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyav` · danaco-id-1152 · plik `references/reading-frames-and-sound.md`
