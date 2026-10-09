---
name: sox
description: "Obróbka i analiza dźwięku z wiersza poleceń (SoX_ng 14.7) — konwersja formatów (WAV/FLAC/MP3/OGG i dziesiątki innych), przycinanie, normalizacja szczytowa i zmiana głośności, resampling, fade, usuwanie ciszy, redukcja szumu profilem, zmiana tempa bez zmiany tonu, miksowanie/sklejanie, spektrogram PNG i statystyki (peak, RMS). Sięgaj po ten skill do szybkiej, jednorazowej obróbki lub analizy nagrania z linii poleceń. Wyzwalacze: „konwertuj audio\", „przytnij nagranie\", „znormalizuj głośność\", „usuń ciszę\", „spektrogram\", „statystyki sygnału\", „redukcja szumu tła\". Do LUFS — pyloudnorm/ffmpeg loudnorm; odszumianie mowy siecią — deep-filter; separacja wokal/instrumenty — demucs; efekty studyjne z VST — pedalboard/lv2apply/carla."
---

# sox (SoX_ng) — obróbka i analiza dźwięku z wiersza poleceń

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

SoX („Swiss Army Knife of sound", wariant SoX_ng 14.7.0.9) to uniwersalne narzędzie do dźwięku: czyta
i zapisuje dziesiątki formatów, ma wbudowany zestaw efektów (głośność, fade, filtry, redukcja szumu,
tempo/wysokość) łączonych w ŁAŃCUCH jednym poleceniem, oraz tryb analityczny (`soxi`, `stat`/`stats`,
`spectrogram`). Zastosowania na serwerze Danaco:

- **Konwersja formatu** — szybka zamiana WAV↔FLAC↔MP3↔OGG bez edytora.
- **Kontrola i normalizacja głośności szczytowej** przed publikacją (lektor, podkład).
- **Przycinanie/łączenie fragmentów** w prostych przypadkach (bez pełnego montażu w DAW).
- **Usuwanie ciszy** z początku/końca/środka (przed TTS/STT albo montażem).
- **Prosta redukcja szumu tła** metodą profilu (`noiseprof`/`noisered`) — szybki „dość dobry" wynik.
- **Diagnostyka nagrania** — `soxi` (metadane), `stat` (peak/RMS), `spectrogram` (kontrola pasma/szumu).

### Kiedy NIE używać i czym zastąpić na tym serwerze

- **Normalizacja do LUFS** (np. -16 LUFS dla podcastu) — `pyloudnorm` (skill `python-dzwiek`) albo
  filtr `loudnorm` w `ffmpeg`; `norm` w SoX robi normalizację SZCZYTOWĄ (peak), nie głośnościową (LUFS).
- **Profesjonalna redukcja szumu mowy** — `deep-filter` (DeepFilterNet, sieć) daje lepszy wynik niż
  klasyczny `noisered` na trudnych nagraniach; SoX wystarcza do prostych przypadków/podglądu.
- **Separacja wokal/instrumenty/perkusja** — `demucs`, nie SoX (SoX filtruje/miksuje cały sygnał, nie
  rozdziela źródeł).
- **Efekty studyjne z wtyczkami VST/LV2 (kompresja, EQ, reverb wysokiej jakości)** — `pedalboard`
  (`python-dzwiek`) albo `lv2apply`/`carla`; wbudowane efekty SoX są podstawowe.

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| `sox` | `/usr/bin/sox` → `sox_ng` (wariant SoX_ng; w PATH, bez nakładki) |
| `soxi` | `/usr/bin/soxi` (informacje o pliku — to `sox --info`) |
| Wersja | SoX_ng v14.7.0.9 (`sox --version`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`, dział `dzwiek` |

Praca bez okna, CPU, bez sieci i modeli. `--multi-threaded`/`--single-threaded` steruje równoległością
przetwarzania kanałów.
**Na tym serwerze (32 rdzenie) zawsze `--single-threaded`** (albo `OMP_NUM_THREADS=1`): pomiar 01.10.2026 –
`sox muzyka.wav -b 16 r48.wav rate 48k` (60 s stereo) domyślnie 1,66 s i 49,7 s czasu procesora (wątki
OpenMP czekają aktywnie), z `--single-threaded` 0,09 s i 0,09 s CPU.

## 3. Pliki tymczasowe i cache

- SoX jest bezstanowy — czyta wejście, pisze wyjście. **Pliki robocze i wyniki do `$TMPDIR`** =
  `/danaco-nexus/danaco-cache/konta/admin/tmp`; wynik docelowy do katalogu projektu. NIGDY do `~` (0750) ani
  `/danaco-nexus/danaco-programs`.
- **NIGDY nie nadpisuj wejścia w miejscu** — `sox plik.wav plik.wav ...` uszkodzi plik (SoX czyta i
  pisze równocześnie). Zawsze inny plik wyjściowy, potem ewentualnie zamień.
- **Formaty stratne (MP3/OGG)** przy każdej konwersji tracą jakość — do wielokrotnej obróbki trzymaj
  materiał w WAV/FLAC (bezstratne), stratny format tylko na końcu.
- Spektrogramy/pliki pośrednie duże (długie nagrania w WAV) — sprzątaj z `$TMPDIR` (dysk 91–92%).

## 4. Model wywołania i przegląd efektów

**Składnia:** `sox [opcje globalne] WEJŚCIE [WEJŚCIE2 ...] WYJŚCIE [efekt1 argumenty] [efekt2 ...]`.
Opcje formatu wyjścia PRZED nazwą pliku wyjściowego: `-r` (częstotliwość, np. 48000), `-b` (bity,
16/24), `-c` (kanały), `-e` (kodowanie). `-n` jako plik = „null" (brak pliku — do analizy: `stat`,
`spectrogram`, albo jako wejście do `synth`).

**Najważniejsze efekty (z ~80 dostępnych):** `norm [dBFS]` (normalizacja szczytowa), `gain`/`vol`
(głośność), `fade` (in/out), `trim` (wytnij zakres czasu), `silence` (usuń ciszę), `rate` (resampling
wysokiej jakości), `tempo`/`speed`/`pitch` (tempo vs wysokość), `remix` (przemapuj kanały),
`channels 1` (do mono), `noiseprof`+`noisered` (redukcja szumu profilem), `compand` (kompresja
dynamiki), `equalizer`/`bass`/`treble`/`highpass`/`lowpass` (filtry), `reverb`/`echo`/`chorus`
(efekty), `synth` (generator), `vad` (wykrywanie mowy), `stat`/`stats`/`spectrogram` (analiza),
`splice` (płynne sklejenie).

Efekty stosowane są PO KOLEI — kolejność ma znaczenie (np. `norm` przed `fade` da inny wynik niż `fade`
przed `norm`). To sedno modelu SoX (sekcja 5a).

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/sox/`.

### Przepis 1 — informacje o pliku (`soxi`) — ZWERYFIKOWANE
```bash
soxi nagranie.wav          # pełne metadane
soxi -D nagranie.wav       # tylko czas trwania w sekundach (do skryptu)
```
Zweryfikowano: `soxi` pokazuje Channels, Sample Rate, Precision, Duration, Bit Rate, Sample Encoding.
`-D` daje samą liczbę sekund (np. `2.000000`) — wygodne w skrypcie. PIERWSZY krok przy każdym nagraniu:
poznaj częstotliwość, kanały, format, zanim zaczniesz obróbkę.

### Przepis 2 — generator tonu testowego (`synth`) — ZWERYFIKOWANE
```bash
sox -n ton.wav synth 2 sine 440 vol 0.5
```
Zweryfikowano: `-n` (brak wejścia) + `synth 2 sine 440` tworzy 2 s sinusa 440 Hz (domyślnie 48000 Hz,
mono, 32-bit). `vol 0.5` zmniejsza amplitudę. Do generowania materiału testowego (jak w tych próbach),
sygnałów odniesienia, ciszy (`synth 1 sine 0`). Typy: `sine`, `square`, `triangle`, `noise`, `brownnoise`.

### Przepis 3 — konwersja formatu z parametrami — ZWERYFIKOWANE (wzorzec)
```bash
sox ton.wav -r 48000 -b 16 gotowe.wav        # WAV 48kHz/16-bit
sox nagranie.wav nagranie.flac               # WAV -> FLAC (bezstratne)
sox nagranie.wav -C 192 nagranie.mp3         # WAV -> MP3 192 kbps
```
Opcje `-r`/`-b`/`-c` PRZED plikiem wyjściowym ustawiają jego parametry; `-C` steruje jakością formatu
stratnego (dla MP3 to bitrate). Zweryfikowano konwersję WAV z resamplingiem. Format wykrywany z
rozszerzenia.

### Przepis 4 — normalizacja szczytowa i fade (`norm`+`fade`) — ZWERYFIKOWANE
```bash
sox ton.wav -r 48000 -b 16 gotowe.wav norm -1 fade 0.2 -0 0.5
```
Zweryfikowano (wynik 2.0 s, 48kHz/16-bit). `norm -1` normalizuje szczyt do -1 dBFS (zapas przed
przesterowaniem), `fade 0.2 -0 0.5` daje 0,2 s narastania i 0,5 s wyciszania (`-0` = pełna długość).
**To normalizacja PEAK, nie LUFS** — do głośności percepcyjnej użyj `loudnorm`/`pyloudnorm`.

### Przepis 5 — przycięcie fragmentu (`trim`) — ZWERYFIKOWANE
```bash
sox ton.wav przyciete.wav trim 0 0.5         # od 0 s, długość 0,5 s
sox nagranie.wav ostatnie.wav trim -3        # ostatnie 3 s
```
Zweryfikowano (0.5 s). `trim POCZĄTEK [DŁUGOŚĆ]`; wartość ujemna początku liczy od końca. Do wycięcia
fragmentu bez otwierania edytora — np. przygotowanie próbki referencyjnej dla klonu głosu (TTS).

### Przepis 6 — usuwanie ciszy (`silence`) — ZWERYFIKOWANE
```bash
sox z_cisza.wav bez_ciszy.wav silence 1 0.1 1%
```
Zweryfikowano: usunął wiodącą ciszę (1.5 s → 1.0 s). `silence 1 0.1 1%` = usuń ciszę z POCZĄTKU
(1 okres, próg 0,1 s, poziom 1% amplitudy). Do usuwania ciszy z obu końców: `silence 1 0.1 1% reverse
silence 1 0.1 1% reverse`. Kluczowe przed TTS/STT i montażem.

### Przepis 7 — statystyki sygnału (`stat`) — ZWERYFIKOWANE
```bash
sox nagranie.wav -n stat 2>&1
```
Zweryfikowano: `Maximum amplitude: 0.500000`, `RMS amplitude: 0.353553`, `Length (seconds): 2.000000`.
`-n` (null output) = tylko analiza. `stat` daje peak, RMS, częstotliwość, DC offset — diagnoza przed
obróbką (czy przesterowane? za cicho? offset DC?). `stats` (nowszy) daje dodatkowe metryki.

### Przepis 8 — spektrogram do wizualnej kontroli (`spectrogram`) — ZWERYFIKOWANE
```bash
sox nagranie.wav -n spectrogram -o widmo.png
```
Zweryfikowano: PNG 944×628. Wizualizacja pasma/energii w czasie — widać szum tła (rozmyte pasmo),
przesterowanie (nasycenie), obcięte pasmo (brak wysokich). Najszybsza diagnoza „co jest nie tak z tym
nagraniem" bez odsłuchu. `-x`/`-y` sterują rozmiarem, `-z` zakresem dynamiki.

### Przepis 9 — resampling wysokiej jakości (`rate`) — ZWERYFIKOWANE 02.10.2026
```bash
sox nagranie.wav -r 24000 wynik.wav rate -v 24000    # do 24kHz, bardzo wysoka jakość
```
Sam `-r` przed plikiem robi resampling, ale efekt `rate -v` daje najwyższą jakość (ważne przy dużej
zmianie częstotliwości). Do dopasowania częstotliwości pod model TTS/STT (np. 24000 Hz dla wielu
modeli głosu) albo pod standard docelowy (44100/48000).

### Przepis 10 — redukcja szumu profilem (`noiseprof`+`noisered`) — ZWERYFIKOWANE 02.10.2026 (pomiar)
```bash
sox nagranie.wav -n trim 0 0.5 noiseprof szum.prof   # profil z fragmentu SAMEGO szumu
sox nagranie.wav czyste.wav noisered szum.prof 0.21   # redukcja wg profilu (0.21 = siła)
```
Dwuetapowo: najpierw `noiseprof` na fragmencie zawierającym TYLKO szum tła, potem `noisered`.
Pomiar (mowa 41 s + szum różowy; Audiobox PQ ze skilla `python-dzwiek`, oryginał 5,42):

| Wariant | PQ | WER (whisperx) |
|---|---|---|
| profil z pierwszych 0,3 s, **w których była już mowa**, siła 0,21 / 0,3 / 0,5 | **4,26 / 3,68 / 3,23** (gorzej niż bez odszumiania) | — |
| profil z czystego szumu, siła 0,21 / 0,3 | 5,84 / 5,69 | 4,3% / 4,3% |
| `deep-filter` | **6,82** | 4,3% |

Wnioski: (1) profil z fragmentu z mową niszczy nagranie — znajdź prawdziwą przerwę
(`ffmpeg -af silencedetect=noise=-35dB:d=0.4`) albo odpuść; (2) nawet poprawny `noisered` daje
niewielki zysk, `deep-filter` wyraźnie lepszy dla mowy; (3) odszumianie nie zmienia zrozumiałości
dla ASR (WER bez zmian) — robi się je dla słuchacza, nie dla transkrypcji. `noisered` zostaw dla
szumu stałego pod muzyką/efektami, gdzie sieć mowy nie pasuje.

### Przepis 11 — sklejanie i miksowanie wielu plików — ZWERYFIKOWANE 02.10.2026
```bash
sox a.wav b.wav c.wav polaczone.wav          # sekwencyjnie (jeden po drugim)
sox -m glos.wav podklad.wav miks.wav         # -m: zmiksuj (nałóż na siebie)
```
Bez `-m` pliki są ŁĄCZONE sekwencyjnie. Oba tryby wymagają zgodnych parametrów — sprawdzone:
`sox_ng: input files must have the same sample-rate` i `… same number of channels` (najpierw
`rate 48000`/`channels 2` na każdym pliku); `-m` MIKSUJE (nakłada) — do dodania podkładu pod lektora. Zadbaj o poziomy (`vol`/`norm`), by
miks się nie przesterował.

### Przepis 12 — tempo vs wysokość (`tempo`/`speed`/`pitch`) — ZWERYFIKOWANE 02.10.2026
```bash
sox nagranie.wav szybsze.wav tempo 1.1       # +10% tempa, TA SAMA wysokość
sox nagranie.wav wyzsze.wav pitch 200        # +200 centów wysokości, TO SAMO tempo
sox nagranie.wav wolniej.wav speed 0.9       # zmienia i tempo, i wysokość (jak zwolnienie taśmy)
```
`tempo` zmienia szybkość zachowując wysokość (do skrócenia/wydłużenia nagrania bez „chipmunka");
`pitch` zmienia wysokość zachowując tempo; `speed` zmienia oba naraz. Wybór zależy od celu —
najczęściej chcesz `tempo` (naturalna mowa szybciej/wolniej). Sprawdzone: `tempo 1.1` skróciło
53,05 s do 48,23 s. Porównanie jakości z `ffmpeg atempo` i `rubberband` — skill `rubberband`.

### Przepis 13 — do mono i przemapowanie kanałów (`channels`/`remix`)
```bash
sox stereo.wav mono.wav channels 1           # zmiksuj do mono
sox wej.wav wyj.wav remix 1                   # tylko kanał 1
sox wej.wav wyj.wav remix 1,2                 # zmiksuj kanały 1 i 2 w jeden
```
`channels 1` uśrednia do mono (częste wymaganie modeli TTS/STT); `remix` daje precyzyjną kontrolę
(który kanał gdzie). Sprawdź `soxi` wejścia, zanim zdecydujesz.

### Przepis 14 — kompresja dynamiki i głośność (`compand`/`gain`) — ZWERYFIKOWANE 02.10.2026
```bash
sox nagranie.wav wyrownane.wav compand 0.3,1 -90,-60,-60,-30,-20,-20 -5   # wyrównaj dynamikę
sox nagranie.wav glosniej.wav gain 3                                       # +3 dB
```
`compand` wyrównuje głośne i ciche fragmenty (mowa o zmiennym poziomie); `gain N` zmienia poziom o N dB
(dodatni głośniej). Do lektora: `compand` + `norm` daje spójny, słyszalny poziom. Pułapka sprawdzona: na nagraniu ze
szczytem blisko 0 dBFS `compand` i `highpass` zgłaszają `clipped 93 samples; decrease volume?` —
zaczynaj łańcuch od `gain -n -3` (normalizacja do −3 dBFS) albo dodaj `-G` (automatyczna ochrona).
Głośność w LUFS ustawiaj osobno (`ffmpeg-normalize`, `mastering.py`).

### Przepis 15 — czyszczenie mowy: dudnienie + detekcja mowy (`highpass`/`vad`) — ZWERYFIKOWANE 02.10.2026
```bash
# usuń niskie dudnienie (pomruk, wiatr, sieć 50 Hz) i przytnij ciszę przed mową
sox nagranie.wav mowa.wav highpass 80 vad -t 3
```
`highpass 80` wycina częstotliwości poniżej 80 Hz (dudnienie, pomruk klimatyzacji, brum sieci) — nie
niosą mowy, tylko szum. `vad` (voice activity detection) obcina ciszę PRZED początkiem mowy (`-t`
steruje progiem); do obcięcia z obu stron: `vad` + `reverse vad reverse`. Ten łańcuch to typowe
przygotowanie surowego nagrania lektora do dalszej obróbki (norm/compand) albo pod model TTS/STT.
Sprawdzone: `highpass 80 vad -t 3 reverse vad -t 3 reverse` skróciło 53,05 s do 51,70 s (cisza
z obu końców), z ostrzeżeniem o przesterowaniu — patrz przepis 14 (`gain -n -3`). Kolejność ważna (sekcja 5a): `highpass` przed `vad`, bo dudnienie mogłoby zaburzyć detekcję mowy.
Zawsze sprawdź wynik `spectrogram` — czy `highpass` nie obciął czegoś potrzebnego (głębokie głosy
męskie mają energię blisko 80–100 Hz, wtedy obniż próg do 60).

## 5a. Model łańcucha efektów (jak SoX myśli)

SoX przetwarza dźwięk jako STRUMIEŃ przechodzący przez łańcuch efektów w kolejności zapisu. Sygnał
wchodzi z pliku (albo z `synth`/wielu plików), przechodzi kolejno przez `efekt1 → efekt2 → ...` i
wychodzi do pliku wyjściowego. Dlatego KOLEJNOŚĆ efektów zmienia wynik: `norm -1 fade 0.2 -0 0.5`
najpierw normalizuje szczyt, potem nakłada wyciszenie na już znormalizowany sygnał; odwrotnie (`fade`
przed `norm`) normalizacja „podniosłaby" wyciszony ogon, psując fade. Ogólna zasada dla mowy: najpierw
czyszczenie (`silence`, `noisered`, `highpass` na dudnienie), potem korekta poziomu (`compand`, `norm`),
na końcu kształt (`fade`) — bo każdy krok pracuje na wyniku poprzedniego.

Opcje formatu należą do PLIKU, przy którym stoją: przed plikiem WYJŚCIOWYM ustawiają jego parametry
(`-r 48000 -b 16 wyjscie.wav`), przed WEJŚCIOWYM opisują plik surowy (raw) bez nagłówka. To częste
źródło pomyłek: `-r 48000` postawione przed wejściem nie „przesamplowuje" — deklaruje, że wejście MA
48 kHz. Do zmiany częstotliwości użyj `-r` przed WYJŚCIEM albo efektu `rate`. `-n` w miejscu pliku to
brak pliku: jako wyjście = tylko analiza (`stat`/`spectrogram`), jako wejście = generator (`synth`).
Zrozumienie tych trzech rzeczy — kolejność efektów, gdzie stoją opcje formatu, rola `-n` — wystarcza,
by czytać i pisać większość poleceń SoX bez zaglądania do manuala.

## 5b. Diagnostyka nagrania (soxi, stat, spectrogram) — jak czytać

Zanim cokolwiek poprawisz, zdiagnozuj — trzy narzędzia dają komplet. `soxi` mówi CO to za plik:
częstotliwość (czy trzeba resamplingu pod model?), kanały (mono/stereo?), głębia/kodowanie, długość.
`stat` mówi JAKI jest sygnał: `Maximum amplitude` bliskie 1,0 (albo równe) sygnalizuje ryzyko/fakt
przesterowania; niskie `RMS amplitude` (np. < 0,05) to nagranie za ciche, wymagające `norm`/`gain`;
niezerowy `DC offset` to przesunięcie linii zera (usuwa `dcshift`/`highpass`). `spectrogram` pokazuje
sygnał W CZASIE i CZĘSTOTLIWOŚCI: równomierne, rozmyte pasmo w tle to szum (kandydat do `noisered`);
poziome „ściany" nasycenia to klipping; nagłe obcięcie górnego pasma to nagranie o niskiej
częstotliwości albo już skompresowane stratnie.

Praktyczny przepływ diagnozy: `soxi plik` (parametry) → `sox plik -n stat` (peak/RMS/offset) →
`sox plik -n spectrogram -o w.png` (obejrzyj widmo). Dopiero z tą wiedzą dobierasz łańcuch efektów:
za cicho → `norm`; szum tła → profil + `noisered`; dudnienie/pomruk → `highpass 80`; przesterowane →
nie da się „odzyskać", ale `norm` zapobiegnie pogłębieniu. Ta rutyna zamienia „coś jest nie tak z
dźwiękiem" w konkretną listę kroków — i jest tania (analiza to ułamki sekundy), więc rób ją zawsze
przed obróbką, a nie zgaduj.

## 6. Łączenie z innymi programami serwera

- **`ffmpeg`** — szersza konwersja (wideo+audio, kontenery), filtr `loudnorm` (LUFS, czego SoX `norm`
  nie robi); SoX celniejszy do klasycznych efektów audio i analizy.
- **`python-dzwiek`** (`pyloudnorm`, `pedalboard`, `matchering`) — normalizacja LUFS, efekty VST,
  mastering; `sox` do szybkich, jednorazowych zadań CLI.
- **`deep-filter`** — neuronowa redukcja szumu mowy (lepsza niż `noisered` na trudnych nagraniach).
- **`demucs`** — separacja źródeł (wokal/instrumenty), której SoX nie robi.
- **TTS/STT** (`lekkie`, `chatterbox`, `whisper`) — SoX przygotowuje wejście: resampling pod model
  (`rate`), do mono (`channels 1`), usunięcie ciszy (`silence`), przycięcie próbki referencyjnej (`trim`).
- **`lv2apply`/`carla`** — wtyczki LV2/efekty studyjne.
- **`identify`** — kontrola PNG spektrogramu.
- **`bramka`** — SoX to narzędzie audio; skrypt go automatyzujący (shell/Python) przechodzi przez
  `bramka` jak każdy kod.
- **Weryfikacja wyniku:** `soxi -D` (długość zgodna z oczekiwaniem), `sox -n stat` (peak/RMS po
  obróbce), `spectrogram` (efekt wizualnie), odsłuch.

## 7. Wydajność

- **Szybki, jednowątkowy w rdzeniu** — większość efektów jest lekka; `--multi-threaded` włącza
  równoległe przetwarzanie KANAŁÓW (zysk głównie dla wielokanałowych plików).
- **`rate -v` (wysoka jakość resamplingu)** jest wolniejszy niż zwykły `-r` — dla dużej zmiany
  częstotliwości warto, dla drobnej wystarcza domyślny.
- **`noisered`/`compand`/`reverb`** liczą więcej niż `trim`/`gain`; dla długich nagrań mierz `hyperfine`.
- **Formaty stratne** (MP3/OGG) kodują wolniej niż zapis WAV/FLAC; do obróbki pośredniej używaj WAV,
  stratny format tylko na końcu (i tylko raz, by nie kumulować strat).
- **Wsad:** SoX per plik w pętli jest szybki; dla setek plików rozważ `xargs -P` (wiele procesów).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik wejściowy uszkodzony po operacji | `sox plik plik ...` (to samo wejście i wyjście) | zawsze inny plik wyjściowy; potem zamień |
| `-r` przed wejściem „nie przesamplował" | opcja przed wejściem OPISUJE plik, nie zmienia go | `-r` przed WYJŚCIEM albo efekt `rate` |
| głośność nie taka jak w innym narzędziu | `norm` to peak, nie LUFS | do LUFS użyj `loudnorm`/`pyloudnorm` |
| „podwodny"/artefaktowy głos po odszumianiu | za silne `noisered` | zmniejsz siłę (0.2–0.3); profil z czystego szumu |
| sklejanie odrzucone / dziwny wynik | pliki o różnych parametrach łączone bez `-m` | ujednolić `rate`/`channels` przed łączeniem |
| miks przesterowany | zsumowane poziomy > 0 dBFS | obniż `vol`/`gain` przed `-m`, potem `norm -1` |
| „chipmunk"/zwolniona taśma zamiast tempa | użyto `speed` zamiast `tempo` | `tempo` (zachowuje wysokość) do zmiany szybkości mowy |
| przesterowane nagranie nie do uratowania | klipping w źródle (widoczny w `stat`/`spectrogram`) | nie da się cofnąć; `norm` zapobiega pogłębieniu, nagraj ponownie |
| `Permission denied` przy zapisie | zapis do `~` (0750) | zapisuj do `$TMPDIR`/projektu |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; wynik tam/w projekcie, nie w `~`.
2. Diagnoza NAJPIERW: `soxi` (parametry) → `sox -n stat` (peak/RMS) → `spectrogram` (widmo).
3. NIGDY wejście = wyjście; opcje formatu (`-r`/`-b`) przed WYJŚCIEM.
4. Kolejność efektów: czyszczenie → poziom → kształt (`silence`/`noisered` → `compand`/`norm` → `fade`).
5. Głośność: `norm -1` (peak, zapas przed 0 dBFS); LUFS → `loudnorm`/`pyloudnorm`.
6. Odszumianie: profil z CZYSTEGO szumu, siła 0.2–0.3; trudne → `deep-filter`.
7. Pod TTS/STT: `rate` (częstotliwość modelu), `channels 1` (mono), `silence`, `trim` próbki.
8. Tempo bez zmiany tonu → `tempo` (nie `speed`); miks → `-m` z kontrolą poziomów.
9. Format pośredni WAV/FLAC (bezstratny); stratny (MP3/OGG) raz, na końcu.
10. Weryfikacja: `soxi -D`, `sox -n stat`, spektrogram, odsłuch.

## 10. Ścieżka nauki

1. **Model wywołania.** Sekcja 5a: wejście → łańcuch efektów → wyjście; kolejność efektów; gdzie stoją
   opcje formatu; rola `-n`. To odblokowuje czytanie każdej komendy SoX.
2. **Diagnoza.** Sekcja 5b + przepisy 1, 7, 8: `soxi`/`stat`/`spectrogram` — zawsze przed obróbką.
3. **Podstawy obróbki.** Przepisy 3–6: konwersja, `norm`/`fade`, `trim`, `silence`. Codzienne zadania.
4. **Poziom i jakość.** Przepisy 9, 14: `rate` (resampling), `compand`/`gain`; peak vs LUFS.
5. **Szum.** Przepis 10: profil + `noisered`; granica z `deep-filter`.
6. **Łączenie i tempo.** Przepisy 11–13: sklejanie/miks (`-m`), `tempo` vs `pitch` vs `speed`, mono.
7. **Integracja.** Sekcja 6: przygotowanie wejścia pod TTS/STT, granice wobec `ffmpeg`/`python-dzwiek`/
   `deep-filter`/`demucs`. SoX to szybki rdzeń CLI, nie DAW ani mastering.

## Licencja

SoX/SoX_ng: **GNU GPL / LGPL** (rdzeń biblioteki LGPL, narzędzie GPL) — wywoływanie jako zewnętrzny
proces na serwerze jest wolne od ograniczeń; niektóre kodeki (MP3) mogą mieć własne warunki, ale
typowe użycie (konwersja, obróbka, analiza) na serwerze jest bez przeszkód licencyjnych.
