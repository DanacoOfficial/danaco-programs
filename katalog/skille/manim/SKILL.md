---
name: manim
description: "Manim Community 0.21.0 — animacje objaśniające z kodu Pythona (tekst, kształty, wykresy funkcji, przejścia) renderowane bez okna do MP4, GIF, PNG albo MOV z przezroczystym tłem (`-t`). Polecenia `manim` i `manimce` to to samo (środowisko „animacja\"). UWAGA: wzory LaTeX (`MathTex`, `Tex`) NIE działają — brak `standalone.cls`; używaj `Text` (pełne polskie znaki) albo wstaw wzór jako obraz/SVG. Sięgaj po ten skill przy „animacja objaśniająca z kodu\", „animowany wykres/kształt/tekst\", „render sceny Manim do MP4/GIF\", „animacja z przezroczystym tłem do montażu\". Do samego montażu wideo użyj `python-wideo`/`ffmpeg`."
---

# manim — animacje objaśniające z kodu Pythona

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`manim` (Manim Community 0.21.0) generuje animacje z klas Pythona: definiujesz `Scene` z metodą
`construct()`, dodajesz obiekty (`Text`, kształty, `Axes`, wykresy) i animujesz je (`Create`, `Write`,
`Transform`, `FadeIn/Out`), a Manim renderuje wideo bez okna. To narzędzie do **objaśniających,
sterowanych kodem** animacji (dydaktyka, plansze, wizualizacje procesów), nie do montażu nagrań.

**Mocne strony na tym serwerze:**
- Precyzyjne, powtarzalne animacje z kodu — te same parametry dają ten sam wynik.
- Render do MP4, GIF, PNG (ostatnia klatka) i MOV z **prawdziwym kanałem alfa** (`-t`) do kompozycji.
- Bardzo szybki dla prostych scen (tekst, kształty, wykresy) — nawet 1080p60 to pojedyncze sekundy.
- Cache fragmentów animacji przyspiesza iteracyjną pracę nad sceną.
- `Text` obsługuje pełne polskie znaki diakrytyczne (zweryfikowano).

**Kiedy NIE używać i czym zastąpić na serwerze:**
- **Montaż nagrań/klipów** → `python-wideo` (MoviePy)/`melt`/`ffmpeg`; Manim tworzy animacje od zera, nie tnie materiału.
- **Wzory matematyczne LaTeX** → `MathTex`/`Tex` NIE działają tu (brak `standalone.cls`, sekcja 8); wyrenderuj
  wzór osobno (`typst`/`tectonic` → PNG/SVG) i wstaw jako `ImageMobject`/`SVGMobject`.
- **Statyczna grafika/wykres** → `matplotlib` (w `python-narzedzia`)/`gnuplot`; Manim opłaca się, gdy potrzebny ruch.
- **Render 3D sceny/produktu** → `blender`; Manim ma ograniczone 3D (`ThreeDScene`), ale to nie renderer PBR.

**Konkretny przypadek użycia na tym serwerze.** Manim opłaca się tam, gdzie trzeba *pokazać proces w
ruchu*: jak działa algorytm, jak zmienia się wykres przy zmianie parametru, jak przekształca się jedna
struktura w drugą. Statyczny slajd zrobisz szybciej w `typst`/`matplotlib`; Manim wygrywa, gdy widz ma
zobaczyć przejście, a nie stan. Typowy produkt to kilkunastosekundowy klip objaśniający wstawiany w
prezentację albo materiał wideo (`-t` z alfą, nałożony w montażu). Ponieważ animacje buduje się kodem,
łatwo je parametryzować i generować serię wariantów (np. ten sam wykres dla różnych danych) w pętli, czego
nie da się zrobić ręcznie w edytorze wideo.

## 2. Ścieżki na serwerze

```
manim --version   # Manim Community v0.21.0
command -v manim    # /danaco-nexus/danaco-programs/bin/manim  ->  …/wideo/manim/srodowisko/bin/manim
```

`/danaco-nexus/danaco-programs/bin/manim` to **dowiązanie** do skryptu w środowisku Pythona
`/danaco-nexus/danaco-programs/wideo/manim/srodowisko`. **`manimce` to druga nazwa tego samego** polecenia (ten sam
venv). Interpreter środowiska: `…/wideo/manim/srodowisko/bin/python` (Manim 0.21.0, numpy 2.5.3).
Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`, dział `wideo`, próba `manim --version`. Praca
headless, CPU, render przez Cairo/FFmpeg.

## 3. Pliki tymczasowe, cache i struktura `media/`

- **Wyjście trafia do `media/`** względem katalogu uruchomienia: `media/videos/<plik>/<jakość>/<Scena>.mp4`
  (np. `media/videos/scena/480p15/Kwadrat.mp4`). Uruchamiaj z `$TMPDIR`, żeby `media/` nie zaśmiecało projektu.
- **Cache fragmentów animacji** (`media/…/partial_movie_files`) pomija ponowne renderowanie niezmienionych
  fragmentów — drugie uruchomienie tej samej sceny wypisuje `Using cached` i kończy w ułamku czasu. Wyłącza
  je `--disable_caching` (np. przy losowości, gdzie każdy render ma się różnić).
- Skrypty `.py`, `media/` i wyniki trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- Manim nie pobiera nic z sieci; wszystkie zależności są w środowisku Pythona.
- **Konfiguracja projektu** przez `manim.cfg` w katalogu roboczym albo argumenty CLI — ustala domyślną
  jakość, katalog wyjścia (`media_dir`), tło, rozdzielczość. Trzymaj go przy scenach, żeby nie powtarzać
  flag; CLI nadpisuje plik.
- Środowisko Pythona Manim (`…/manim/srodowisko`) ma własny zestaw pakietów (manim 0.21, numpy 2.5.3);
  do przygotowania danych wymagających bibliotek spoza niego użyj `python-narzedzia` i przekaż wynik do
  sceny przez plik (CSV/JSON), zamiast instalować pakiety w środowisku Manim.

## 4. Przegląd opcji i struktury sceny

Szkielet sceny:
```python
from manim import *
class MojaScena(Scene):
    def construct(self):
        obj = Text("Danaco")
        self.play(Write(obj))     # animacja
        self.wait(1)              # pauza
```
```bash
manim render -ql scena.py MojaScena
```

| Flaga | Działanie |
|---|---|
| `-ql`/`-qm`/`-qh`/`-qk` | jakość: 480p15 / 720p30 / 1080p60 / 4K60 |
| `-s` | tylko ostatnia klatka (PNG) — najszybszy podgląd końcowego układu |
| `-t`/`--transparent` | przezroczyste tło → MOV z alfą (kodek qtrle) |
| `--format=gif`/`mp4`/`webm`/`png` | format wyjścia |
| `-r SZER,WYS` / `--fps N` | własna rozdzielczość / liczba klatek |
| `-a` | renderuj wszystkie sceny w pliku |
| `-n START[,END]` | renderuj tylko od animacji START (do END) — szybki podgląd fragmentu |
| `--disable_caching` | wyłącz cache fragmentów |
| `-p` | podgląd w odtwarzaczu — **NIE używać na serwerze bez ekranu** (może zawisnąć) |

## 5. Przepisy krok po kroku (sprawdzone; render 29.09.2026, część liczb z prób 28.09.2026)

Scena próbna: tytuł tekstowy pojawiający się i znikający, potem prosty kształt/wykres — kilka animacji.

### Przepis 1. Szybki render podglądowy (`-ql`, 480p15)
```bash
manim render -ql scena.py Kwadrat
```
Sprawdzono dziś: **1,66 s** dla sceny (kwadrat + tekst), plik `media/videos/scena/480p15/Kwadrat.mp4`
(16 707 B). To domyślny tryb iteracji nad kodem — jakość wystarcza do oceny kompozycji i timingu, nie do
publikacji. Zweryfikuj wynik `ffprobe` (rozdzielczość 854×480, 15 kl/s), nie tylko obecność pliku.

### Przepis 2. Tylko ostatnia klatka (`-s`) — najszybszy podgląd układu
```bash
manim render -ql -s scena.py Kwadrat
```
Wynik próby: ~**0,5 s**, plik PNG zamiast wideo. Gdy interesuje cię tylko stan końcowy (układ elementów,
kolory), a nie przebieg w czasie — to najszybsza pętla iteracji. Do dopracowania kompozycji zanim dopieścisz animację.

### Przepis 3. Wysoka jakość produkcyjna (`-qh`, 1080p60)
```bash
manim render -qh scena.py Kwadrat
```
Wynik próby: **~2,8 s** (dla tej samej sceny ~3× wolniej niż `-ql`, wciąż bardzo szybko) — 1920×1080 @ 60
kl/s. Do finalnej publikacji używaj co najmniej `-qh`, nie `-ql` (który jest tylko roboczy). `-qk` daje 4K,
ale render i pliki rosną odpowiednio — zwykle 1080p wystarcza.

### Przepis 4. Własna rozdzielczość i FPS (`-r`, `--fps`)
```bash
manim render -ql -r 1280,720 --fps 24 scena.py Kwadrat
```
Wynik próby: wyjście w `media/videos/scena/720p24/…` (Manim nazywa katalog wg rozdzielczości/FPS),
dokładnie 1280×720 @ 24 kl/s. Przydatne, gdy docelowy format (kinowe 24 kl/s, niestandardowy format social)
nie pasuje do gotowych presetów jakości. Rozdzielczość podajesz jako `SZER,WYS` (przecinek, bez spacji).

### Przepis 5. Eksport GIF (wstawka bez odtwarzacza)
```bash
manim render -ql --format=gif scena.py Kwadrat
```
Wynik próby: plik `Kwadrat_ManimCE_v0.21.0.gif` (~108 KB) obok MP4 — gotowy do wstawienia w dokumentację
czy komunikator bez odtwarzacza wideo. GIF ma ograniczoną paletę; do materiału z gradientami lepszy MP4/WebM.

### Przepis 6. Przezroczyste tło do kompozycji (`-t`)
```bash
manim render -ql -t scena.py Kwadrat
```
Wynik próby: plik `.mov` (nie `.mp4`); `ffprobe` potwierdza `codec_name=qtrle`, `pix_fmt=argb` — **prawdziwa
przezroczystość alfa**, nie udawane czarne tło. Gotowe do nałożenia w `ffmpeg`/`melt` na inne wideo
(animowany napis nad materiałem) bez chroma key. To najważniejszy tryb, gdy animacja ma wejść w montaż.

### Przepis 7. Cache fragmentów przy powtórnym renderze
```bash
manim render -ql scena.py Kwadrat    # pierwszy raz: pełny render
manim render -ql scena.py Kwadrat    # drugi raz: "Using cached", ~0,5 s
```
Sprawdzono: drugie uruchomienie tej samej sceny wypisuje `Using cached` dla fragmentów i kończy w ułamku
czasu. Projektuj scenę tak, by nowe animacje **dopisywać na końcu** `construct()` — wtedy tylko nowy
fragment renderuje się od nowa. `--disable_caching` wyłącza to (np. gdy scena ma losowość i każdy render ma się różnić).

### Przepis 8. Wykres funkcji (`Axes` + `plot`)
```python
from manim import *
class Wykres(Scene):
    def construct(self):
        osie = Axes(x_range=[-3,3], y_range=[-1,1])
        krzywa = osie.plot(lambda x: np.sin(x), color=BLUE)
        self.play(Create(osie)); self.play(Create(krzywa)); self.wait(0.5)
```
`Axes` rysuje układ współrzędnych, `.plot(funkcja)` animuje wykres. To rdzeń animacji objaśniających
matematyki/danych — bez LaTeX-a (etykiety osi jako `Text`, nie `MathTex`, sekcja 8). Dodaj `axes.get_graph_label`
z `Text` do opisu krzywej. `Axes` przyjmuje `x_range`/`y_range` jako `[min, max, krok]`, a `plot` dowolną funkcję
Pythona — więc animujesz dowolny przebieg (`np.sin`, funkcja własna, dane z pliku). Do animacji „jak zmienia
się wykres" użyj `Transform` między dwoma krzywymi albo `ValueTracker` + `always_redraw`, żeby krzywa
przeliczała się przy zmianie parametru w czasie rzeczywistym.

### Przepis 9. Przekształcenie jednego obiektu w drugi (`Transform`)
```python
a = Circle(color=RED); b = Square(color=BLUE)
self.play(Create(a)); self.play(Transform(a, b)); self.wait(0.5)
```
`Transform(a, b)` płynnie zamienia kształt `a` w `b` — podstawowa animacja „morfingu" do pokazania relacji
między obiektami. `ReplacementTransform` różni się tym, że `a` znika, a `b` staje się nowym obiektem sceny
(ważne, gdy dalej animujesz wynik). Do animacji tekstu w tekst (`Text`→`Text`) `Transform` interpoluje litery, co daje efekt
morfingu napisu; gdy chcesz twardej podmiany bez morfingu, użyj `FadeOut` starego + `FadeIn` nowego.

### Przepis 10. Tekst z polskimi znakami (działa, w przeciwieństwie do LaTeX)
```python
self.add(Text("Zażółć gęślą jaźń", font_size=48))
```
Sprawdzono (poprzednie próby): `Text` renderuje pełne polskie znaki diakrytyczne poprawnie. `Text` używa
zwykłych czcionek systemowych (Pango), więc jest niezależny od niedziałającego potoku LaTeX. Do prostych
symboli matematycznych użyj Unicode (`×`, `÷`, `²`, `π`) w `Text` zamiast `MathTex`.

### Przepis 11. Render fragmentu animacji (`-n`)
```bash
manim render -ql -n 2,4 scena.py Kwadrat
```
`-n START,END` renderuje tylko animacje o numerach 2–4 (licząc `self.play`/`self.wait` w `construct`) —
szybki podgląd konkretnego fragmentu długiej sceny bez renderowania całości. Do dopracowania jednego przejścia w środku.

### Przepis 12. Wiele scen w pliku (`-a` albo nazwa)
```bash
manim render -ql -a scena.py             # wszystkie sceny w pliku
manim render -ql scena.py Wykres         # konkretna scena po nazwie
```
Plik może zawierać wiele klas `Scene`. **Bez podania nazwy Manim pyta interaktywnie** — w automatyzacji
zawsze podaj nazwę klasy jawnie albo `-a` (wszystkie). `-a` renderuje po kolei do osobnych plików.

### Przepis 13. Kształty, kolory i pozycjonowanie
```python
kolo = Circle(radius=1, color=BLUE, fill_opacity=0.5).shift(LEFT*2)
kwadrat = Square(side_length=1.5, color=GREEN).next_to(kolo, RIGHT)
grupa = VGroup(kolo, kwadrat).move_to(ORIGIN)
self.play(FadeIn(grupa))
```
Mobjecty pozycjonuje się względnie (`.shift`, `.next_to`, `.move_to`, `.align_to`) i grupuje w `VGroup`
do wspólnej animacji. `fill_opacity` steruje wypełnieniem. To podstawa układania kompozycji bez ręcznego liczenia współrzędnych.

### Przepis 14. Aktualizatory i animacja ciągła (`add_updater`)
```python
licznik = DecimalNumber(0)
licznik.add_updater(lambda m, dt: m.increment_value(dt))
self.add(licznik); self.wait(3)
```
`add_updater` uruchamia funkcję co klatkę — do animacji zależnych od czasu (licznik, śledzenie obiektu,
ruch po ścieżce), których nie da się wyrazić pojedynczym `self.play`. `dt` to czas od poprzedniej klatki. Aktualizatory są kluczowe dla animacji, których nie da się zapisać jako jednorazowego
`self.play`: liczniki, wykres śledzący `ValueTracker`, obiekt jadący po ścieżce, kamera podążająca za
obiektem. Pamiętaj, by usunąć updater (`clear_updaters`), gdy przestaje być potrzebny — inaczej działa
dalej i spowalnia render kolejnych fragmentów sceny.

### Przepis 15. Wzór matematyczny mimo braku LaTeX (obejście)
```bash
# wyrenderuj wzór osobno do SVG/PNG (typst/tectonic), potem w scenie:
```
```python
wzor = SVGMobject("wzor.svg")        # albo ImageMobject("wzor.png")
self.play(FadeIn(wzor))
```
Skoro `MathTex` nie działa (sekcja 8), wyrenderuj wzór poza Manim (`typst`/`tectonic` → SVG/PNG) i wstaw
go jako `SVGMobject`/`ImageMobject`. SVG zachowuje ostrość przy skalowaniu; PNG jest prostszy. To jedyny
sposób na poprawną typografię matematyczną w scenie na tym serwerze.

### Przepis 15a. Scena 3D (`ThreeDScene`, obrót kamery)
```python
from manim import *
class Scena3D(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=70*DEGREES, theta=45*DEGREES)
        self.play(Create(Surface(lambda u,v: [u,v,np.sin(u)*np.cos(v)], u_range=[-3,3], v_range=[-3,3])))
        self.begin_ambient_camera_rotation(rate=0.3); self.wait(2)
```
`ThreeDScene` daje prostą scenę 3D z kamerą sterowaną kątami `phi`/`theta` i obrotem (`begin_ambient_camera_rotation`).
To wystarcza do objaśniających wizualizacji 3D (powierzchnie, bryły, wektory), ale NIE jest rendererem PBR —
do fotorealistycznego 3D/produktów użyj `blender`. Render 3D jest wolniejszy niż 2D; testuj w `-ql`.

### Przepis 16. Weryfikacja wyniku (`ffprobe`)
```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -of default=nk=1 \
  media/videos/scena/480p15/Kwadrat.mp4
```
Po każdym renderze sprawdź parametry wideo (rozdzielczość, FPS, dla `-t` kodek `qtrle`/`pix_fmt=argb`) —
niezależnie od logu Manim. Pusta/czarna animacja może się wyrenderować bez błędu, więc kontrola jest realnym testem.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `ffmpeg`/`ffprobe` | weryfikacja wyniku; złożenie animacji z alfą (`-t`) na inny materiał |
| `python-wideo` (MoviePy)/`melt` | montaż: wstawienie animacji Manim w oś czasu z nagraniami |
| `typst`/`tectonic` | render wzoru matematycznego do SVG/PNG → `SVGMobject`/`ImageMobject` (obejście braku LaTeX) |
| `matplotlib`/`gnuplot` | statyczne wykresy; Manim gdy potrzebny ruch |
| `blender` | render 3D (Manim ma ograniczone `ThreeDScene`) |
| `python-narzedzia` | przygotowanie danych do animacji (liczby, serie) poza sceną |

`bramka` nie dotyczy Manim wprost, ale skrypty scen to kod Pythona — ich „test" to render `-ql -s` i kontrola `ffprobe`.

Do generowania serii wariantów (np. ta sama animacja dla różnych danych wejściowych) parametryzuj scenę
i uruchamiaj w pętli powłoki: przekaż dane przez plik albo zmienną środowiskową odczytaną w `construct()`,
a wynik każdego wariantu kieruj do osobnego katalogu `media_dir`. To zamienia Manim w generator wideo
sterowany danymi — coś, czego nie da się zrobić ręcznie w edytorze. Napisy do gotowej animacji dokłada
się osobno (`.srt` + `ffmpeg`), bo Manim animuje obraz, nie zarządza napisami.

## 7. Wydajność

- Render prostych scen (tekst, kształty, wykresy) jest bardzo szybki: `-ql` ~1–2 s, `-qh` (1080p60) ~3 s
  dla kilkusekundowej animacji. Wąskim gardłem jest pisanie i dopracowanie sceny, nie czas renderu.
- **Cache fragmentów** (przepis 7) realnie skraca pętlę — dopisuj nowe animacje na końcu `construct()`, nie
  modyfikuj wcześniejszych, jeśli zależy ci na maksymalnym wykorzystaniu cache.
- Czas rośnie z rozdzielczością (piksele), liczbą klatek (FPS × długość) i złożonością sceny (liczba
  Mobjectów, aktualizatory co klatkę). Iteruj w `-ql -s`, finalizuj w `-qh`.
- Render idzie przez Cairo (grafika) + FFmpeg (kodowanie); na CPU serwera bez GPU jest to wystarczające dla animacji objaśniających.
- Sceny 3D (`ThreeDScene`) i sceny z wieloma aktualizatorami co klatkę są wyraźnie droższe niż statyczne
  2D — obrót kamery renderuje każdą klatkę od nowa. Iteruj w `-ql` i skracaj czas trwania na czas dopracowania.
- Długość wideo × FPS = liczba klatek do wyrenderowania; skrócenie `self.wait(...)` i obniżenie FPS w
  podglądzie (`--fps 15`) najszybciej skraca render przy iteracji nad długą sceną.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LaTeX Error: File 'standalone.cls' not found` przy `MathTex`/`Tex` | brak klasy `standalone.cls` (mimo obecnego `latex`) | użyj `Text`; wzór jako SVG/PNG z `typst`/`tectonic` (przepis 15) |
| Manim pyta interaktywnie o scenę | plik ma wiele klas, brak nazwy | podaj nazwę klasy albo `-a` (przepis 12) |
| polecenie zawiesza się / czeka | użyto `-p` (podgląd w odtwarzaczu) | nie używaj `-p` na serwerze bez ekranu |
| `media/` zaśmieca projekt | uruchomiono w katalogu projektu | uruchamiaj z `$TMPDIR` |
| zmiana w scenie nie widać w wyniku | stary cache fragmentów | `--disable_caching` albo zmień treść fragmentu |
| plik `.mov` zamiast `.mp4` | użyto `-t` (przezroczystość) | zamierzone; do MP4 bez alfy pomiń `-t` |
| animacja pusta/czarna, bez błędu | obiekty poza kadrem / brak `self.add`/`self.play` | kontrola `ffprobe`; sprawdź pozycje i czy obiekty dodane do sceny |
| `-r` nie działa | zła składnia rozdzielczości | `SZER,WYS` przecinkiem bez spacji (przepis 4) |
| render 3D bardzo wolny | obrót kamery renderuje każdą klatkę od nowa | iteruj w `-ql`, skróć czas/FPS (przepis 15a) |
| updater spowalnia dalszy render | nieusunięty `add_updater` działa całą scenę | `clear_updaters()` gdy przestaje być potrzebny (przepis 14) |

## 9. Checklista

- [ ] Bez `MathTex`/`Tex` (nie działają) — `Text`/Unicode, a wzory jako SVG/PNG z `typst`.
- [ ] Iteracja w `-ql`/`-s`, finał w `-qh`; podaj nazwę sceny (albo `-a`).
- [ ] Animacja do montażu → `-t` (MOV z alfą), nie render na sztywnym tle.
- [ ] Uruchamiaj z `$TMPDIR` (`media/` powstaje lokalnie); nie w projekcie ani `~`.
- [ ] Cache pomaga — dopisuj animacje na końcu; `--disable_caching` przy losowości.
- [ ] Nigdy `-p` na serwerze bez ekranu (podgląd w odtwarzaczu zawiesza proces).
- [ ] Wynik zweryfikowany `ffprobe` (rozdzielczość/FPS/alfa), nie tylko obecnością pliku.
- [ ] Sceny 3D i updatery iteruj w `-ql`, krótkim czasie; usuwaj zbędne updatery.
- [ ] Skrypty i `media/` w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Pierwsza scena (15 min).** Szkielet `Scene`/`construct`, przepisy 1–3: `-ql`/`-s`/`-qh`, `ffprobe`.
2. **Obiekty i animacje.** Przepisy 8–10, 13: `Text`, kształty, `Axes`+`plot`, `Transform`, pozycjonowanie, `VGroup`.
3. **Formaty i tło.** Przepisy 4–6: rozdzielczość/FPS, GIF, przezroczystość `-t` do kompozycji.
4. **Iteracja.** Przepisy 7, 11–12: cache, `-n` (fragment), wiele scen `-a`.
5. **Zaawansowane i 3D.** Przepisy 14–15, 15a: aktualizatory (`add_updater`), obejście LaTeX (SVG/PNG), scena 3D (`ThreeDScene`).
6. **Potok i skala.** Przepis 16, sekcja 6: weryfikacja `ffprobe`, montaż z `python-wideo`/`melt`, wzory z `typst`, generowanie serii wariantów sterowane danymi w pętli.

## 11. Licencja

Manim Community — **MIT**: bez ograniczeń użycia komercyjnego wyrenderowanych animacji, dowolna modyfikacja
i redystrybucja. Wersja 0.21.0 na tym serwerze renderuje przez Cairo + FFmpeg; potok LaTeX (`MathTex`/`Tex`) jest niedostępny z powodu braku `standalone.cls` — używaj `Text` i obejścia z przepisu 15. Czcionki użyte w `Text` podlegają własnym licencjom, więc przy publikacji komercyjnej sprawdź licencję kroju, którego użyłeś w scenie.
