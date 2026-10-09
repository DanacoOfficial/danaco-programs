---
name: audiowaveform
description: BBC audiowaveform — z pliku MP3, WAV, FLAC, Ogg Vorbis lub Opus generuje dane fali dźwięku (JSON albo binarne .dat dla odtwarzaczy peaks.js/wavesurfer.js) oraz statyczny obraz fali PNG w dowolnych kolorach marki. Sięgaj po ten skill, gdy trzeba przygotować wizualizację fali dźwięku do odtwarzacza na stronie klienta, miniaturę nagrania/podcastu, podgląd przed montażem albo dane wejściowe dla interaktywnego odtwarzacza JS — to jedyne narzędzie na serwerze robiące dokładnie to, szybko i w pełni offline.
license: GPL-3.0 (BBC audiowaveform) — użycie jako samodzielne narzędzie wiersza poleceń (bez łączenia/dystrybucji zmodyfikowanego kodu źródłowego) nie jest ograniczone; dotyczy to wyłącznie modyfikacji i redystrybucji samego programu.
---

# audiowaveform — dane i obraz fali dźwięku

## 1. Do czego służy i kiedy sięgać

`audiowaveform` to narzędzie BBC R&D (zbudowane ze źródeł, C++/cmake) o jednej, wąskiej, ale
często potrzebnej funkcji: czyta plik dźwiękowy i generuje z niego albo **dane liczbowe fali**
(amplitudy w kolejnych „kubełkach” czasu — format JSON albo zwarty format binarny `.dat`), albo
**gotowy obraz PNG** samej fali w zadanych kolorach, rozmiarze i stylu. To dokładnie te dane, których
potrzebują popularne biblioteki JavaScript do interaktywnego odtwarzacza z falą w przeglądarce —
`peaks.js` i `wavesurfer.js` czytają zarówno `.json`, jak i `.dat` z tego narzędzia bez dodatkowej
konwersji.

**Mocne strony:**
- Jedno polecenie zamiast pisania własnego dekodera + FFT/RMS w Pythonie czy JS.
- Format `.dat` binarny jest kilkukrotnie mniejszy niż `.json` przy tych samych danych (patrz
  przepis 5) — istotne przy długich nagraniach ładowanych do przeglądarki klienta.
- Pełna kontrola wyglądu obrazu PNG: kolory tła/fali/obramowania (z kanałem alfa), styl słupkowy
  albo ciągły, szerokość/wysokość, poziom powiększenia, zakres czasu.
- Czyta MP3, WAV, FLAC, Ogg Vorbis i Opus natywnie — bez pośredniego kroku konwersji dla
  najpopularniejszych formatów dźwięku produkcyjnego.
- Działa w pełni lokalnie, bez sieci, bez modeli AI, bez GPU — najlżejsze możliwe narzędzie do tego
  zadania na serwerze.

**Kiedy NIE używać i czym zastąpić:**
- Potrzebny w pełni **interaktywny** odtwarzacz z falą (zoom, zaznaczanie fragmentu, playhead) w
  przeglądarce klienta — to zadanie biblioteki JS po stronie klienta (`peaks.js`/`wavesurfer.js`),
  nie tego narzędzia; `audiowaveform` tylko przygotowuje dane/obraz wejściowy dla takiej biblioteki.
- Szybki, jednorazowy podgląd bez potrzeby formatu peaks.js i bez kontroli kolorów — filtr
  `showwavespic` w `ffmpeg`/`ffmpeg9` da prostszy PNG jednym poleceniem, choć z mniejszą kontrolą
  stylu i bez formatu binarnego/JSON do frontendu.
- Analiza spektralna/częstotliwościowa (spektrogram) zamiast fali amplitudowej — `sox` ma wbudowany
  tryb `spectrogram`, `audiowaveform` go nie ma.
- Odcisk akustyczny do wykrywania duplikatów/podobieństw nagrań — `fpcalc` (Chromaprint), zupełnie
  inna funkcja niż wizualizacja.
- Obróbka/analiza muzyczna (rozdzielenie na ślady, wykrywanie beatów, głośność) — środowisko
  `python (dzwiek)` (librosa, pyloudnorm, beat_this) albo `demucs`/`beet`.

## 2. Uruchamianie na serwerze Nexusa

```
audiowaveform --version
# AudioWaveform v1.10.3
```

Polecenie `audiowaveform` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/audiowaveform` — skrypt
wskazujący na faktyczny plik binarny w `/danaco-nexus/danaco-programs/dzwiek/audiowaveform/program/audiowaveform`
(zbudowany lokalnie ze źródeł BBC, bo gotowej paczki dla obecnej wersji systemu nie było; zależności
apt: `libmad0-dev`, `libid3tag0-dev`, `libsndfile1-dev`, `libgd-dev`, biblioteki Boost
filesystem/program-options/regex — to informacja kontekstowa, agent nie musi nic z tym robić, bo
program jest już zbudowany i gotowy). Strony podręcznika systemowego leżą obok w `program/man`.

Program **nie potrzebuje żadnych modeli, danych zewnętrznych ani sieci** — czyta wyłącznie lokalny
plik wejściowy wskazany przez `-i` i zapisuje lokalny plik wyjściowy wskazany przez `-o`. To czyni go
jednym z najprostszych narzędzi na serwerze pod względem warunków pracy w piaskownicy.

## 3. Warunki pracy agenta

Agent Nexusa uruchamia programy przez `run_program` w piaskownicy zadania: widzi katalog roboczy
zadania (bieżący, do zapisu — plik dźwiękowy klienta i wynikowy PNG/JSON/DAT będą właśnie tam),
`/danaco-nexus/danaco-programs`, `/usr` i `/etc` (tylko do odczytu) oraz własny `/tmp`. Sieć jest dostępna
wyłącznie przez pośrednika `127.0.0.1:3128` na portach 80/443 — **`audiowaveform` tego nie potrzebuje
w ogóle**, więc ograniczenie sieciowe piaskownicy nie ma tu żadnego znaczenia praktycznego. Program
pracuje bez okna (nie ma GUI, `xvfb-run` jest zbędny), wyłącznie na CPU, i kończy działanie od razu po
przetworzeniu pliku — nie zostawia procesów w tle, więc nie dotyczą go ograniczenia portów ani
obowiązek sprzątania procesu. Limity `run_program` (czas 600 s domyślnie, wynik do 40 plików/1,5 GB,
ostatnie 6000 znaków wyjścia) w praktyce nigdy nie są tu problemem — przetwarzanie nawet kilkunastu
minut nagrania to sprawa ułamków sekund (patrz czasy prób w sekcji 6).

Serwer testowy autora (ns341156), na którym powstały przepisy niżej, ma pełny bezpośredni dostęp do
sieci (bez pośrednika 3128) — ale ponieważ `audiowaveform` nie dotyka sieci w ogóle, różnica między
ns341156 a piaskownicą zadania nie wpływa tu na żaden z przepisów.

## 4. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-i`/`--input-filename` | plik wejściowy: `.mp3`, `.wav`, `.flac`, `.ogg`, `.oga`, `.opus`, a także `.dat`/`.json` (do konwersji między formatami danych) |
| `-o`/`--output-filename` | plik wyjściowy: `.wav`, `.dat`, `.png`, `.json` — **format rozpoznawany z rozszerzenia**, można też wymusić `--input-format`/`--output-format` |
| `-z`/`--zoom` | poziom powiększenia jako liczba próbek audio na piksel wyniku (domyślnie 256) — mniejsza wartość = więcej szczegółów i większy plik danych |
| `--pixels-per-second` | alternatywny sposób zadania powiększenia: piksele na sekundę zamiast próbek na piksel |
| `-b`/`--bits` | rozdzielczość danych: 8 albo 16 bitów (domyślnie 16) — dotyczy `.dat`/`.json`, nie PNG |
| `-s`/`--start`, `-e`/`--end` | zakres czasu do przetworzenia (sekundy) — reszta nagrania jest pomijana |
| `-w`/`--width`, `-h`/`--height` | wymiary obrazu PNG w pikselach (domyślnie 800×250) |
| `-c`/`--colors` | gotowy schemat kolorów: `audacity` (domyślny) albo `audition` — szybka alternatywa dla ręcznego doboru kolorów |
| `--background-color`, `--waveform-color`, `--border-color`, `--axis-label-color` | kolory `rrggbb` albo `rrggbbaa` (z przezroczystością) — pełna kontrola wyglądu pod markę klienta |
| `--waveform-style` | `normal` (ciągła fala) albo `bars` (słupki) — `--bar-width`/`--bar-gap`/`--bar-style square\|rounded` dla stylu słupkowego |
| `--no-axis-labels` / `--with-axis-labels` | podpisy osi czasu na obrazie (domyślnie włączone) |
| `--amplitude-scale` | skala amplitudy jako **liczba** (domyślnie 1.0) — **w tej wersji NIE przyjmuje słowa `log`** (patrz pułapka w przepisie 9) |
| `--split-channels` | osobny tor danych/obrazu na kanał zamiast zmiksowania do mono — do materiału stereo |
| `--compression` | poziom kompresji PNG 0–9 (albo -1 = domyślny) |
| `--raw-samplerate`, `--raw-channels`, `--raw-format` | parametry wymagane przy wejściu w surowym formacie PCM bez nagłówka |

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/audiowaveform/` — plik wejściowy `mono.wav` (5 s, ton 440 Hz, wygenerowany
`sox -n -r 44100 mono.wav synth 5 sine 440`) oraz `stereo.wav` (5 s, dwa różne tony w kanałach L/R).
Wersje MP3/FLAC/OGG przygotowane z tego samego WAV przez `ffmpeg`. Kopie małych przykładów w
`proby/` tego skilla.

### 5.1 Sprawdzenie wersji przed użyciem
```
audiowaveform --version
```
**Wynik próby:** `AudioWaveform v1.10.3`, 0,01 s. Zawsze dobry pierwszy krok, żeby wiedzieć, których
opcji można się spodziewać — kolejne wersje BBC audiowaveform bywają rozbieżne w drobnych szczegółach
(patrz przepis 9, pułapka ze skalą logarytmiczną).

### 5.2 Podstawowy obraz PNG fali
```
audiowaveform -i mono.wav -o podstawowy.png
```
**Wynik próby:** 0,00 s (mierzalnie natychmiastowe dla 5 s dźwięku), obraz 800×250 px (wymiary
domyślne), log programu potwierdza `Read 220500 frames`, `Generated 862 points` przy domyślnym
powiększeniu 256 próbek/piksel. To najprostszy, bezparametrowy start.

### 5.3 Obraz w kolorach marki (styl słupkowy)
```
audiowaveform -i mono.wav -o marka.png -w 1200 -h 300 \
  --waveform-color 1a2b6dff --background-color ffffffff --border-color e0662aff
```
**Wynik próby:** 0,01 s, obraz 1200×300 px z falą w kolorze `#1a2b6d` (granat marki), tłem białym i
obramowaniem w kolorze akcentu `#e0662a` — pełna zgodność z paletą użytą w innych przykładach Nexusa
(patrz skill `magick`). Kanał alfa `ff` na końcu koloru = pełna nieprzezroczystość; wartości niższe
dają półprzezroczyste elementy do nakładania na inne tło.

### 5.4 Dane JSON dla odtwarzacza peaks.js
```
audiowaveform -i mono.mp3 -o dane.json --pixels-per-second 20
```
**Wynik próby:** 0,00 s, plik `dane.json` 1411 B. Struktura wyjścia:
```json
{"version":2,"channels":1,"sample_rate":44100,"samples_per_pixel":2205,
 "bits":16,"length":101,"data":[-23245,23218,-23204, ...]}
```
Pole `data` to naprzemiennie min/maks amplitudy dla każdego „kubełka” (`length` kubełków razem,
`2 × length` liczb w `data`) — dokładnie format, jakiego oczekuje `peaks.js` na wejściu opcji
`dataUri`/`waveformData`. `--pixels-per-second 20` przelicza się na `samples_per_pixel` zależnie od
częstotliwości próbkowania wejścia (tu 44100 Hz / 20 = 2205).

### 5.5 Dane binarne `.dat` — mniejsze niż JSON
```
audiowaveform -i mono.mp3 -o dane.dat --pixels-per-second 20
```
**Wynik próby:** 0,01 s, plik `dane.dat` **424 B** wobec `dane.json` **1411 B** dla tych samych
danych (te same `samples_per_pixel: 2205`, `length: 101`) — format binarny jest tu **ponad 3×
mniejszy**. Dla długich nagrań ładowanych do przeglądarki klienta (podcast 40+ minut) różnica w
transferze jest odczuwalna — `peaks.js` i `wavesurfer.js` obsługują oba formaty jednakowo dobrze,
więc przy dużych plikach wybieraj `.dat`.

### 5.6 Kanały osobno (stereo)
```
audiowaveform -i stereo.wav -o stereo_split.png --split-channels -w 1200 -h 300
```
**Wynik próby:** 0,05 s, obraz 1200×300 px z dwoma torami fali (po jednym na kanał) zamiast
zmiksowania do mono — log potwierdza `Channels: 2`, `Output channels: 2`. Bez `--split-channels`
program domyślnie miksuje stereo do jednego toru mono na obrazie/w danych.

### 5.7 Powiększenie: więcej szczegółów kontra mniejszy plik
```
audiowaveform -i mono.wav -o zoom_wysoki.png --zoom 256    # domyślne
audiowaveform -i mono.wav -o zoom_niski.png  --zoom 4096
```
**Wynik próby:** przy `--zoom 256` — 862 punkty danych na 5 s nagrania; przy `--zoom 4096` (16× mniej
szczegółowo) — **54 punkty**. Oba działania poniżej 0,02 s. Niższe `--zoom` (mniej próbek na piksel)
daje bardziej „postrzępiony”, szczegółowy przebieg — dobre dla krótkich klipów i dużego przybliżenia;
wysokie `--zoom` spłaszcza falę do ogólnego kształtu — dobre dla miniatur/podglądu całego nagrania na
małej szerokości obrazu.

### 5.8 Skala amplitudy — pułapka ze słowem `log`
```
audiowaveform -i mono.wav -o log.png --amplitude-scale log
```
**Wynik próby:** **błąd** — `Error: Invalid amplitude scale: must be a number`. Mimo że starsza
dokumentacja/inne wersje BBC audiowaveform wspominają tryb logarytmiczny, **w zainstalowanej wersji
1.10.3 `--amplitude-scale` przyjmuje wyłącznie liczbę** (mnożnik amplitudy, domyślnie `1.0`):
```
audiowaveform -i mono.wav -o lin.png --amplitude-scale 2.0
```
**Wynik próby:** 0,02 s, sukces (`Amplitude scale: 2` w logu) — wartości >1 wzmacniają wizualnie
cichsze fragmenty (przydatne dla nagrań o niskim poziomie), <1 przygaszają bardzo głośne piki.
**Zawsze testuj tę opcję numerycznie na konkretnej instalacji przed obietnicą klientowi trybu
logarytmicznego** — to zależne od wersji zachowanie, nie uniwersalna cecha narzędzia.

### 5.9 Rozdzielczość danych: 8 kontra 16 bitów
```
audiowaveform -i mono.wav -o dane8.dat  -b 8
audiowaveform -i mono.wav -o dane16.dat -b 16
```
**Wynik próby:** `dane8.dat` = 1744 B, `dane16.dat` = 3468 B — różnica prawie dokładnie 2×, zgodnie z
rozmiarem próbki (1 bajt kontra 2 bajty na wartość). 8 bitów wystarcza do zwykłej miniatury/podglądu
fali; 16 bitów daje płynniejszy, dokładniejszy kształt przy dużym powiększeniu — dobór zależy od tego,
czy różnica w transferze (2×) ma znaczenie dla konkretnego materiału.

### 5.10 Wycinek czasu (`--start`/`--end`) i automatyczne przeliczenie powiększenia
```
audiowaveform -i mono.wav -o zakres.png --start 1 --end 3
```
**Wynik próby:** 0,01 s, obraz 800×250 (wymiary domyślne), ale log pokazuje `Samples per pixel: 110`
— **inne niż domyślne 256**! Gdy podasz zakres czasu bez jawnego `--zoom`, program **sam przelicza
powiększenie tak, by zmieścić wybrany fragment w zadanej szerokości obrazu** (tu: 2 sekundy dźwięku
w 800 pikselach). To wygodne dla „miniatury zaznaczonego fragmentu”, ale oznacza, że **gęstość danych
zależy od długości wycinka**, nie jest stała — jeśli potrzebujesz spójnej gęstości między wieloma
wycinkami tego samego nagrania, podawaj `--zoom` jawnie zamiast polegać na automacie.

### 5.11 Wejście FLAC i Ogg Vorbis bez konwersji pośredniej
```
audiowaveform -i flac_test.flac -o flac.png
audiowaveform -i ogg_test.ogg   -o ogg.png
```
**Wynik próby:** oba 0,02 s, oba sukces bez żadnej dodatkowej flagi formatu — `audiowaveform` sam
rozpoznaje format po zawartości/rozszerzeniu. Nie trzeba wcześniej konwertować `ffmpeg`-em do WAV,
jeśli źródło jest w jednym z natywnie obsługiwanych formatów (MP3, WAV, FLAC, Ogg Vorbis, Opus).

### 5.12 Obsługa brakującego/błędnego pliku wejściowego
```
audiowaveform -i nieistnieje.wav -o zly.png
```
**Wynik próby:** kod wyjścia 1, komunikat `Failed to read file: nieistnieje.wav` / `System error : No
such file or directory.` — czytelny, jednoznaczny błąd nadający się do bramki jakości w skrypcie
agenta (sprawdzaj kod wyjścia, nie tylko obecność pliku wynikowego).

## 5a. Na prawdziwym utworze: miniatura całości i dane dla odtwarzacza (sprawdzone 02.10.2026)

Utwór MP3 219,9 s („Cloud Dancer”, Kevin MacLeod, CC BY).

**Pułapka: obraz bez `--zoom auto` pokazuje tylko początek pliku.** Domyślne powiększenie to
256 próbek na piksel: obraz 1600 px obejmuje 1600 × 256 / 44100 ≈ 9,3 s, a nie cały utwór.
Miniatura całości:

```bash
audiowaveform -q -i utwor.mp3 -o fala.png -w 1600 -h 200 --zoom auto \
  --waveform-style bars --bar-width 3 --bar-gap 2 --bar-style rounded \
  --no-axis-labels --background-color ffffff00 --waveform-color 1a2b6dff
```

Mocno zmasterowana muzyka (mała dynamika) daje „cegłę” równych słupków — to prawdziwy obraz
nagrania, nie błąd. Mowa i muzyka akustyczna mają czytelny kształt. Przezroczyste tło
(`ffffff00`) pozwala położyć falę na dowolnym tle strony.

**Dane dla odtwarzacza (peaks.js, wavesurfer.js)** — rozmiar zależy od gęstości i rozdzielczości:

| `--pixels-per-second` | `-b` | `.dat` | `.json` |
|---|---|---|---|
| 10 | 8 | 4,4 KB | 16 KB |
| 20 | 8 | 8,8 KB (gzip 8,3 KB) | 31 KB (gzip 10,5 KB) |
| 50 | 16 | 44 KB | 127 KB |
| 100 | 16 | 88 KB | 251 KB |

Każdy wariant liczył się 0,34–0,36 s (dekodowanie MP3 dominuje). Decyzje:
- **Gęstość = najmniejsza, jaka wystarcza przy największym powiększeniu w odtwarzaczu.** Pasek
  fali 1000 px dla utworu 4 min to ok. 4 px/s — 10–20 px/s wystarcza z zapasem na powiększenie ×2–5;
  edytor do cięcia co do 0,1 s potrzebuje 50–100 px/s.
- **8 bitów** wystarcza do wyświetlania (ekran ma kilkaset pikseli wysokości); 16 bitów tylko gdy
  dane służą do obliczeń.
- **`.dat` jest 3–4× mniejszy niż JSON**; po kompresji gzip różnica maleje (8,3 wobec 10,5 KB) —
  serwer WWW z kompresją może podawać JSON, jeśli tak wygodniej frontendowi.
- Podcast 60 min przy 20 px/s i 8 bitach: ok. 140 KB `.dat` (proporcjonalnie do długości).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Dobór kolorów pod markę:** zawsze podawaj `--waveform-color`/`--background-color`/
  `--border-color` jawnie w formacie `rrggbb` (opcjonalnie `rrggbbaa` z przezroczystością) zamiast
  polegać na wbudowanym `-c audacity`/`-c audition` — te dwa gotowe schematy nie pasują do żadnej
  typowej palety marki klienta.
- **Wydajność:** wszystkie testowane operacje na 5-sekundowym nagraniu trwały od 0,00 do 0,05 s —
  czas rośnie w przybliżeniu liniowo z długością nagrania (dekodowanie audio dominuje nad samym
  liczeniem szczytów); dla godzinnego podcastu spodziewaj się pojedynczych sekund, nie minut — to
  jedno z najszybszych narzędzi na serwerze w tej kategorii.
- **`--amplitude-scale` tylko numeryczne w tej wersji** (przepis 8) — nie obiecuj klientowi trybu
  logarytmicznego bez wcześniejszego testu na konkretnej instalacji.
- **`.dat` znacząco mniejszy niż `.json`** przy identycznych danych (przepis 5) — domyślny wybór dla
  długich nagrań serwowanych do przeglądarki.
- **Zakres czasu przelicza gęstość danych automatycznie** (przepis 10) — pułapka przy porównywaniu
  wielu wycinków tego samego nagrania, jeśli zależy Ci na spójnej gęstości.
- **Limit praktyczny:** narzędzie zakłada jeden plik wejściowy na wywołanie — do przetworzenia całego
  katalogu nagrań trzeba pętli w powłoce (`for plik in *.mp3; do audiowaveform -i "$plik" ...; done`),
  program sam nie ma trybu wsadowego.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie wejścia z nietypowego formatu:** jeśli źródło nie jest MP3/WAV/FLAC/Ogg/Opus (np.
  ścieżka dźwiękowa z pliku wideo albo format AAC/M4A), najpierw `ffmpeg`/`ffmpeg9 -i wejscie.ext
  -vn plik.wav`, potem `audiowaveform` na wyniku.
- **Synteza materiału testowego:** `sox -n -r 44100 test.wav synth 5 sine 440` (ton), albo `sox`
  z szumem/kilkoma częstotliwościami naraz — przydatne do własnych prób przed pracą na realnym
  materiale klienta.
- **Integracja frontendowa:** wygenerowany `.json`/`.dat` trafia bezpośrednio jako źródło danych do
  `peaks.js` (`PeaksInstance` z opcją `dataUri`) albo `wavesurfer.js` (wtyczka regions/minimap) —
  agent dostarcza plik danych, zespół frontendu (albo kolejne zadanie agenta budujące stronę) osadza
  bibliotekę JS; to nie jest zadanie samego `audiowaveform`.
- **Weryfikacja wyniku bez człowieka patrzącego na obraz:**
  - PNG: `identify -format "%wx%h" plik.png` (ImageMagick) potwierdza rzeczywiste wymiary zgodne z
    `-w`/`-h`; rozmiar pliku >0 jako podstawowa bramka.
  - JSON: `jq '.length, (.data | length), .sample_rate, .channels' dane.json` — sprawdź, że
    `data | length` = `2 × length` (min+maks na kubełek) i że `sample_rate` zgadza się z oryginałem.
  - `.dat`: brak czytelnego formatu tekstowego do `jq` — porównuj rozmiar pliku względem oczekiwanej
    liczby próbek (`length × bits/8 × 2` bajtów z grubsza) jako sanity check.
  - Zawsze sprawdzaj kod wyjścia procesu — błędny plik wejściowy (przepis 12) kończy się kodem 1 z
    czytelnym komunikatem na stderr, bez tworzenia pliku wyjściowego.

## 8. Licencja

BBC audiowaveform jest na licencji **GPL-3.0** (`README.md` programu na serwerze potwierdza to
wprost). To silna licencja copyleft — dotyczy modyfikacji i redystrybucji **kodu źródłowego** samego
programu; używanie go jako gotowego narzędzia wiersza poleceń do generowania plików wynikowych
(PNG/JSON/DAT) dla materiałów klienta nie nakłada żadnych dodatkowych zobowiązań licencyjnych na te
materiały wynikowe — tak samo jak użycie GIMP-a (też GPL) nie czyni GPL-owanym obrazu, który w nim
wyeksportowano. Ostrożność jest potrzebna wyłącznie, gdyby ktoś chciał rozprowadzać zmodyfikowaną
wersję samego programu `audiowaveform`.
