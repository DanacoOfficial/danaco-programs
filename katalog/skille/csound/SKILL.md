---
name: csound
description: "Syntezuje i przetwarza dźwięk zapisany w kodzie (Csound 6.18, double samples): orkiestra i partytura w pliku .csd, render do WAV bez okna w ułamku sekundy, oscylatory ograniczone pasmowo, obwiednie, filtry, pogłos reverbsc, opóźnienie, przetwarzanie gotowego WAV (diskin), powtarzalna losowość (seed), warianty z makr partytury. Używaj zawsze, gdy trzeba wygenerować ton albo sygnał testowy o dokładnej częstotliwości, syntetyczny efekt dźwiękowy lub dżingiel z kodu, przetworzyć nagranie opcodem, którego nie ma w sox i ffmpeg, albo zrobić powtarzalny bajt w bajt efekt. Muzykę z opisu tworzy acestep-ace-synth, sample SFZ gra sfizz_render, syntezę Faust kompiluje faust, prostą obróbkę robi sox, mastering python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0491
  program: csound
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "6.18"
---

# csound — synteza i przetwarzanie dźwięku z kodu

`csound` (`/danaco-nexus/danaco-programs/bin/csound` → `/usr/bin/csound`, Csound 6.18 „double
samples”) kompiluje orkiestrę (instrumenty z opcode'ów DSP) i wykonuje partyturę (zdarzenia w czasie)
z jednego pliku `.csd`. Render offline trwa ułamki sekundy na sekundy dźwięku. Bez sieci i GPU.

## Kiedy `csound`, a kiedy inny program

| Zadanie | Program |
|---|---|
| ton testowy, sygnał kalibracyjny, efekt z kodu, powtarzalny wynik | `csound` |
| muzyka z opisu tekstowego | `acestep-ace-synth` |
| melodia na bibliotece sampli SFZ | `sfizz_render` |
| konwersja, przycięcie, normalizacja | `sox`, `ffmpeg`, `ffmpeg-normalize` |
| mastering, LUFS, efekty VST3 | `python-dzwiek` |
| lektor | `python-lektor-voxcpm`, `piper` |

## Plik .csd i opcje

```
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 48000      ; częstotliwość próbkowania
ksmps = 32      ; próbek na blok sterowania (k)
nchnls = 2      ; kanały — zgodnie z liczbą argumentów outs i diskin
0dbfs = 1       ; 0 dBFS = amplituda 1
instr 1
  aenv linen ampdb(p4), 0.01, p3, 0.2   ; obwiednia w a, nie w k
  asig poscil aenv, cpspch(p5)          ; sinus; piła i prostokąt — vco2
  outs asig, asig
endin
</CsInstruments>
<CsScore>
i 1 0 1 -12 8.09   ; instrument, start, czas, p4 = dB, p5 = A5 (440 Hz)
e
</CsScore>
</CsoundSynthesizer>
```

| Flaga | Działanie |
|---|---|
| `-o PLIK` | plik wyniku (nadpisuje `<CsOptions>`); bez `-o` Csound próbuje grać na żywo i kończy się błędem |
| `-W` | WAV (domyślnie AIFF) |
| `-d`, `-m0` | bez okien, minimalny dziennik |
| `-n` | wykonanie bez zapisu (test składni) |
| `-r N` | nadpisuje `sr` (np. 48000 pod wideo) |
| `-3`, `-f` | 24 bit, 32 bit float (float nie przycina przesterowań) |
| `--smacro:NAZWA=WART`, `--omacro:NAZWA=WART` | makro partytury albo orkiestry (`$NAZWA`); w `<CsOptions>` makra się nie rozwijają |

`csound --version` bez `</dev/null` czeka na stdin. Zmienne `a` liczą się co próbkę, `k` co blok
`ksmps`, `i` raz na nutę. Wysokość: `cpspch(8.09)` (oktawa.półton), `cpsmidinn(69)` albo liczba w Hz.

## Przepisy

### Przepis 1. Render i kontrola, że coś zagrało

```bash przepis
csound -o akord.wav --smacro:DB=-18 "$SKILL_DIR/assets/akord.csd" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E 'errors in performance|samples out of range' | sort -u
csound -o glosny.wav --smacro:DB=-3 "$SKILL_DIR/assets/akord.csd" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -c 'samples out of range: *0 ' || true
ffprobe -v error -show_entries stream=sample_rate,channels -of csv=p=0 akord.wav
# oczekiwane: 0 errors in performance
# oczekiwane: overall samples out of range:        0        0
# oczekiwane: 48000,2
```

Plik `assets/akord.csd` gra trzy piły `vco2` przez `moogladder` z poziomem głosu z makra `DB`.
`0 errors in performance` nie wystarcza: błąd typu argumentu opcode'u też kończy się renderem ciszy
z `overall amps: 0.0`. Sprawdzaj `overall amps` (powyżej 0, poniżej 1) i `samples out of range` (0).
Trzy głosy po −18 dB dają szczyt 0,24; po −3 dB szczyt 1,27 i 273 przycięte próbki na kanał. Suma
szczytów głosów ≤ 0,7, szczyt renderu ≤ −3 dBFS przed dalszą obróbką.

### Przepis 2. Aliasing: oscylator z tablicy a vco2

```bash przepis
for i in 1 2; do csound -o al$i.wav --smacro:INSTR=$i "$SKILL_DIR/assets/alias.csd" >/dev/null 2>&1; done
python-dzwiek "$SKILL_DIR/scripts/widmo.py" 3520 al1.wav al2.wav
# oczekiwane: al1.wav: energia poza harmonicznymi
# oczekiwane: al2.wav: energia poza harmonicznymi
```

Piła 3520 Hz z tablicy GEN07 (`oscili`) ma harmoniczne powyżej Nyquista, które odbijają się jako
metaliczne tony: −10,3 dB energii poza harmonicznymi; `vco2` (ograniczony pasmowo) −81,0 dB. Reguła:
piła, prostokąt, trójkąt → `vco2`; sinus → `poscil` albo `oscili` z GEN10.

### Przepis 3. Trzaski: obwiednia w a, nie w k

```bash przepis
for i in 1 2 3; do csound -o k$i.wav --smacro:INSTR=$i "$SKILL_DIR/assets/klik.csd" >/dev/null 2>&1; done
python-dzwiek "$SKILL_DIR/scripts/klik.py" k1.wav k2.wav k3.wav
# oczekiwane: k2.wav: skok na brzegu / skok w środku = 1.0
```

Bez obwiedni stosunek 16,0 (wyraźny trzask), obwiednia `linen` 5 ms jako sygnał `a` — 1,0, ta sama
jako `k` przy `ksmps = 32` — 3,0 (schodki). Każda nuta potrzebuje co najmniej 2–5 ms wejścia i wyjścia
w zmiennej `a`.

### Przepis 4. Przetworzenie gotowego WAV: filtr i pogłos

```bash przepis
sox -n -r 48000 -c 2 -b 16 we.wav synth 2 pluck C3 vol 0.5 2>/dev/null
csound -o poglos.wav "$SKILL_DIR/assets/poglos.csd" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -c 'INIT ERROR' || true
soxi -D poglos.wav
# oczekiwane: 0
# oczekiwane: 3.000000
```

`assets/poglos.csd` czyta `we.wav` z katalogu bieżącego (`diskin` z dwoma wyjściami), filtruje
`butterlp` i dodaje `reverbsc`. Liczba wyjść `diskin` musi równać się liczbie kanałów pliku (mono — 1, stereo — `aL, aR`), inaczej
`INIT ERROR … number of output args inconsistent` i nuta jest pomijana. Partytura dłuższa niż plik
(3 s wobec 2 s) zostawia czas na ogon pogłosu. `reverbsc` bierze i zwraca parę L, R.

### Przepis 5. Powtarzalna losowość i warianty z makr

```bash przepis
csound -o a.wav --omacro:F=440 "$SKILL_DIR/assets/los.csd" >/dev/null 2>&1
csound -o b.wav --omacro:F=440 "$SKILL_DIR/assets/los.csd" >/dev/null 2>&1
csound -o c.wav --omacro:F=660 "$SKILL_DIR/assets/los.csd" >/dev/null 2>&1
cmp -s a.wav b.wav && echo "identyczne"
cmp -s a.wav c.wav || echo "wariant inny"
# oczekiwane: identyczne
# oczekiwane: wariant inny
```

Jawne `seed 42` daje bajtowo ten sam wynik przy każdym renderze (bez niego ziarno pochodzi z zegara).
`--omacro` podstawia makra orkiestry, `--smacro` partytury — tak powstają warianty jednego pliku
(częstotliwości, poziomy) w pętli powłoki z osobnym `-o` dla każdego.

## Głośność i obróbka po renderze

Mierz i normalizuj po renderze: `ffmpeg -i wynik.wav -af ebur128=peak=true -f null -` albo
`ffmpeg-normalize wynik.wav -o final.wav -t -16 -tp -1.5 -ar 48000`. Cele: dźwięki interfejsu
−20…−16 LUFS, sieć i podcast −16, platformy streamingowe −14; true peak ≤ −1 dBTP. Przy niepewnym
poziomie renderuj `-f` (32 bit float nie przycina), a głośność ustaw dopiero potem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `INIT ERROR … number of output args inconsistent` | `diskin` z inną liczbą wyjść niż kanałów pliku | mono 1, stereo 2 |
| błąd urządzenia dźwięku | brak `-o` | `-o plik.wav -W` |
| cisza mimo `0 errors` | zły typ argumentu, zerowa amplituda | sprawdź `overall amps` |
| `samples out of range` > 0 | suma głosów powyżej 0 dBFS | ścisz głosy albo `-f` |
| plik o nazwie `$WY` | makro w `<CsOptions>` | nazwę wyjścia podaj w `-o` |
| metaliczne tony wysokich nut | aliasing tablicy | `vco2` |
| trzask na początku nuty | brak obwiedni albo obwiednia `k` | `linen`/`madsr` w `a` |
| `csound --version` wisi | czeka na stdin | `</dev/null` |
| `Csound Command ERROR: too many arguments` | `<CsOptions>` i opcje w jednym wierszu | znaczniki `<CsOptions>` w osobnych wierszach |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/widmo.py` | gdy trzeba zmierzyć aliasing (energię poza harmonicznymi) renderu (przepis 2) |
| `scripts/klik.py` | gdy trzeba sprawdzić trzaski na brzegach nut (przepis 3) |
| `assets/alias.csd` | wzorzec porównania `oscili` z tablicą i `vco2` (przepis 2) |
| `assets/klik.csd` | wzorzec porównania obwiedni (przepis 3) |
| `assets/akord.csd` | akord trzech pił `vco2` przez `moogladder` z poziomem z makra `DB` (przepis 1) |
| `assets/poglos.csd` | filtr i pogłos na pliku stereo `we.wav` (przepis 4) |
| `assets/los.csd` | powtarzalna losowość z `seed` i częstotliwość z makra `F` (przepis 5) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csound` · danaco-id-0491 · plik `SKILL.md`
