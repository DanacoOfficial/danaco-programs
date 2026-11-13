---
skill: airwindows
danaco-id: danaco-id-0481
program: airwindows
plik: references/effect-and-parameter-selection.md
temat: "Dobór efektu Airwindows do opisu brzmienia: mapa potrzeb, zmierzone wartości, zasady wyboru, parametry w skali 0–1 i poziomy wejścia i wyjścia w dB"
---

# Wybór efektu i parametry Airwindows

**Kiedy czytać ten plik.** Sięgnij po niego, gdy klient opisuje brzmienie słowami („ciepło”, „analogowo”, „klej”) i trzeba dobrać efekt, gdy efekt nic nie zmienia albo zmienia za dużo, albo gdy ustawiasz parametry poziomu. Liczby zmierzono 01.10.2026 na danaco-nexus na zdaniu syntezatora mowy (48 kHz), sinusie 1 kHz o poziomie −12 dBFS z `sox` oraz utworach z `/danaco-nexus/danaco-programs/assets/media/muzyka`.

## Źródło listy efektów

- `airwindows lista` podaje 524 efekty Airwindows Consolidated.
- Lista leży w pliku `efekty.tsv` w katalogu programu: nazwa, kategoria, opis, oznaczenia (`Basic`, `Recommended`, `Latest`), wartości domyślne.
- Wtyczka `Airwindows Consolidated.vst3` (także `.lv2` i `.clap` w tym katalogu) jest ładowana przez pedalboard.
- Filtry listy: `airwindows lista --kategoria Reverb` i `airwindows lista --szukaj tape`.

## Mapa potrzeb

THD to zniekształcenia harmoniczne, czyli ile „koloru” dodaje efekt. LU to jednostka różnicy głośności.

| Potrzeba | Kategoria | Kandydaci | Zmierzone przy domyślnych |
|---|---|---|---|
| ciepło, analogowo, delikatne nasycenie | Tape | `ToTape8`, `ToTape9` (Latest) | ToTape8: THD 0,45%, −0,1 LU |
| brzmienie „miksu z konsoli” | Consoles | `Console9Channel`, `Console9Buss`, `PurestConsoleChannel`, `PurestConsoleBuss` (Recommended) | Console7Channel: THD 0,06%, −0,3 LU |
| wyraźny kolor lampy | Saturation | `Tube2`, `Hypersoft` (Recommended) | Tube2: THD 0,56%, +1,0 LU |
| charakter starego sprzętu | Tone Color, Distortion | `BussColors4`, `Mackity` (Recommended) | BussColors4: THD 1,5%; Mackity 0,02% |
| brud, lo-fi, zużyta taśma | Tape, Lo-Fi | `IronOxide5`, `GrooveWear`, `Flutter2` | IronOxide5: THD 2,0%, +7,3 LU, rozjaśnia (środek widma 1,1 do 4,0 kHz) |
| wyrównanie lektora lub podcastu | Dynamics | `Podcast`, `PodcastDeluxe` | mowa: +4,2 i +3,5 LU, crest 17,4 do 11,1 i 11,5 dB |
| klej na sumie, łagodna kompresja | Dynamics | `Logical4`, `Pressure4`, `Pop3`, `BeziComp` | mowa: crest 17,4 do 17,2 (Logical4) i 16,1 (Pressure4) |
| syczące „s” | Brightness | `DeBess` (Recommended), `DeEss` | domyślnie `intense=0`: nic nie robi |
| powietrze, jasność góry | Brightness | `Air4` (Recommended) | domyślnie neutralny (`ratio=0`) |
| przestrzeń, pomieszczenie | Reverb, Ambience | `Chamber`, `CreamCoat`, `kCathedral5`, `Galactic`, `ClearCoat` | Galactic: domyślnie 100% wet |
| ścięcie szczytów bez pompowania | Clipping | `ClipOnly3`, `ADClip9` | mowa: true peak 0,0 do −0,8 i −0,7 dBTP, głośność bez zmian |
| zmiana długości słowa na 16 bit | Dithers, Utility | `PaulDither`, `Monitoring3` | ostatni krok przed zapisem 16 bit |

Zasady wyboru efektu opisuje `SKILL.md`, w rozdziale 5.

## Parametry

- `airwindows parametry NAZWA` wypisuje nazwy parametrów, na przykład dla Galactic: `replace`, `brightness`, `detune`, `bigness`, `dry_wet`, `input_level`, `output_level`, `mono_behaviour`.
- Nazwy pochodzą z wtyczki: małe litery, `_` zamiast spacji (`Dry/Wet` to `dry_wet`).
- Kilka parametrów w jednym `-e` rozdziel przecinkiem: `-e "Galactic:bigness=0.5,dry_wet=0.25"`.
- Wartości zawsze w skali 0–1 (surowa `raw_value`), także gdy opis podaje Hz albo dB.

## Poziomy wejścia i wyjścia (`input_level`, `output_level`)

Skala surowa 0–1 jest nieliniowa w decybelach:

| raw | 0,1 | 0,2 | 0,3 | 0,35 | 0,4 | 0,45 | 0,5012 | 0,6 | 0,7 | 1,0 |
|---|---|---|---|---|---|---|---|---|---|---|
| dB | −42 | −23,9 | −13,4 | −9,4 | −5,9 | −2,8 | 0 | +4,7 | +8,7 | +18 |

- Wartość 0,5012 oznacza brak zmiany poziomu.
- `output_level` około 0,4 obniża poziom o 6 dB i chroni przed przesterem po efekcie.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| efekt nic nie zmienia | domyślne ustawienia neutralne | ustaw parametry, zmierz |
| głos „w studni” | Galactic domyślnie `dry_wet=1.0` | `dry_wet` 0,1–0,25 |
| wartość spoza zakresu zniekształca efekt | skala 0–1, nie jednostki | podawaj surowe wartości |
| `KeyError: '…'` | zła nazwa parametru | `airwindows parametry NAZWA` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `airwindows` · danaco-id-0481 · plik `references/effect-and-parameter-selection.md`
