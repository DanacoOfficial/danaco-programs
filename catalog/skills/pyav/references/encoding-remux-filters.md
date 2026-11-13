---
skill: pyav
danaco-id: danaco-id-1152
program: pyav
plik: references/encoding-remux-filters.md
temat: "PyAV: kodowanie wideo i dźwięku z tablic, remux bez kodowania, graf filtrów, lista kodeków i urządzeń (polecenie pyav)"
---

# Kodowanie, remux, filtry, polecenie pyav

## Kiedy czytać ten plik

Czytaj, gdy skrypt ma zapisać wideo i dźwięk z tablic numpy, przepisać strumienie do innego kontenera bez kodowania, użyć grafu
filtrów albo sprawdzić, jakie kodeki ma PyAV. Sprawdzone 10.10.2026 (PyAV 18.1.0).

## 1. Polecenie `pyav`

Polecenie `pyav` (środowisko `mowa`) tylko diagnozuje bibliotekę: `pyav --version` (wersja PyAV i bibliotek FFmpeg: libavcodec 62.28),
`pyav --codecs` (567 wierszy: D = dekoder, E = koder, V/A = wideo/dźwięk), `pyav --hwdevices` (cuda, qsv, drm, amf: typy
wkompilowane, serwer nie ma GPU) i `--hwconfigs`. Lista dotyczy własnych bibliotek FFmpeg PyAV, nie polecenia `ffmpeg` serwera:
nie wnioskuj z niej o możliwościach `ffmpeg`. Kodery używane w praktyce: `libx264`, `libx265`, `libsvtav1`, `libvpx-vp9`, `prores_ks`, `gif`,
`aac`, `libopus`, `libmp3lame`; brak `libaom-av1`. Kodek sprawdzisz: `pyav --codecs | grep -i svtav1`.

## 2. Kodowanie z tablic

```python
import av, numpy as np
with av.open("wynik.mp4", "w") as wyjscie:
    wideo = wyjscie.add_stream("libx264", rate=25, options={"crf": "22"})
    wideo.width, wideo.height, wideo.pix_fmt = 320, 180, "yuv420p"
    for i in range(50):
        obraz = np.full((180, 320, 3), (i * 5) % 255, np.uint8)
        for pakiet in wideo.encode(av.VideoFrame.from_ndarray(obraz, format="rgb24")):
            wyjscie.mux(pakiet)
    for pakiet in wideo.encode():              # opróżnienie kodera: bez tego końcówka przepada
        wyjscie.mux(pakiet)
```

Dźwięk dodaje drugi strumień (`add_stream("aac", rate=48000)`, `layout = "mono"`) i ramki z `av.AudioFrame.from_ndarray(probki, format="s16", layout="mono")`
z ustawionym `sample_rate`; pełny przykład z wideo i dźwiękiem w jednym MP4 daje `scripts/koduj-wideo-dzwiek.py`.

Gotowy skrypt: `scripts/koduj-wideo-dzwiek.py WYNIK.mp4 [SEKUNDY]`; próba dała MP4 z h264 i aac o długości 2,02 s. Zasady: wymiary parzyste dla `yuv420p`; tablica audio ma kształt `(kanały, próbki)`;
`rate` strumienia audio równy `sample_rate` ramki; opcje kodera w słowniku `options` (np. `crf`, `preset`).

## 3. Remux bez kodowania

`scripts/remux.py WEJSCIE WYJSCIE [POCZĄTEK] [KONIEC]` przepisuje strumienie wideo i dźwięku do innego kontenera
(`add_stream_from_template`, `mux` pakietów) bez zmiany obrazu: MP4 do MKV w ułamku sekundy. Przycięcie bez kodowania zaczyna się
od klatki kluczowej przed początkiem (film z kluczami co 1 s, przedział 2–4 s dał 2,32 s), a w pliku wynikowym liczba klatek w
nagłówku bywa 0. Dokładne granice wymagają ponownego kodowania.

## 4. Graf filtrów

```python
g = av.filter.Graph()
zrodlo = g.add_buffer(width=320, height=180, format="yuv420p", time_base="1/25")
obrot, skala, ujscie = g.add("hflip"), g.add("scale", "160:90"), g.add("buffersink")
zrodlo.link_to(obrot); obrot.link_to(skala); skala.link_to(ujscie); g.configure()
g.push(klatka); wynik = g.pull()                    # 160x90, odbicie poziome
```

Filtry to te z biblioteki PyAV (libavfilter 11), nie z polecenia `ffmpeg`; nie ma w nich filtrów wymagających bibliotek wyłączonych
w kompilacji (np. drawtext). Do filtrów wideo większej złożoności używaj polecenia `ffmpeg`.

## 5. Kiedy PyAV, a kiedy ffmpeg

PyAV wygrywa, gdy klatki lub próbki są w pętli Pythona (analiza, generowanie, miniatury, dźwięk do modelu). Konwersje i filtry
plików, kodowanie AV1 z dostrajaniem, normalizacja głośności i napisy wypalane to zadania `ffmpeg`; parametry pliku szybciej
poda `ffprobe`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyav` · danaco-id-1152 · plik `references/encoding-remux-filters.md`
