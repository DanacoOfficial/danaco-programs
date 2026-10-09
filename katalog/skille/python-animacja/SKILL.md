---
name: python-animacja
description: "Interpreter Pythona 3.13 środowiska „animacja” (polecenie python-animacja) — to samo środowisko co manim 0.21. Ma numpy, Pillow, PyAV (kodowanie i dekodowanie wideo oraz dźwięku w procesie), moderngl (OpenGL bez ekranu przez EGL), pycairo, pydub, srt z poleceniami srt-*, svgelements, skia-pathops. Sięgaj po ten skill przy własnym skrypcie — sceny Manim renderowane z kodu w wariantach, GIF i przezroczyste kadry, wzory MathTex mimo braku standalone.cls, wideo z klatek numpy, odczyt klatek, dźwięk, render OpenGL do PNG, napisy .srt z danych. Do renderowania scen z linii poleceń służy skill manim."
---

# python-animacja — środowisko Pythona pod Manim (PyAV, moderngl, numpy, srt)

## 1. Do czego i kiedy

To **nie jest osobny program**, tylko interpreter Pythona 3.13.15 środowiska
`/danaco-nexus/danaco-programs/wideo/manim/srodowisko`, z którego polecenie `manim` (skill **`manim`**) importuje
pakiet `manim` 0.21.0. `python-animacja` daje dostęp do tych samych 33 pakietów z własnego
skryptu, gdy potrzeba więcej kontroli niż `manim render plik.py Klasa`:
- wiele wariantów tej samej sceny w pętli (różne liczby, nazwy klientów, języki) — przepis 3;
- wideo generowane klatka po klatce z numpy i kodowane PyAV bez podprocesu `ffmpeg` — przepis 5;
- odczyt klatek z wideo do numpy (analiza, miniatury) — przepis 6;
- krótkie efekty dźwiękowe i konwersje audio — przepis 7;
- render OpenGL bez ekranu (shader, prosta scena 3D) do PNG — przepis 8;
- geometria wektorowa: unie/przecięcia ścieżek, długość i obrys ścieżek SVG — przepis 9;
- napisy `.srt` budowane z danych i poprawiane poleceniami `srt-*` — przepisy 10–11.

### Kiedy NIE (alternatywy na serwerze)

| Potrzeba | Użyj | Dlaczego |
|---|---|---|
| Render sceny z linii poleceń, podgląd, jakości | skill `manim` | gotowe CLI |
| Filtry, montaż, normalizacja głośności, napisy wypalane | `ffmpeg9` (skill `ffmpeg-9`), `ffmpeg-normalize` | pełny zestaw filtrów FFmpeg 9 |
| Animacje Lottie do stron | `python-lottie` | inny format docelowy |
| Grafika 3D, rendering fotorealistyczny | `blender`, `python-bpy`, `python-3d` | pełne silniki 3D |
| Obróbka zdjęć, rastrowe efekty | `python-obrazy`, `magick`, `vips` | lżejsze i bogatsze w filtry |
| Wykresy do raportu (statyczne) | `python-dane` (matplotlib/plotly) | tu nie ma matplotlib ani pandas |
| HTTP, dane zewnętrzne | `python-wiedza` | tu nie ma `requests` |
| Mowa, lektor | `python-lektor-*`, `python-mowa` | modele głosu |

## 2. Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/python-animacja` — `exec …/srodowisko/bin/python "$@"` (dowiązanie uruchamiałoby interpreter bez pakietów: Python szuka `pyvenv.cfg` obok wywołanego pliku) |
| Interpreter | `/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/python` (bazowy CPython z `uv` 0.12.13, `include-system-site-packages = false`) |
| Polecenia środowiska (w `PATH` przez `sciezki.sh`) | `manim`, `manimce`, `srt` i `srt-deduplicate`, `srt-fixed-timeshift`, `srt-linear-timeshift`, `srt-lines-matching`, `srt-mux`, `srt-normalise`, `srt-play`, `srt-process`, `watchmedo`, `pyav`, `markdown-it`, `pygmentize`, `f2py` |
| Rejestr | `srodowisko-animacja.json` (polecenia `srt-*`, `manimce`, `watchmedo`), `narzedzia-danaco.json` („python (animacja)”) |
| README | `/danaco-nexus/danaco-programs/wideo/manim/README.md` |
| LaTeX (dla `MathTex`) | `/usr/bin/latex`, `/usr/bin/dvisvgm`; pakiety `texlive-base`, `texlive-latex-base` 2025 — **bez** `standalone.cls` i `preview.sty` (przepis 2) |
| FFmpeg | PyAV ma własne biblioteki (libavcodec 62); osobno w `PATH`: `ffmpeg` 9.0.2 (= `ffmpeg9`) |

Brak `pip` (`No module named pip`). Listę pakietów wypisuj przez `importlib.metadata` (przepis 1),
dodatkowe pakiety — we własnym środowisku `uv` (skill `python-narzedzia`, przepis 11).

## 3. Zawartość środowiska — 33 pakiety

| Pakiet | Wersja | Do czego |
|---|---|---|
| `manim` | 0.21.0 | silnik animacji (skill `manim`) |
| `numpy` | 2.5.3 | tablice; klatki jako `(wys, szer, 3)` uint8 |
| `pillow` | 12.3.0 | obrazy rastrowe |
| `av` (PyAV) | 18.1.0 | kodowanie/dekodowanie wideo i dźwięku w procesie Pythona |
| `moderngl` / `moderngl-window` | 5.12.0 / 3.1.1 | OpenGL z Pythona (renderer `--renderer=opengl`, własne shadery) |
| `glcontext`, `pyglet` 2.1.16, `pyglm` 2.8.3, `screeninfo` | — | kontekst GL, okna, matematyka 3D |
| `pycairo` | 1.29.1 | rysowanie 2D (domyślny renderer Manim) |
| `ManimPango` | 0.6.1 | tekst przez Pango (`Text(...)`, polskie znaki) |
| `scipy` | 1.18.1 | interpolacja, optymalizacja |
| `networkx` | 3.6.1 | grafy (animowane diagramy) |
| `mapbox_earcut`, `isosurfaces` | 2.1.0 / 0.1.2 | triangulacja wielokątów, powierzchnie izo |
| `svgelements` | 1.9.6 | parsowanie ścieżek SVG |
| `skia-pathops` | 0.9.2 | operacje boolowskie na ścieżkach — **import `pathops`**, nie `skia_pathops` |
| `pydub` | 0.25.1 | dźwięk (używa `ffmpeg` z `PATH`), `audioop-lts` jako zastępstwo modułu usuniętego w 3.13 |
| `srt` | 3.5.3 | napisy `.srt` |
| `rich` 15.0.0, `tqdm` 4.70.1, `click`, `cloup` | — | wyjście terminala, paski postępu, CLI |
| `watchdog` | 6.0.0 | obserwacja plików (`watchmedo`) |
| `beautifulsoup4`, `soupsieve`, `markdown-it-py`, `mdurl`, `Pygments`, `decorator`, `typing_extensions` | — | pomocnicze |

## 4. Pliki tymczasowe i cache

- **Manim domyślnie zapisuje do `./media` w bieżącym katalogu** (`config.media_dir = ./media`,
  `tex_dir = {media_dir}/Tex`, `text_dir = {media_dir}/texts`). W skryptach zawsze ustawiaj
  `media_dir` w `$TMPDIR` (np. `"$TMPDIR/animacja"`), a do projektu kopiuj tylko gotowy plik.
  Struktura: `videos/480p15/nazwa.mp4` (+ `partial_movie_files/`), `images/`, `Tex/`, `texts/`.
- `disable_caching: True` wyłącza cache fragmentów (`partial_movie_files` i tak powstaje).
- Pliki robocze PyAV/pydub/moderngl — `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`; nic w `~`.
- Brak katalogu `~/.config/manim` — konfigurację podawaj w kodzie (`tempconfig`) albo w pliku
  `manim.cfg` w katalogu projektu.

## 5. Przepisy krok po kroku (sprawdzone na serwerze 29.09.2026)

Przygotowanie: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; mkdir -p "$TMPDIR/anim" && cd "$TMPDIR/anim"`.

### Przepis 1. Co jest w środowisku
```bash
python-animacja -c "import importlib.metadata as m; print(sorted((d.metadata['Name'], d.version) for d in m.distributions()))"
manim checkhealth      # latex i dvisvgm: PASSED (ale patrz przepis 2)
```

### Przepis 2. Scena z kodu, polski tekst i wzór `MathTex` mimo braku `standalone.cls`
`manim checkhealth` zgłasza zdrową instalację, ale domyślny szablon LaTeX Manima zaczyna się od
`\documentclass[preview]{standalone}`, a tej klasy nie ma w zainstalowanym TeX Live. Objaw:
`ValueError: latex error converting to dvi`, a w logu `media/Tex/*.log`:
`! LaTeX Error: File 'standalone.cls' not found.` Obejście (sprawdzone — wzór renderuje się
poprawnie): własny szablon z klasą `article`.
```python
import sys
from manim import *
szablon = TexTemplate(documentclass=r"\documentclass{article}",
                      preamble=r"\usepackage{amsmath}\usepackage{amssymb}\pagestyle{empty}")

class Tytul(Scene):
    def construct(self):
        t = Text("Zażółć gęślą jaźń", font_size=48)
        wz = MathTex(r"\int_0^1 x^2\,dx = \tfrac{1}{3}", tex_template=szablon).next_to(t, DOWN)
        self.play(Write(t)); self.play(FadeIn(wz, shift=UP)); self.wait(0.5)

if __name__ == "__main__":
    with tempconfig({"quality": "low_quality", "media_dir": sys.argv[1], "output_file": "tytul",
                     "disable_caching": True, "verbosity": "WARNING"}):
        s = Tytul(); s.render()
        print(s.renderer.file_writer.movie_file_path)
```
```bash
python-animacja scena.py "$TMPDIR/anim/media"
# …/media/videos/480p15/tytul.mp4 — h264, 854×480, 15 kl/s, 3,47 s; cały proces 0,64 s
```
Szablon można ustawić globalnie: `config.tex_template = szablon` przed tworzeniem obiektów. Pakiety
spoza `amsmath`/`amssymb` sprawdzaj `kpsewhich nazwa.sty` — wiele (np. `standalone`, `preview`) nie
jest zainstalowanych. Alternatywa bez LaTeX-a: wzór do SVG przez `typst`/`tectonic`, potem `SVGMobject`.

### Przepis 3. Warianty sceny w pętli, GIF i przezroczysty kadr
```python
import sys
from manim import *

class Licznik(Scene):
    def __init__(self, kwota, **kw):
        self.kwota = kwota; super().__init__(**kw)
    def construct(self):
        v = ValueTracker(0)
        n = always_redraw(lambda: Text(f"{v.get_value():,.0f} zł".replace(",", " "), font_size=72))
        self.add(n); self.play(v.animate.set_value(self.kwota), run_time=1.5); self.wait(0.3)

wspolne = {"quality": "low_quality", "media_dir": sys.argv[1], "disable_caching": True,
           "verbosity": "ERROR", "progress_bar": "none"}
for kwota in (12500, 98000):
    with tempconfig({**wspolne, "output_file": f"licznik_{kwota}"}):
        Licznik(kwota).render()
with tempconfig({**wspolne, "output_file": "licznik_gif", "format": "gif"}):
    Licznik(500).render()
with tempconfig({**wspolne, "output_file": "kadr", "save_last_frame": True, "transparent": True}):
    Licznik(700).render()
```
Wynik (1,8 s łącznie): `videos/480p15/licznik_12500.mp4`, `licznik_98000.mp4`, `licznik_gif.gif`,
`images/kadr.png` (RGBA 854×480, piksel tła `(0, 0, 0, 0)` — przezroczysty). `tempconfig` przywraca
konfigurację po wyjściu z bloku, więc warianty się nie mieszają.

### Przepis 4. Jakość renderu a czas
`"quality"`: `low_quality` (480p15), `medium_quality` (720p30), `high_quality` (1080p60),
`production_quality` (1440p60), `fourk_quality` (2160p60). Scena z przepisu 2: 480p15 — 0,64 s,
1080p60 — 2,2 s (katalog `videos/1080p60`). Szkicuj w `low_quality`, finał renderuj raz.

### Przepis 5. Wideo z klatek numpy przez PyAV (bez podprocesu)
```python
import av, numpy as np
with av.open("klip.mp4", mode="w") as out:
    s = out.add_stream("libx264", rate=25, options={"crf": "20", "preset": "veryfast"})
    s.width, s.height, s.pix_fmt = 640, 360, "yuv420p"
    for i in range(50):
        a = np.zeros((360, 640, 3), np.uint8); a[:, :(i * 13) % 640] = (30, 120, 220)
        for p in s.encode(av.VideoFrame.from_ndarray(a, format="rgb24")):
            out.mux(p)
    for p in s.encode():          # opróżnienie kodera — bez tego końcówka klipu przepada
        out.mux(p)
```
50 klatek 640×360 — 0,15 s, plik 13 KB. Dostępne kodery PyAV (sprawdzone `av.codecs_available`):
`libx264`, `libx265`, `libsvtav1`, `libvpx-vp9`, `prores_ks`, `png`, `gif`, `aac`, `libopus`,
`libmp3lame`; brak `libaom-av1` i `h264_vaapi` (serwer bez GPU — `hevc_nvenc` jest w liście, ale nie
zadziała). Szerokość i wysokość dla `yuv420p` muszą być parzyste.

### Przepis 6. Odczyt klatek do numpy
```python
import av
with av.open("klip.mp4") as inp:
    v = inp.streams.video[0]; v.thread_type = "AUTO"      # dekodowanie wielowątkowe
    print(v.codec_context.name, v.width, v.height, v.average_rate, v.frames, inp.duration / 1e6)
    # h264 640 360 25 50 2.0
    for f in inp.decode(v):
        a = f.to_ndarray(format="rgb24")                   # (360, 640, 3); f.time — sekunda klatki
```
Do pojedynczej klatki w konkretnym miejscu: `inp.seek(int(sekunda * 1e6))` (skok do najbliższej
klatki kluczowej), potem dekoduj do żądanego `f.time`.

### Przepis 7. Dźwięk: ton, WAV, MP3
```python
from pydub import AudioSegment
from pydub.generators import Sine
(Sine(880).to_audio_segment(duration=500) - 6).export("ton.mp3", format="mp3", bitrate="128k")
seg = AudioSegment.from_wav("ton.wav"); print(len(seg), seg.frame_rate)     # 1000 ms, 48000
```
`pydub` wywołuje `ffmpeg` z `PATH` (9.0.2) — bez `sciezki.sh` eksport MP3 się nie uda. Czysty WAV
można też zapisać PyAV (`add_stream("pcm_s16le", rate=48000, layout="mono")` i
`av.AudioFrame.from_ndarray(x, format="s16", layout="mono")` z tablicą kształtu `(1, n)`).
Dźwięk do klipu Manim: `self.add_sound("ton.mp3")` w `construct`.

### Przepis 8. OpenGL bez ekranu — EGL i zapis do PNG
```python
import moderngl, numpy as np
from PIL import Image
ctx = moderngl.create_standalone_context(backend="egl")     # bez backend= → XOpenDisplay: cannot open display
print(ctx.info["GL_VERSION"], ctx.info["GL_RENDERER"])      # 4.5 (Core Profile) Mesa 26.0.8… llvmpipe (LLVM 21.1.8, 256 bits)
prog = ctx.program(
    vertex_shader="#version 330\nin vec2 p; in vec3 c; out vec3 k; void main(){ gl_Position=vec4(p,0,1); k=c; }",
    fragment_shader="#version 330\nin vec3 k; out vec4 f; void main(){ f=vec4(k,1); }")
v = np.array([-0.8,-0.8,1,0,0,  0.8,-0.8,0,1,0,  0,0.8,0,0,1], dtype="f4")
vao = ctx.vertex_array(prog, [(ctx.buffer(v.tobytes()), "2f 3f", "p", "c")])
fbo = ctx.simple_framebuffer((320, 240)); fbo.use(); ctx.clear(1, 1, 1); vao.render()
Image.frombytes("RGB", fbo.size, fbo.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save("trojkat.png")
```
Renderowanie programowe (llvmpipe, CPU): proste sceny szybko, ciężkie shadery wolno. Obraz z
bufora trzeba odwrócić w pionie (OpenGL liczy wiersze od dołu).

### Przepis 9. Geometria ścieżek: unia kształtów i długość ścieżki SVG
```python
import pathops as po                     # pakiet skia-pathops
a = po.Path(); a.moveTo(0, 0); a.lineTo(10, 0); a.lineTo(10, 10); a.lineTo(0, 10); a.close()
b = po.Path(); b.moveTo(5, 5); b.lineTo(15, 5); b.lineTo(15, 15); b.lineTo(5, 15); b.close()
print(po.op(a, b, po.PathOp.UNION).bounds)            # (0.0, 0.0, 15.0, 15.0)
from svgelements import Path
p = Path("M0,0 L100,0 L100,50 Z"); print(round(p.length(), 2), p.bbox())   # 261.8 (0.0, 0.0, 100.0, 50.0)
```
Długość ścieżki przydaje się do równego tempa animacji rysowania (`Create`) wielu ścieżek.

### Przepis 10. Napisy `.srt` z danych
```python
import srt, datetime as dt
subs = [srt.Subtitle(index=1, start=dt.timedelta(seconds=0), end=dt.timedelta(seconds=2), content="Witaj"),
        srt.Subtitle(index=2, start=dt.timedelta(seconds=2), end=dt.timedelta(seconds=4), content="świecie")]
open("napisy.srt", "w", encoding="utf-8").write(srt.compose(subs))
wczytane = list(srt.parse(open("napisy.srt", encoding="utf-8").read()))
```
`srt.sort_and_reindex(subs)` porządkuje i numeruje od nowa; zawsze podawaj `encoding="utf-8"`.

### Przepis 11. Poprawki napisów z linii poleceń
```bash
srt-fixed-timeshift --seconds 1.5 --input napisy.srt --output napisy+1,5s.srt   # przesunięcie o 1,5 s
srt-linear-timeshift --from-start … --to-start … --from-end … --to-end …        # rozjazd narastający (inne FPS)
srt deduplicate -i napisy.srt -o bez-duplikatow.srt
srt lines-matching -f 'lambda t: "Danaco" in t' -i napisy.srt                  # filtr wierszy
```
`srt` bez argumentów wypisuje podkomendy: `deduplicate`, `fixed-timeshift`, `linear-timeshift`,
`lines-matching`, `mux`, `normalise`, `play`, `process`. Opcja `--inplace` nadpisuje plik.

### Przepis 12. Automatyczny ponowny render przy zapisie pliku
```bash
watchmedo shell-command -p '*.py' -c 'python-animacja scena.py "$TMPDIR/anim/media"' -W .
```
`-W` (`--drop`) ignoruje zapisy wykonane w trakcie trwającego renderu, `-w` (`--wait`) czeka na jego
zakończenie — obie opcje zapobiegają kilku renderom naraz. `-R` obserwuje podkatalogi rekurencyjnie.
To narzędzie do pracy interaktywnej, nie do zadań wsadowych.

### Przepis 13. Co potrafi FFmpeg wbudowany w PyAV
```bash
pyav --version      # PyAV v18.1.0, libavcodec 62.28.102, konfiguracja kompilacji, licencja bibliotek
pyav --codecs       # pełna lista koderów i dekoderów (to samo co av.codecs_available)
pyav --hwdevices    # cuda, qsv, drm, amf — typy wkompilowane; serwer nie ma GPU, więc ich nie używaj
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact klip.mp4
```
Biblioteki PyAV są niezależne od `ffmpeg` (9.0.2) w `PATH` — koder dostępny w
jednym nie musi być dostępny w drugim; sprawdzaj w tym, którego faktycznie używasz.

## 6. Integracja z innymi programami serwera

- **`manim` (CLI):** te same klasy scen; skrypt z `tempconfig` przydaje się przy wariantach, CLI
  przy pojedynczych scenach i podglądzie.
- **`ffmpeg9`:** łączenie klipów, dźwięk, napisy wypalane (`-vf subtitles=napisy.srt`), kodowanie do
  publikacji (`-c:v libx264 -pix_fmt yuv420p -movflags +faststart`); `ffprobe` do kontroli wyniku.
- **`typst`, `tectonic`:** wzory i tabele do SVG/PDF, gdy potrzebny pakiet LaTeX-a, którego brak.
- **`python-lektor-*`:** lektor do animacji; dźwięk dodaj `self.add_sound()` albo `ffmpeg9`.
- **`gifski`:** wysokiej jakości GIF z klatek PNG (lepsza paleta niż `format: gif` Manima).
- **`rsvg-convert`, `potrace`:** SVG → PNG i wektoryzacja logotypów do `SVGMobject`.

## 7. Wydajność

- Import `manim` ~0,45 s (wielowątkowo), `scipy` ~0,5 s; krótkie skrypty bez Manima startują szybciej.
- Renderer Cairo skaluje się z liczbą pikseli i klatek: 480p15 → 1080p60 to ~3,5× dłużej na prostej scenie.
- PyAV: kodowanie 50 klatek 640×360 x264 `veryfast` — 0,15 s; `preset` i `crf` decydują o czasie i
  rozmiarze. Dekodowanie przyspiesza `thread_type = "AUTO"`.
- Warianty w pętli w jednym procesie oszczędzają czas startu i importów.
- `always_redraw` z `Text` przebudowuje tekst w każdej klatce przez Pango — przy długich scenach
  używaj `DecimalNumber` (szybsze) albo mniejszej liczby klatek.
- Ciężkie rendery (4K, setki wariantów) uruchamiaj z `nice -n 10`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValueError: latex error converting to dvi`, w logu `standalone.cls' not found` | brak klasy `standalone` w TeX Live | szablon `article` (przepis 2) |
| `Exception (standalone) XOpenDisplay: cannot open display` | domyślny backend moderngl szuka X11 | `create_standalone_context(backend="egl")` |
| `ModuleNotFoundError: No module named 'skia_pathops'` | nazwa modułu to `pathops` | `import pathops` |
| `media/` pojawia się w projekcie | domyślny `media_dir = ./media` | `media_dir` w `$TMPDIR` |
| Brak końcówki wideo z PyAV | koder nieopróżniony | `for p in s.encode(): out.mux(p)` przed zamknięciem |
| Błąd kodera przy nieparzystym rozmiarze | `yuv420p` wymaga parzystych wymiarów | zaokrąglij do parzystych |
| `pydub` nie eksportuje MP3 / `Couldn't find ffmpeg` | brak `ffmpeg` w `PATH` | `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` |
| Obraz z `fbo.read()` do góry nogami | układ wierszy OpenGL | `transpose(Image.FLIP_TOP_BOTTOM)` |
| Krzaki zamiast polskich liter w `.srt` | zapis bez kodowania | `encoding="utf-8"` |
| `ModuleNotFoundError: pandas/requests/matplotlib` | inne środowisko domenowe | `python-dane`, `python-wiedza` |
| `No module named pip` | środowisko bez pip | własne środowisko `uv` |
| Warianty „przejmują” ustawienia poprzednich | `config` zmieniany globalnie | `with tempconfig({...}):` |

## 9. Checklista

- [ ] Uruchamiam przez `python-animacja` po wczytaniu `sciezki.sh` (dla `ffmpeg` w `PATH`).
- [ ] `media_dir` i pliki robocze w `$TMPDIR`; do projektu kopiuję tylko wynik.
- [ ] `MathTex`/`Tex` z szablonem `article`; pakiety LaTeX-a sprawdzone `kpsewhich`.
- [ ] Szkic w `low_quality`, finał w docelowej jakości.
- [ ] PyAV: parzyste wymiary, `yuv420p`, opróżniony koder; wynik sprawdzony `ffprobe`.
- [ ] moderngl zawsze z `backend="egl"`.
- [ ] Napisy w UTF-8; przesunięcia czasu poleceniami `srt-*`.
- [ ] Wideo do sieci przekodowane `ffmpeg9` z `+faststart`.

## 10. Ścieżka nauki

1. **Orientacja:** przepis 1, sekcje 2–4 (co jest, gdzie zapisuje, czego brakuje).
2. **Manim z kodu:** przepis 2 (scena, tekst, wzór), przepis 4 (jakości), potem skill `manim`.
3. **Automatyzacja:** przepis 3 — warianty, GIF, przezroczyste kadry.
4. **Wideo bez Manima:** przepisy 5–6 (PyAV), potem 7 (dźwięk).
5. **Grafika niskopoziomowa:** przepis 8 (moderngl, shadery), przepis 9 (ścieżki).
6. **Napisy:** przepisy 10–11, połączenie z `ffmpeg9`.
7. **Zaawansowane:** własne klasy `Mobject`, renderer OpenGL Manima, seek i analiza klatek PyAV,
   pętla pracy z `watchmedo` (przepis 12).

## 11. Licencje

`manim` (MIT), `numpy`/`scipy`/`networkx` (BSD-3-Clause), `Pillow` (MIT-CMU), `av` (BSD-3-Clause;
dołączone biblioteki FFmpeg według `pyav --version`: „library license: LGPL version 3 or later”), `moderngl` (MIT), `pycairo` (LGPL-2.1/MPL-1.1),
`ManimPango` (MIT), `skia-pathops` (BSD-3-Clause), `svgelements` (MIT), `pydub` (MIT), `srt` (MIT),
`rich`/`tqdm` (MIT), `watchdog` (Apache-2.0). Wszystkie pozwalają na użycie komercyjne wyników.
