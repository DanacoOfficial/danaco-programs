---
skill: python-animacja
danaco-id: danaco-id-1154
program: python-animacja
plik: references/klatki-grafika-dzwiek.md
temat: "Środowisko animacja poza Manimem: wideo z klatek numpy (PyAV), render OpenGL bez ekranu (moderngl, EGL), geometria ścieżek, napisy .srt z danych, dźwięk (pydub)"
---

# Klatki, grafika, dźwięk

## Kiedy czytać ten plik

Czytaj, gdy w skrypcie trzeba zakodować wideo z tablic numpy, odczytać klatki, wyrenderować scenę OpenGL do PNG, policzyć
geometrię ścieżek, zbudować napisy `.srt` z danych albo wygenerować dźwięk. Sprawdzone 10.10.2026 (PyAV 18.1.0, moderngl 5.12.0).

## 1. Skład środowiska

Interpreter Pythona 3.13 środowiska `manim` (to samo co polecenie `manim`) z 33 pakietami: manim 0.21.0, numpy 2.5.3,
Pillow 12.3.0, av 18.1.0, moderngl 5.12.0 i moderngl-window, pycairo, ManimPango, scipy, networkx, svgelements,
skia-pathops (import `pathops`, nie `skia_pathops`), pydub 0.25.1, srt 3.5.3, rich, tqdm, watchdog. Nie ma `pip`, matplotlib,
pandas ani `requests`: wykresy to `python-dane`, dane z sieci `python-wiedza`. Wołaj `python-animacja`, nie dowiązanie
do interpretera (uruchomiłoby interpreter bez pakietów).

## 2. Wideo z klatek numpy (PyAV)

`scripts/klatki-numpy.py WYNIK.mp4 50` koduje 50 klatek 640x360 przez `libx264` bez podprocesu `ffmpeg` i odczytuje je z
powrotem (`h264 640 360 25 klatek odczytanych: 50 czas: 2.00 s`). Zasady: wymiary parzyste dla `yuv420p`, koder
opróżniony pętlą `for pakiet in strumien.encode(): wyjscie.mux(pakiet)` (bez tego końcówka klipu przepada),
`thread_type = "AUTO"` przyspiesza dekodowanie, seek to `wejscie.seek(int(sekundy * 1e6))` do najbliższej klatki kluczowej.
Kodery PyAV w tej instalacji: `libx264`, `libx265`, `libsvtav1`, `libvpx-vp9`, `prores_ks`, `gif`, `aac`, `libopus`,
`libmp3lame`; brak `libaom-av1` (lista `av.codecs_available`). Biblioteki PyAV są niezależne od `ffmpeg` z `PATH`:
koder dostępny w jednym nie musi być w drugim. Szersze omówienie PyAV: program `pyav`.

## 3. OpenGL bez ekranu

`scripts/render-egl.py WYNIK.png` rysuje kolorowy trójkąt (moderngl, 320x240) programowo na CPU (Mesa llvmpipe, OpenGL 4.5).
Bez `backend="egl"` moderngl szuka serwera X11 i kończy się `XOpenDisplay: cannot open display`. Bufor ma wiersze od
dołu, więc obraz trzeba odwrócić w pionie. Proste sceny są szybkie, ciężkie shadery wolne (CPU).

## 4. Geometria ścieżek

```python
import pathops as po
suma = po.op(a, b, po.PathOp.UNION)          # a, b: po.Path z moveTo, lineTo, close
from svgelements import Path
Path("M0,0 L100,0 L100,50 Z").length()       # 261.8
```

Unia kwadratów 10x10 i przesuniętego o 5 dała obrys `(0, 0, 15, 15)`. Długość ścieżki SVG wyrównuje tempo animacji
rysowania wielu ścieżek jednocześnie.

## 5. Napisy .srt z danych i dźwięk

```python
import datetime as dt, srt
napisy = [srt.Subtitle(1, dt.timedelta(0), dt.timedelta(seconds=2), "Witaj")]
open("napisy.srt", "w", encoding="utf-8").write(srt.compose(napisy))
```

Zawsze `encoding="utf-8"`; `srt.sort_and_reindex` porządkuje i numeruje. Dalszą obróbkę gotowych plików (przesunięcia,
dryf, duplikaty, napisy dwujęzyczne) robi program `srt`. Dźwięk: `pydub.generators.Sine(880).to_audio_segment(duration=500)`
i `.export("ton.mp3", format="mp3")` — pydub woła `ffmpeg` z `PATH` (wersja 9.0.2); w scenie Manim dźwięk dodaje
`self.add_sound("ton.mp3")`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-animacja` · danaco-id-1154 · plik `references/klatki-grafika-dzwiek.md`
