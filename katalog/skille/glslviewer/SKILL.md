---
name: glslviewer
description: "Renderuje shadery GLSL (fragment/vertex, opcjonalnie z geometrią 3D) do PNG albo sekwencji klatek bez okna, silnikiem OpenGL programowym Mesa llvmpipe — tła generatywne marki, gradienty bez pasm, faktury szumowe (fbm, zawijanie dziedziny), bezszwowe pętle animowane do wideo. Obejmuje też `eglinfo`, diagnostykę środowiska EGL/OpenGL bez GPU, na którym opiera się `glslViewer` i inne programy renderujące bez ekranu (WebGL w Chromium, render 3D). Sięgaj po `glslViewer`, gdy potrzebna jest proceduralna grafika generowana kodem shaderowym (nie zdjęciem/wektorem); po `eglinfo`, gdy program oparty na OpenGL/WebGL headless nie renderuje i trzeba sprawdzić środowisko graficzne serwera."
---

# glslviewer — grafika proceduralna z shaderów GLSL (+ eglinfo)

## 1. Kiedy po to sięgać

| Zadanie | Wybór |
|---|---|
| tło marki: gradient, szum, faktura, „aurora”, siatka — w dowolnej rozdzielczości | **glslViewer** |
| bezszwowa pętla animowana (tło strony, ekran powitalny, wideo) | **glslViewer** `sequence` + `ffmpeg9` |
| efekt na istniejącym obrazie (zniekształcenie, kolorowanie, ziarno) | glslViewer z teksturą `u_tex0` |
| animacja z tekstem/UI/danymi | `scena-wideo`/`hyperframes` (JS) |
| scena 3D z materiałami i światłem | `blender-produkt`, `blenderproc` |
| proste gradienty liniowe do CSS/SVG | CSS `linear-gradient` w `oklch` — bez renderu |
| „czy OpenGL na serwerze w ogóle działa?” | `EGL_PLATFORM=surfaceless eglinfo -B` |

Wersje: `glslViewer` 3.5.2 (`/danaco-nexus/danaco-programs/bin/glslViewer`), `eglinfo` z Mesa 26.0.8
(`/usr/bin/eglinfo`). Render programowy: llvmpipe (LLVM 21, 256 bit), OpenGL 4.5 core, bez GPU.

## 2. Uruchamianie — reguły, bez których wynik jest zły

```bash
env -u DISPLAY glslViewer tlo.frag --headless -w 1920 -h 1080 -E screenshot,tlo.png
```
1. **Zawsze `--headless` i `env -u DISPLAY`**; `--version`/`--help` nie kończą procesu — `timeout 10`.
2. **Błąd kompilacji shadera nie zmienia kodu wyjścia (0)**, a zrzut i tak powstaje (jednolity kolor).
   Sprawdzaj wyjście: `… 2>&1 | /usr/bin/grep -i "error"` → musi być puste.
3. **Brakujący plik `.frag` też daje kod 0** — program tworzy domyślny shader o tej nazwie i go renderuje.
   Przed wywołaniem: `test -f tlo.frag || exit 1`.
4. **`-D` przyjmuje tylko flagi** (`-DDITHER` → `#define DITHER`). `-DOKRES=2.0` daje
   `#define OKRES=2.0` → błąd składni (sprawdzone). Parametry liczbowe: `#ifndef`/`#define` w pliku
   i warianty pliku (`sed`), albo flagi wybierające gałąź `#ifdef`.
5. **`sequence` zapisuje klatki do bieżącego katalogu** jako `00000.png, 00001.png…`;
   `-E save,…` nie zmienia tej ścieżki. Uruchamiaj w katalogu docelowym: `cd klatki && glslViewer ../x.frag …`.
6. Dwa `-E screenshot` w jednym wywołaniu → zapisuje się tylko ostatni.
7. Tekstury z plików są odwrócone w pionie, jeśli nie podasz `-vFlip` przed nimi (przepis 4).

## 3. Wydajność (zmierzone 02.10.2026, 32 rdzenie)

| Zadanie | Czas |
|---|---|
| prosty shader, 640×360 albo 3840×2160, jedna klatka | 0,61–0,64 s (start procesu dominuje) |
| szum fbm 8 oktaw + zawijanie dziedziny, 3840×2160 | 0,73 s |
| sekwencja 121 klatek 640×360 | 2,6 s (~17 ms/klatkę) |
| sekwencja 30 klatek 4K fbm8 | 2,1 s; z `LP_NUM_THREADS=8` 2,7 s, 102 MB PNG |

Wnioski: renderuj od razu w docelowej rozdzielczości; wiele klatek zawsze jedną `sequence`, nie pętlą
wywołań. Na serwerze współdzielonym ogranicz wątki llvmpipe: `LP_NUM_THREADS=8` i `nice -n 19`.
Shadery z raymarchingiem (setki kroków na piksel) skalują się już z liczbą pikseli — test w 640×360.

## 4. Wiedza: co odróżnia dobre tło proceduralne

### Pasmowanie (banding) — najczęstsza wada gradientów
8 bitów na kanał to 256 poziomów; ciemny, mało kontrastowy gradient ma ich kilkadziesiąt na całej
szerokości. Pomiar (`references/gradient.frag`, #0A0D1A → #1A1438, 3840 px):

| Wariant | Kolorów | Najszersze pasmo | PNG |
|---|---|---|---|
| zwykły `mix` | 46 | **126 px** (widoczne schody na ekranie 4K) | 30 KB |
| `-DDITHER` (±0,5 LSB szumu) | 104 | 19 px (pasm nie widać) | 796 KB |

Zasada: **ciemne i subtelne gradienty zawsze z ditheringiem**
(`c += (hash(gl_FragCoord.xy) - 0.5) / 255.0;`). Koszt: PNG ~26× większy (szum słabo się kompresuje)
— do WWW eksportuj do AVIF/WebP z jakością ≥ 80 albo JPEG q 90 (stratna kompresja zachowuje szum lepiej
niż wygładza go z powrotem); w wideo dodaj `-tune grain` lub wyższy bitrate, inaczej koder usunie
dithering i pasma wrócą.

### Przestrzeń mieszania kolorów
`mix()` na wartościach sRGB to mieszanie w przestrzeni nieliniowej. Pomiar środka gradientu #0057B8 →
#FFD100 (niebieski → żółty marki):

| Mieszanie | Środek | L* | C* (nasycenie) |
|---|---|---|---|
| sRGB `mix` | #80945C | 58,5 | 32,2 (zieleń oliwkowa) |
| OKLab (`-DOKLAB` w `gradient.frag`) | #889A92 | 62,0 | **8,3** (szarość) |

Kolory dopełniające (niebieski–żółty, czerwony–zielony) w OKLab przechodzą przez **szarość**, w sRGB —
przez brudny kolor pośredni. Żadne nie jest dobre: dla par dopełniających **dodaj kolor pośredni**
(np. turkus lub fiolet marki) albo interpoluj odcień (OKLCH). OKLab sprawdza się dla par o podobnym
odcieniu (jasny ↔ ciemny tego samego koloru) — równomierna jasność bez „dziury” w środku.

### Szum i faktura
- Wartościowy szum (`szum()` w `references/fbm.frag`) + **fbm** (suma oktaw: częstotliwość ×2,02,
  amplituda ×0,5) daje naturalną fakturę; 4–6 oktaw wystarcza do teł, 8 — do zbliżeń.
- **Zawijanie dziedziny** (`fbm(p + fbm(p))`) daje płynne, organiczne smugi („aurora”, marmur).
- Mnożnik 2,02 zamiast 2,0 rozbija powtarzalność oktaw (widoczna siatka przy dokładnie 2,0).
- Hash `fract(sin(dot(...))*43758.5453)` jest wystarczający na CPU/llvmpipe; na niektórych GPU daje
  artefakty przy dużych współrzędnych — trzymaj współrzędne małe (`st*3.0`, nie piksele).

### Paleta
Kolory z księgi znaku (skill `tokeny-projektowe`) wpisuj jako `vec3` w sRGB (0–1: `#7C5CFF` →
`vec3(0.486, 0.361, 1.0)`). Tło za tekstem: sprawdź kontrast tekstu na najjaśniejszym i najciemniejszym
miejscu tła (APCA/WCAG — skill `narzedzia-koloru-i-tekstur`).

## 5. Przepisy

**1. Tło marki w 4K (szum z zawijaniem dziedziny)**
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/glslviewer/references
cp $R/fbm.frag tlo.frag                 # edytuj kolory w mix(...)
env -u DISPLAY glslViewer tlo.frag --headless -w 3840 -h 2160 -E screenshot,tlo_4k.png 2>&1 | /usr/bin/grep -i error
```
Oktawy: domyślnie 6 (`#ifndef OKTAWY`); `-DOKTAWY` nie zadziała z wartością — zmień `#define` w pliku.

**2. Gradient bez pasm**
```bash
cp $R/gradient.frag g.frag              # kolory a, b w main()
env -u DISPLAY glslViewer g.frag -DDITHER -DOKLAB --headless -w 3840 -h 2160 -E screenshot,gradient.png
magick gradient.png -format "%k kolorów\n" info:
```

**3. Bezszwowa pętla wideo**
Pętla jest bezszwowa, gdy każdy element ruchu jest funkcją okresową fazy `a = 2π·fract(u_time/OKRES)`
(`sin(a)`, `cos(a)`, ruch po okręgu w przestrzeni szumu: `szum(p + vec2(cos(a), sin(a)))`).
Liniowe `u_time` (przesuw `p + u_time`) **nie zapętla się**.
```bash
mkdir -p klatki && cd klatki
env -u DISPLAY nice -n 19 glslViewer ../petla.frag --headless -w 1920 -h 1080 -E "sequence,0,4,30" 2>&1 | /usr/bin/grep -i error
ls | wc -l                      # 121 (dla 0,4,30) — ostatnia klatka = t=4 s = klatka 0
magick compare -metric AE 00000.png 00120.png null:   # 0 → okres się domyka
cd .. && ffmpeg9 -y -framerate 30 -i klatki/%05d.png -frames:v 120 -c:v libx264 -pix_fmt yuv420p -crf 18 petla.mp4
```
Sprawdzone 02.10.2026 (`references/petla.frag`, okres 4 s): 121 plików, klatka 120 identyczna z 0,
klatka 60 (pół okresu) różna w 100% pikseli. `-frames:v 120` odcina zdublowaną ostatnią klatkę —
inaczej przy zapętleniu w odtwarzaczu widać „przystanek”.
Uwaga: liczba plików nie zawsze wynosi (B−A)·fps+1 — `0,1,10` dało 10 plików, `0,1,30` — 30, a `0,2,30`
i `0,4,30` — 61 i 121 (zaokrąglenia). **Zawsze licz pliki** i bierz dokładnie `OKRES·fps` pierwszych.

**4. Efekt na obrazie (tekstura)**
```glsl
uniform sampler2D u_tex0; uniform vec2 u_resolution;
void main(){ vec2 st = gl_FragCoord.xy / u_resolution;
  vec3 c = texture2D(u_tex0, st).rgb; gl_FragColor = vec4(1.0 - c, 1.0); }
```
```bash
env -u DISPLAY glslViewer efekt.frag -vFlip zdjecie.png --headless -w 1600 -h 900 -E screenshot,wynik.png
```
**Bez `-vFlip` (przed plikiem obrazu) wynik jest odwrócony do góry nogami** — sprawdzone 02.10.2026:
shader kopiujący teksturę dał na górze kolor, który w źródle był na dole. `-vFlip` działa na
wszystkie tekstury podane po nim. Plik obrazu jako argument = kolejne `u_tex0`, `u_tex1`…; własna
nazwa: `-u_logo logo.png`. Ustaw `-w/-h` w proporcjach obrazu, inaczej się rozciągnie. Obrazy
16-bitowe są wczytywane poprawnie (zapis wyniku 8-bit).

**5. Geometria 3D z własnym shaderem**
```bash
env -u DISPLAY glslViewer geo.frag geo.vert model.obj --headless -w 800 -h 800 --fxaa -E screenshot,bryla.png
```
glslViewer dostarcza `u_modelViewProjectionMatrix`; `-C mapa.hdr` — mapa środowiska (cubemap; HDRI Poly
Haven: `/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/*.hdr`). Do produktów lepszy
`f3d`/`blender-produkt` — tu tylko efekty stylizowane.

**6. Diagnostyka środowiska OpenGL**
```bash
EGL_PLATFORM=surfaceless eglinfo -B | /usr/bin/grep -E "renderer|version"
# OpenGL core profile renderer: llvmpipe (LLVM 21.1.8, 256 bits)
# OpenGL core profile version: 4.5 (Core Profile) Mesa 26.0.8
```
Bez `EGL_PLATFORM` błędy `eglInitialize failed` dla GBM/Wayland są normalne. Brak `llvmpipe` w wyniku
= zepsute środowisko (zgłoś administratorowi); obecny = problem w konkretnym programie.

## 6. Kontrola wyniku

```bash
… 2>&1 | /usr/bin/grep -i "error"                      # pusto = shader skompilowany
magick wynik.png -format "%wx%h %k kolorów\n" info:      # 1 kolor = shader nie działał
ls klatki | wc -l                                       # liczba klatek
magick compare -metric AE klatki/00000.png klatki/<OKRES·fps>.png null:   # 0 = pętla domknięta
```
Wzrokowo: pasma na gradientach (powiększ ciemne obszary 400%), powtarzalny wzór szumu (kafelkowanie),
mruganie w animacji (zbyt wysoka częstotliwość szumu względem rozdzielczości — aliasing; obniż skalę
albo `--fxaa`).

## 7. Łączenie z innymi programami

- Klatki → `ffmpeg9` (MP4/WebM; do tła strony WebM VP9 `-crf 32 -b:v 0`, bez dźwięku), `gifski`.
- Tło → `cjxl`/`avifenc`/`rimage` (skill `kompresja-obrazow`); tekst na tle — `vips`/`magick` albo
  szablon HTML (`hyperframes`).
- Paleta → skill `tokeny-projektowe`; kontrast → `narzedzia-koloru-i-tekstur` (apca).
- Te same shadery działają w WebGL (three.js `ShaderMaterial`, `scena-wideo`) po zamianie
  `gl_FragColor`/`texture2D` zgodnie z wersją GLSL.

## 8. Licencja

glslViewer: BSD-3-Clause; Mesa (eglinfo): MIT. Shadery w `references/` — własne Danaco. Szum OKLab
(Björn Ottosson) — domena publiczna/MIT. Cudze shadery z Shadertoy mają zwykle CC BY-NC-SA 3.0
(**bez użycia komercyjnego**) — nie kopiuj ich do materiałów klienta bez sprawdzenia licencji.
