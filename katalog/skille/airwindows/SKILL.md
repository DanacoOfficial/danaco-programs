---
name: airwindows
description: "Airwindows Consolidated (524 efekty: taśma, konsola, saturacja, kompresja, de-esser, pogłos, dither) na plikach audio bez okna przez polecenie airwindows oraz ffmpeg-normalize 1.42 (dwuprzebiegowa normalizacja EBU R128 do LUFS z limitem true peak, także ścieżki w wideo). Skill uczy doboru efektu do brzmienia, pomiaru, co efekt zmienił (głośność, THD, jasność, crest — references/pomiar_efektu.py), porównania A/B przy wyrównanej głośności i pułapek: wynik zawsze 16 bit (przester), pogłos ucięty na końcu pliku, domyślny pogłos 100% wet, ffmpeg-normalize bez -ar daje 192 kHz i spłaszcza dynamikę do LRA 7. Sięgaj przy „ciepło taśmy”, „pogłos na lektorze”, „wyrównaj głośność do -14/-16/-23 LUFS”, „znormalizuj dźwięk w filmie”. Mastering z kontrolą LRA w Pythonie → python-dzwiek; łańcuch wielu wtyczek i syntezatory → python-dawdreamer."
---

# airwindows + ffmpeg-normalize — barwa dźwięku i głośność dostawy

Dwa narzędzia ostatniego etapu obróbki gotowego pliku audio: `airwindows` nadaje charakter
(taśma, konsola, saturacja, kompresja, pogłos), `ffmpeg-normalize` ustawia głośność do normy
platformy. Kolejność zawsze ta sama: **najpierw barwa, na końcu głośność**, bo efekty zmieniają
głośność (zmierzone niżej: od −0,6 do +7,3 LU).

Wszystkie liczby w tym skillu sprawdzono 01.10.2026 na danaco-nexus na zdaniu z Pipera
(`pl_PL-darkman-medium`, 48 kHz), sinusie 1 kHz −12 dBFS z `sox` oraz utworach Kevina MacLeoda
(„Cloud Dancer”, „Feather Waltz”) z `/danaco/programy/zasoby/media/muzyka`.

## 1. Polecenia i ścieżki

| Element | Wartość |
|---|---|
| `airwindows` | nakładka → `python-dzwiek …/dzwiek/airwindows/program/airwindows.py`; wtyczka `Airwindows Consolidated.vst3` (też `.lv2`, `.clap` w tym katalogu) ładowana przez pedalboard |
| Lista efektów | `…/airwindows/program/efekty.tsv`: nazwa, kategoria, opis, **oznaczenia** (`Basic`, `Recommended`, `Latest`), wartości domyślne |
| `ffmpeg-normalize` | 1.42.0, własne środowisko; nakładka ustawia `FFMPEG_PATH` |
| Pomiar efektu | `references/pomiar_efektu.py` (ten skill), uruchamiany `python-dzwiek` |
| Raport pliku | `python-dzwiek /danaco/programy/katalog/skille/python-dzwiek/references/raport_audio.py` |

```bash
airwindows lista [--kategoria Reverb] [--szukaj tape]      # nazwa, kategoria, opis (0,02 s)
airwindows parametry Galactic                               # nazwy parametrów, wartości 0–1, opis jednostek
airwindows zastosuj we.wav wy.wav -e "ToTape8" -e "Galactic:bigness=0.5,dry_wet=0.25"   # łańcuch po kolei
ffmpeg-normalize we.wav -o wy.wav -t -16 -tp -1 -ar 48000 -f
```

Operacje są lekkie: 5,5 s mowy przez Galactic w 0,18 s, normalizacja filmu 6 s w 0,2 s.

## 2. Wybór efektu: od opisu brzmienia do nazwy

Klient mówi językiem wrażeń, nie nazw wtyczek. Mapa sprawdzona pomiarem (sinus 1 kHz −12 dBFS,
ustawienia domyślne; THD — zniekształcenia harmoniczne, czyli ile „koloru” dodaje efekt):

| Potrzeba | Kategoria | Kandydaci (oznaczenie z `efekty.tsv`) | Zmierzone przy domyślnych |
|---|---|---|---|
| „ciepło”, „analogowo”, delikatne nasycenie | Tape | `ToTape8`, `ToTape9` (Latest) | ToTape8: THD 0,45%, −0,1 LU |
| brzmienie „miksu z konsoli” | Consoles | `Console9Channel`/`Console9Buss`, `PurestConsoleChannel`/`Buss` (Recommended) | Console7Channel: THD 0,06%, −0,3 LU |
| wyraźny kolor lampy | Saturation | `Tube2`, `Hypersoft` (Recommended) | Tube2: THD 0,56%, **+1,0 LU** |
| charakter starego sprzętu | Tone Color, Distortion | `BussColors4`, `Mackity` (Recommended) | BussColors4: THD 1,5%; Mackity 0,02% |
| brud, lo-fi, zużyta taśma | Tape, Lo-Fi | `IronOxide5`, `GrooveWear`, `Flutter2` | IronOxide5: THD 2,0%, **+7,3 LU**, rozjaśnia (środek widma 1,1 → 4,0 kHz) |
| wyrównanie lektora/podcastu | Dynamics | `Podcast`, `PodcastDeluxe` | mowa: +4,2 / +3,5 LU, crest 17,4 → 11,1 / 11,5 dB |
| „klej” na sumie, łagodna kompresja | Dynamics | `Logical4`, `Pressure4`, `Pop3`, `BeziComp` | mowa: crest 17,4 → 17,2 (Logical4), 16,1 (Pressure4) |
| syczące „s” | Brightness | `DeBess` (Recommended), `DeEss` | domyślnie `intense=0` — nic nie robi |
| „powietrze”, jasność góry | Brightness | `Air4` (Recommended) | domyślnie neutralny (`ratio=0`) |
| przestrzeń, pomieszczenie | Reverb, Ambience | `Chamber`, `CreamCoat`, `kCathedral5`, `Galactic` (pady, ambient), `ClearCoat` | Galactic: domyślnie 100% wet |
| ścięcie szczytów bez pompowania | Clipping | `ClipOnly3`, `ADClip9` | mowa: TP 0,0 → −0,8 / −0,7 dBTP, głośność bez zmian |
| zmiana długości słowa na 16 bit | Dithers, Utility | `PaulDither`, `Monitoring3` | ostatni krok przed zapisem 16 bit |

Zasady wyboru:
1. Zacznij od pozycji `Recommended`/`Latest`: `awk -F'\t' '$6 ~ /Recommended/' …/efekty.tsv`.
2. **Ustawienia domyślne bywają neutralne** (Density, DeBess, Air4 — THD 0,003%, zero zmiany) albo
   skrajne (Galactic 100% wet, IronOxide5 +7 LU). Zawsze `airwindows parametry` przed użyciem
   i pomiar po (przepis 2).
3. Na lektorze: najwyżej jeden efekt barwy + ewentualnie de-esser i lekki pogłos (wet 0,1–0,25).
   Saturacja powyżej ok. 1% THD jest słyszalna jako brud na głosie.
4. Na muzyce gotowej (master z biblioteki) efekty barwy rzadko pomagają — tam liczy się głównie
   głośność dostawy (sekcja 4).

## 3. Przepisy airwindows

### Przepis 1. Bezpieczne wejście: zapas i dopełnienie ciszą

```bash
sox --single-threaded we.wav -e floating-point -b 32 we_f.wav gain -3 pad 0 3   # zapas 3 dB, 3 s ciszy na ogon
airwindows zastosuj we_f.wav wy.wav -e "ToTape8" -e "Galactic:bigness=0.5,dry_wet=0.25"
sox --single-threaded wy.wav wy_trim.wav reverse silence 1 0.02 -60d reverse      # utnij ciszę za ogonem
```

Dlaczego każdy krok:
- **Wynik `airwindows zastosuj` jest zawsze 16-bit PCM** (także z wejścia float). Próbka powyżej
  0 dBFS zostaje obcięta: `Density:density=0.8` na mowie dał 96 699 obciętych próbek przy wejściu
  16 i 32 bit. Zapas na wejściu (`gain -3`) albo parametr `output_level` (tabela niżej) chroni przed
  przesterem; ostateczny poziom i tak ustawia normalizacja (sekcja 4).
- **Wynik ma długość wejścia — ogon pogłosu jest ucinany.** Galactic na mowie bez dopełnienia:
  ostatnie 200 ms −28,7 dBFS (twarde urwanie). Z `pad 0 3`: ogon opada 5,5 s → −35, 6,5 s → −49,
  7,5 s → −64, 8,4 s → −75 dBFS; przycięcie na −60 dB skróciło plik z 8,50 do 7,34 s.
- Częstotliwość próbkowania zostaje wejściowa — przygotuj od razu docelową (48 kHz wideo).

Parametry poziomu wtyczki (`input_level`, `output_level`) mają skalę surową 0–1 nieliniową w dB:

| raw | 0,1 | 0,2 | 0,3 | 0,35 | 0,4 | 0,45 | 0,5012 | 0,6 | 0,7 | 1,0 |
|---|---|---|---|---|---|---|---|---|---|---|
| dB | −42 | −23,9 | −13,4 | −9,4 | −5,9 | −2,8 | 0 | +4,7 | +8,7 | +18 |

### Przepis 2. Zmierz, co efekt zrobił

```bash
R=/danaco/programy/katalog/skille/airwindows/references
airwindows zastosuj mowa.wav po.wav -e Podcast
python-dzwiek $R/pomiar_efektu.py mowa.wav po.wav            # trzeci argument "sinus" dodaje THD (sinus 1 kHz)
# głośność -17.3 -> -13.2 LUFS (+4.2), true peak 0.0 -> -1.7 dBTP, środek widma 1302 -> 1618 Hz
# współczynnik szczytu (crest) 17.4 -> 11.1 dB
```

Jak czytać:
- **Zmiana głośności** > 1 LU — efekt „oszukuje” porównanie (głośniej = „lepiej”); do odsłuchu A/B
  wyrównaj głośność (przepis 3).
- **Crest** (szczyt/RMS): spadek o 3–6 dB = wyraźna kompresja; mowa 12–14 dB po kompresji brzmi
  radiowo, poniżej ~9 dB męcząco.
- **Środek widma** w górę = jaśniej (Podcast: +316 Hz), w dół = ciemniej (taśma).
- **THD** na sinusie: < 0,1% praktycznie przezroczysty, 0,3–1% słyszalne ciepło, > 2% wyraźny brud.

Sygnał testowy: `sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB`.

### Przepis 3. Porównanie A/B przy wyrównanej głośności

```bash
for f in oryginal.wav wariant_a.wav wariant_b.wav; do
  ffmpeg-normalize "$f" -o "ab_${f}" -t -20 -tp -3 -ar 48000 -f
done
```

Dopiero tak wyrównane pliki porównuj odsłuchem albo oceną Audiobox (`ocena_aes.py` ze skilla
`python-dzwiek`: spadek PQ > 0,3 = efekt szkodzi). Bez wyrównania głośniejszy wariant zawsze
wydaje się lepszy.

### Przepis 4. Nazwy efektów i parametrów — dwie różne pułapki

```bash
airwindows zastosuj a.wav b.wav -e NieIstniejacyEfekt   # czytelny błąd: nieznany efekt: … (airwindows lista --szukaj ...)
airwindows zastosuj a.wav b.wav -e "Galactic:big=0.3"    # surowy KeyError: 'big' (kod 1)
airwindows parametry Galactic                            # replace brightness detune bigness dry_wet input_level output_level mono_behaviour
```

Nazwy parametrów pochodzą z wtyczki (małe litery, `_` zamiast spacji: `Dry/Wet` → `dry_wet`). Kilka
parametrów w jednym `-e` oddziel przecinkiem. Wartości zawsze w skali 0–1, także gdy opis podaje
Hz albo dB.

### Przepis 5. Seria plików

```bash
mkdir -p barwa
for f in lektor/*.wav; do
  sox --single-threaded "$f" -e floating-point -b 32 "$TMPDIR/we.wav" gain -3 pad 0 1
  airwindows zastosuj "$TMPDIR/we.wav" "barwa/$(basename "$f")" -e ToTape8 -e "DeBess:intense=0.3"
done
ffmpeg-normalize barwa/*.wav -of gotowe/ -ext wav -t -16 -tp -1.5 -ar 48000 -f
```

## 4. ffmpeg-normalize — głośność dostawy

Filtr `loudnorm` w dwóch przebiegach: pomiar, potem korekta. Liniowo (samo wzmocnienie), jeśli się
da; inaczej przechodzi w tryb **dynamiczny** (kompresuje). Cele: YouTube/Spotify −14 LUFS,
podcast i Apple −16, lektor mono −19, telewizja EBU R128 −23; sufit −1 dBTP (−2 przy MP3/AAC
niskiej przepływności).

### Przepis 6. Normalizacja z pełną kontrolą

```bash
ffmpeg-normalize we.wav -o wy.wav -t -14 -tp -1 -ar 48000 -f
python-dzwiek …/python-dzwiek/references/raport_audio.py wy.wav     # sprawdź LUFS, TP, LRA
```

Zmierzone pułapki:
- **Bez `-ar` wynik ma 192 kHz** (tryb dynamiczny podnosi częstotliwość; plik 4× większy).
  W filmie bez `-ar` ścieżka AAC wyszła 96 kHz. Zawsze `-ar 48000` (wideo) albo `-ar 44100` (muzyka).
- **Tryb dynamiczny spłaszcza dynamikę do LRA 7.** Walc o LRA 12,9 → 6,5 LU (−14 LUFS). Komunikat
  `Normalization will revert to dynamic mode` to sygnał, że zmienisz charakter utworu.
- **Liniowo się nie da, gdy szczyt nie pozwala**: Cloud Dancer (true peak wejścia +3,0 dBTP) przy
  −14 LUFS przeszedł w tryb dynamiczny; wynik −14,2 LUFS, ale **true peak −0,77 dBTP — ponad sufitem
  −1**. Przy surowych wymaganiach ustaw `-tp` o 0,5 dB niżej niż wymóg.
- Domyślne `-tp` to −2,0, domyślny cel −23 (telewizja) — przy innym przeznaczeniu podaj `-t`.
- Bez `-ext`/`-o` z rozszerzeniem wynik dostaje kontener `.mkv`, nawet dla WAV.

Decyzja dla muzyki dynamicznej (LRA > 10): obniż cel (−16…−18) i dodaj
`--keep-lra-above-loudness-range-target`; walc do −18: LRA 10,5, TP −0,99. Jeśli liczy się
każdy LU dynamiki, użyj `mastering.py` ze skilla `python-dzwiek` (limiter tylko na szczytach):
ten sam walc do −18 LUFS zachował LRA 11,8 przy TP −1,3 dBTP.

### Przepis 7. Dźwięk w filmie

```bash
ffmpeg-normalize film.mp4 -o film_n.mp4 -t -16 -tp -1.5 -ar 48000 -c:a aac -b:a 160k -f
ffprobe -v error -show_entries stream=codec_name,sample_rate -of csv=p=0 film_n.mp4   # h264 / aac,48000
```

Obraz jest kopiowany bez ponownego kodowania (domyślne `-c:v copy`); 6 s filmu w 0,2 s.
Bez `-c:a` MP4 dostał AAC z domyślną przepływnością (dla WAV domyślny jest PCM o głębi wejścia) —
podawaj `-c:a`/`-b:a` jawnie, żeby kontrolować jakość ścieżki.

### Przepis 8. Sam pomiar (bez zapisu) i seria

```bash
ffmpeg-normalize we.wav --print-stats -n           # JSON: input_i, input_tp, input_lra; nic nie zapisuje
ffmpeg-normalize *.wav -of znormalizowane/ -ext wav -t -16 -tp -1.5 -ar 48000 -f
```

Katalog `-of` powstaje sam. Każdy plik normalizowany osobno do celu — seria ma równą głośność,
ale różną dynamikę; dla albumu, w którym ciche utwory mają zostać ciche, normalizuj całość jednym
wzmocnieniem (zmierz sumę, policz wzmocnienie, zastosuj `sox gain`).

## 5. Łańcuchy

- **Lektor reklamowy**: synteza (`piper`, `chatterbox`, `python-lektor-*`) → `deep-filter` (tylko
  nagrania z mikrofonu) → przepis 1 (`DeBess`, `ToTape8`, pogłos wet ≤ 0,2) → przepis 2 →
  `ffmpeg-normalize -t -16 -tp -1.5 -ar 48000` → `raport_audio.py`.
- **Podcast**: nagranie → `deep-filter` → `PodcastDeluxe` → przepis 6 (−16 stereo / −19 mono).
- **Podkład pod lektora**: utwór → `raport_audio.py` (true peak!) → przepis 6 (−20…−24, żeby siedział
  pod głosem) albo `ffmpeg sidechaincompress` z lektorem.
- **Dźwięk z filmu klienta**: przepis 7; gdy dialog ginie w muzyce — separacja (`python-dzwiek`,
  przepis 6 tam) i osobny miks.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trzaski, płaski szczyt po efekcie | wynik 16 bit, przekroczenie 0 dBFS | `gain -3` na wejściu albo `output_level` ≈ 0,4 (−6 dB) |
| pogłos urywa się na końcu | wynik ma długość wejścia | `pad 0 3` przed, przycięcie `silence` po (przepis 1) |
| głos „w studni”, niezrozumiały | Galactic domyślnie `dry_wet=1.0` | `dry_wet` 0,1–0,25 |
| efekt nic nie zmienia | domyślne ustawienia neutralne (DeBess, Air4, Density) | ustaw parametry, zmierz (przepis 2) |
| `KeyError: '…'` | zła nazwa parametru | `airwindows parametry <efekt>` |
| wynik 192 kHz albo AAC 96 kHz | ffmpeg-normalize bez `-ar` | `-ar 48000` |
| dynamiczny utwór „spłaszczony” | tryb dynamiczny loudnorm, LRA 7 | niższy cel + `--keep-lra-above-loudness-range-target` albo `mastering.py` |
| true peak ponad wymaganiem | loudnorm dynamiczny nie trzyma sufitu co do 0,3 dB | `-tp` o 0,5 dB niżej, kontrola `raport_audio.py` |
| wynik w `normalized/*.mkv` | brak `-o`/`-ext` | `-o plik.wav` albo `-ext wav` |

## 7. Kontrola przed oddaniem

1. `raport_audio.py`: LUFS w celu ±1, TP ≤ sufit, 0 próbek obciętych, sr zgodne z zamówieniem.
2. `pomiar_efektu.py` oryginał → wynik: zmiana barwy zamierzona, crest nie poniżej ~9 dB (mowa).
3. Długość: pogłos ma pełny ogon, początek nieucięty.
4. Odsłuch A/B przy wyrównanej głośności (przepis 3).

## 8. Licencje

Airwindows (kod efektów Chrisa Johnsona) — MIT; wtyczka Consolidated zbudowana na JUCE — GPL-3.0
(`LICENSE.gpl3`), co dotyczy rozpowszechniania samej wtyczki, nie przetworzonego dźwięku.
ffmpeg-normalize — MIT. Przetworzony dźwięk można dostarczać klientom bez dodatkowych obowiązków;
nie rozpowszechniaj plików wtyczki poza serwerem.
