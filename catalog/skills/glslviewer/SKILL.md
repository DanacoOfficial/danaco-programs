---
name: glslviewer
description: "glslViewer 3.5.2 renderuje shadery GLSL (fragment i vertex, opcjonalnie z modelem 3D) do PNG albo sekwencji klatek bez okna, silnikiem OpenGL programowym Mesa llvmpipe: tła generatywne marki w 4K, gradienty bez pasm (dithering, mieszanie w OKLab), faktury szumowe (fbm, zawijanie dziedziny), efekty na obrazie przez tekstury, bezszwowe pętle animowane do wideo. Paczka daje skrypty renderuj-shader.sh (wykrywa błędy kompilacji i jednolity obraz) i petla-do-wideo.sh (sprawdza domknięcie pętli). Używaj, gdy potrzebna jest grafika proceduralna z kodu shaderowego: tło strony, ekran powitalny, faktura, animowany gradient. Zdjęcia i wektory to magick i inkscape, sceny 3D blender-produkt, diagnostyka OpenGL eglinfo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0565
  program: glslViewer
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "3.5.2"
---

# glslviewer

glslViewer wykonuje shader na każdym pikselu i zapisuje wynik. Na serwerze działa bez okna i bez GPU (Mesa llvmpipe, OpenGL 4.5 core, LLVM 21):
prosty shader w 4K to 0,6 s, z czego większość to start procesu.

## Kiedy glslViewer, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tło marki: gradient, szum, faktura, aurora, siatka, w dowolnej rozdzielczości | glslViewer |
| bezszwowa pętla animowana (tło strony, ekran powitalny, wideo) | glslViewer `sequence` i `ffmpeg` |
| efekt na istniejącym obrazie (negatyw, zniekształcenie, ziarno) | glslViewer z teksturą `u_tex0` |
| animacja z tekstem, UI i danymi | `hyperframes`, `scena-wideo` |
| scena 3D z materiałami i światłem | `blender-produkt`, `f3d` |
| prosty gradient liniowy do CSS lub SVG | CSS `linear-gradient` w `oklch`, bez renderu |
| „czy OpenGL na serwerze w ogóle działa” | `EGL_PLATFORM=surfaceless eglinfo -B` |

## Reguły, bez których wynik jest zły

Wywołanie: `env -u DISPLAY glslViewer tlo.frag --headless -w 1920 -h 1080 -E screenshot,tlo.png` (`scripts/renderuj-shader.sh` robi to z kontrolą).

1. Zawsze `--headless` i `env -u DISPLAY`; `--version` i `--help` nie kończą procesu, więc `timeout 10`.
2. Błąd kompilacji shadera nie zmienia kodu wyjścia (0), a zrzut i tak powstaje (jednolity kolor): sprawdzaj `2>&1 | grep -i error`.
3. Brakujący plik `.frag` też daje kod 0: program tworzy domyślny shader o tej nazwie. Przed wywołaniem `test -f`.
4. `-D` przyjmuje tylko flagi (`-DDITHER` to `#define DITHER`); `-DOKRES=2.0` daje błąd składni. Parametry liczbowe zmieniaj w pliku.
5. `sequence` zapisuje klatki do bieżącego katalogu jako `00000.png`, `00001.png`, …; uruchamiaj w katalogu docelowym.
6. Dwa `-E screenshot` w jednym wywołaniu: zapisuje się tylko ostatni.
7. Tekstury z plików są odwrócone pionowo bez `-vFlip` podanego przed nimi.

## Przepisy

Shadery wzorcowe leżą w `assets/` (`fbm.frag`, `gradient.frag`, `petla.frag`, `efekt-negatyw.frag`); kopiuj i zmieniaj kolory w `mix(...)`.

### Tło marki: szum z zawijaniem dziedziny

```bash przepis
$SKILL_DIR/scripts/renderuj-shader.sh $SKILL_DIR/assets/fbm.frag tlo.png 640 360
# oczekiwane: OK tlo.png 640x360
```

Oktawy: domyślnie 6 (`#ifndef OKTAWY`). W 4K ten sam przepis to `3840 2160` i 0,7 s. Szczegóły szumu: `references/color-and-banding.md`.

### Gradient bez pasm (dithering)

```bash przepis
$SKILL_DIR/scripts/renderuj-shader.sh $SKILL_DIR/assets/gradient.frag zwykly.png 3840 64
$SKILL_DIR/scripts/renderuj-shader.sh $SKILL_DIR/assets/gradient.frag dither.png 3840 64 -DDITHER
a=$(magick zwykly.png -format %k info:); b=$(magick dither.png -format %k info:)
[ "$b" -gt "$a" ] && echo "dithering dodał kolory"
# oczekiwane: OK zwykly.png 3840x64
# oczekiwane: OK dither.png 3840x64
# oczekiwane: dithering dodał kolory
```

Ciemny gradient ma w 8 bitach kilkadziesiąt poziomów: bez ditheringu najszersze pasmo ma 126 px, z nim 19 px. Koszt: PNG około 26 razy większy,
więc do WWW eksportuj do AVIF lub WebP z jakością co najmniej 80.

### Bezszwowa pętla wideo

```bash przepis
$SKILL_DIR/scripts/petla-do-wideo.sh $SKILL_DIR/assets/petla.frag petla.mp4 4 30 640 360
# oczekiwane: klatek: 121
# oczekiwane: OK
# oczekiwane: 4.000000 s
```

Pętla jest bezszwowa, gdy ruch jest funkcją okresową fazy `a = 2π·fract(u_time/OKRES)` (`sin(a)`, `cos(a)`, ruch po okręgu w przestrzeni szumu).
Liniowe `u_time` się nie zapętla. Skrypt sprawdza, że klatka `okres·fps` jest identyczna z zerową, i odcina zdublowaną ostatnią klatkę (`-frames:v`),
bo inaczej odtwarzacz robi przystanek.

### Efekt na obrazie: tekstura i -vFlip

```bash przepis
magick -size 200x100 gradient:red-blue tx.png
env -u DISPLAY glslViewer $SKILL_DIR/assets/efekt-negatyw.frag -vFlip tx.png --headless -w 200 -h 100 -E screenshot,neg.png > /dev/null 2>&1
magick neg.png -format '%[pixel:p{100,5}]\n' info:
# oczekiwane: srgba(13,255,242,1)
```

U góry źródła jest czerwień, więc negatyw u góry ma turkus; bez `-vFlip` byłby tam odwrotny kolor. Więcej o teksturach i geometrii: `references/textures-and-geometry.md`.

### Brakujący plik shadera nie jest błędem programu

```bash przepis
$SKILL_DIR/scripts/renderuj-shader.sh nie-ma.frag x.png 64 64 2>&1 | grep -o 'BŁĄD: brak pliku' || true
# oczekiwane: BŁĄD: brak pliku
```

Sam `glslViewer nie-ma.frag …` utworzyłby domyślny shader i zwrócił kod 0, dlatego skrypt sprawdza plik wcześniej.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| jednolity kolor, kod 0 | błąd kompilacji shadera | `grep -i error` w wyjściu; `renderuj-shader.sh` kończy się kodem 1 |
| program wisi | brak `-E screenshot` lub `sequence` albo `--version` | akcja `-E` lub `timeout` |
| liczba klatek różna od `okres·fps+1` | zaokrąglenia (`0,1,10` dało 10 plików, `0,4,30` dało 121) | licz pliki i bierz dokładnie `okres·fps` pierwszych |
| pętla skacze | liniowy `u_time` w shaderze | faza okresowa, ruch po okręgu |
| 4K na wspólnym serwerze obciąża CPU | llvmpipe używa wszystkich rdzeni | `LP_NUM_THREADS=8`, `nice -n 19` |

Pomiary czasu, pełna tabela błędów i kontrola wyniku: `references/performance-and-diagnostics.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/renderuj-shader.sh` | każdy zrzut: wykrywa błąd kompilacji, brak pliku i jednolity obraz |
| `scripts/petla-do-wideo.sh` | pętla animowana do MP4 z kontrolą domknięcia |
| `assets/fbm.frag` | tło z szumu fbm i zawijaniem dziedziny |
| `assets/gradient.frag` | gradient z opcjami `-DDITHER` i `-DOKLAB` |
| `assets/petla.frag` | wzór pętli okresowej (okres 4 s) |
| `assets/efekt-negatyw.frag` | wzór efektu na obrazie z `u_tex0` |
| `references/color-and-banding.md` | gradienty, dithering, OKLab, szum, paleta i kontrast |
| `references/textures-and-geometry.md` | tekstury, `-vFlip`, własne nazwy tekstur, model 3D, mapa środowiska |
| `references/performance-and-diagnostics.md` | czasy renderu, błędy bez zmiany kodu wyjścia, kontrola wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glslviewer` · danaco-id-0565 · plik `SKILL.md`
