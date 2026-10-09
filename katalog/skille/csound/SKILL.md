---
name: csound
description: "Csound 6.18 — synteza i przetwarzanie dźwięku pisane w kodzie (orkiestra + partytura w pliku `.csd`), render do WAV bez okna w ułamku sekundy. Do proceduralnych efektów DSP, precyzyjnych sygnałów testowych, syntetycznych brzmień i przetwarzania nagrań opcodami (filtry, pogłos, obwiednie), nie do muzyki z opisu tekstowego. Sięgaj po ten skill przy „wygeneruj ton/sygnał testowy o dokładnej częstotliwości”, „syntetyczny dźwięk/efekt z kodu”, „przetwórz WAV filtrem/pogłosem proceduralnie”, „reprodukowalny efekt dźwiękowy”, „synteza subtraktywna/addytywna”, „render .csd do WAV”."
license: Csound — LGPL-2.1 — bez ograniczeń użycia komercyjnego (biblioteka współdzielona).
---

# csound — synteza i przetwarzanie dźwięku z kodu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`csound` to język i silnik syntezy dźwięku: opisujesz **orkiestrę** (instrumenty złożone z opcode'ów DSP)
i **partyturę** (zdarzenia w czasie) w jednym pliku `.csd`, a Csound renderuje wynik do WAV bez okna,
zwykle w ułamku sekundy. To narzędzie do **precyzyjnego, proceduralnego, powtarzalnego** dźwięku:
dokładnie zadany ton, syntetyczny efekt, filtr/pogłos nałożony na nagranie, sygnał kalibracyjny.

**Mocne strony na tym serwerze:**
- Pełna kontrola nad każdą próbką — dokładna częstotliwość, amplituda, obwiednia, spektrum.
- Deterministyczny render (z jawnym `seed`) — ten sam `.csd` daje bajtowo powtarzalny wynik.
- Bogaty zestaw opcode'ów DSP (oscylatory, filtry, pogłos `reverbsc`, granulacja, FFT) w jednym narzędziu.
- Render offline szybszy niż czas trwania dźwięku (ułamki sekundy na sekundy audio).
- Czyta i przetwarza istniejące pliki WAV (`diskin`) — nie tylko synteza od zera.

**Kiedy NIE używać i czym zastąpić:**
- **Muzyka/dźwięk „z opisu"** (prompt tekstowy) → to nie Csound; muzykę z opisu generuje lokalnie
  `acestep-cpp` (ACE-Step 1.5, polecenia `acestep-ace-lm` + `acestep-ace-synth`), a Csound wymaga jawnego kodu DSP.
- **Prosta konwersja/przycięcie/normalizacja** → `sox`/`ffmpeg` są prostsze i szybsze; Csound to
  przerost formy do zwykłej obróbki pliku.
- **Odtwarzanie sampli instrumentów (SFZ)** → `sfizz` (odtwarzacz SFZ); Csound syntezuje, nie odtwarza bibliotek sampli.
- **Lektor/mowa** → silniki TTS serwera (`chatterbox`, `lekkie`, MOSS-TTS); Csound nie mówi.
- **Odszumianie/mastering nagrań** → `deepfilternet`/`python-dzwiek`; Csound tworzy i przetwarza sygnał proceduralnie.

**Konkretne role na tym serwerze.** Csound jest tu przede wszystkim generatorem *sygnałów kontrolnych i
efektów*, nie warsztatem muzycznym. Trzy typowe zadania: (1) sygnał testowy o dokładnie znanej
częstotliwości i amplitudzie do sprawdzenia innego narzędzia audio (odszumiacz, korektor, `fpcalc`) —
plik o znanej zawartości jest lepszym testem niż nagranie o niepewnej treści; (2) syntetyczny efekt
dźwiękowy (sygnał, alarm, przejście) zbudowany deterministycznie z kodu, powtarzalny bajt w bajt; (3)
proceduralne przetworzenie nagrania opcodem, którego nie ma w `sox`/`ffmpeg` (np. konkretny filtr,
granulacja, pogłos FDN). Do wszystkiego, co da się opisać jako „weź plik i znormalizuj/przytnij/skonwertuj",
prościej i szybciej użyć `sox`/`ffmpeg` — Csound zaczyna się opłacać, gdy potrzebna jest kontrola nad
samym kształtem sygnału.

## 2. Ścieżki na serwerze

```
csound --version </dev/null   # Csound 6.18 (double samples) 2026-02-19 – BEZ </dev/null czeka bez końca na stdin (sprawdzone 02.10.2026)
command -v csound         # /danaco-nexus/danaco-programs/bin/csound  ->  /usr/bin/csound
```

`/danaco-nexus/danaco-programs/bin/csound` to **dowiązanie** do systemowego `/usr/bin/csound` (Csound 6.18, wariant
„double samples" — 64-bitowa precyzja próbek, dokładniejsza przy długich łańcuchach przetwarzania). Poza
drzewem `/danaco-nexus/danaco-programs`, migracja katalogów go nie dotyczy. Rejestr:
`/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`, dział `dzwiek`, próba `csound --version`. Praca headless, wyłącznie CPU.

## 3. Pliki tymczasowe i cache

- csound **nie ma cache** — czyta `.csd` (i ewentualne pliki WAV wejściowe przez `diskin`), pisze plik z
  `-o`. Render jest deterministyczny przy jawnym `seed`.
- **Domyślnie plik `.csd` może wskazywać wyjście w `<CsOptions>` (`-o`)** — trzymaj je w `$TMPDIR` albo
  katalogu roboczym projektu, nie w korzeniu. Bez `-o`/`-W` Csound może próbować odtwarzać na żywo
  (RT audio), co bez karty/serwera dźwięku kończy się błędem — do renderu zawsze `-o plik.wav -W`.
- `-n` renderuje bez zapisu (sama analiza/test składni) — nie tworzy pliku.
- Próby i pliki `.csd`/WAV trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- **Model wykonania:** Csound najpierw kompiluje całą orkiestrę, potem sortuje partyturę po czasie startu
  i wykonuje zdarzenia. `sr` to częstotliwość audio (próbki/s), a `kr = sr/ksmps` to częstotliwość
  sterowania (jak często aktualizują się zmienne `k`). Sygnały audio (`a`) liczą się per próbka, sterujące
  (`k`) per blok — świadomy podział decyduje o dokładności automatyzacji i koszcie. Zmienne `i`
  (inicjalizacyjne) liczą się raz na start nuty (np. `iamp`, `ifreq`).
- Render nie wymaga sieci ani GPU; `.csd` jest w pełni samowystarczalny (poza plikami wskazanymi w `diskin`/GEN01).

## 4. Struktura `.csd` i przegląd opcji

Szkielet pliku (orkiestra + partytura):
```
<CsoundSynthesizer>
<CsOptions>
-o wynik.wav -W -d -m0        ; wyjście WAV, cichy log
</CsOptions>
<CsInstruments>
sr = 44100      ; częstotliwość próbkowania
ksmps = 32      ; próbek na blok sterowania (mniejsze = dokładniejsza automatyzacja, wolniej)
nchnls = 2      ; kanały wyjścia (MUSI zgadzać się z liczbą argumentów outs/diskin)
0dbfs = 1       ; 0 dB = amplituda 1.0
instr 1
  iamp = ampdb(p4)         ; p4 z partytury w dB -> amplituda
  ifreq = cpspch(p5)       ; p5 w notacji oktawa.półton -> Hz
  aenv linen iamp, 0.05, p3, 0.2
  asig oscili aenv, ifreq, 1
  outs asig, asig          ; 2 argumenty = stereo (zgodnie z nchnls)
endin
</CsInstruments>
<CsScore>
f 1 0 4096 10 1            ; tablica funkcji 1: sinus (GEN10, jedna harmoniczna)
i 1 0 1 -12 8.00          ; instr 1, start 0s, czas 1s, -12dB, C5
e
</CsScore>
</CsoundSynthesizer>
```

| Flaga | Działanie |
|---|---|
| `-o PLIK` | plik wyjściowy (albo `-o dac` na żywo — na serwerze nieużywane) |
| `-W` | format WAV (domyślnie AIFF) |
| `-d` | bez otwierania okien graficznych/widżetów |
| `-m0` | minimalny log (dla wywołań skryptowych/agenta) |
| `-n` | render bez zapisu (test składni/analiza) |
| `-r N` | nadpisz `sr` z linii poleceń (np. `-r 48000`) |
| `-k N` | nadpisz częstotliwość sterowania (kr) |
| `-3` / `-s` / `-f` | próbki 24-bit / 16-bit (domyślnie) / 32-bit float |
| `--format=TYP` | inny kontener (`ogg`, `flac`) i kodek |

Notacja partytury: `f` tworzy tablicę funkcji (GEN), `i` to zdarzenie nuty (`i instr start czas p4 p5…`),
`e` kończy. `p3` = czas trwania, `p4`/`p5`… = dowolne parametry odczytane w instrumencie. Pola
`p` są dowolne: to Ty decydujesz, że `p4` znaczy „amplituda w dB", a `p5` „wysokość" — instrument czyta
je funkcjami `ampdb`/`cpspch`. Notacja wysokości `cpspch`: liczba `oktawa.półton` (8.00 = C piątej oktawy,
8.09 = A5 = 440 Hz), więc dodanie 0.01 to półton w górę. Alternatywnie `cpsmidinn(60)` przyjmuje numer
nuty MIDI, a zwykła liczba w `oscili` to po prostu Hz — trzy równoważne sposoby zadania wysokości.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

### Przepis 1. Pierwszy render — trzy nuty sinusoidalne
```bash
csound proba.csd
```
Sprawdzono: `0 errors in performance`, `overall amps 0.25119`, plik `wynik.wav` stereo, **2,9997 s,
529 196 B** (16-bit, 44100 Hz, 2 kanały), render w ~0,002 s CPU. Log potwierdza wczytanie orkiestry,
posortowanie partytury i wykonanie bez błędów — punkt wyjścia do każdego dalszego eksperymentu.

### Przepis 2. Cichy render do skryptu
```bash
csound -m0 -d proba.csd
```
`-m0` (minimalny log) + `-d` (bez okien) ogranicza wyjście do minimum — do wywołania z agenta, gdzie
liczy się kod wyjścia i finalny plik, nie obszerny log startowy silnika.

### Przepis 3. Weryfikacja wyniku (`ffprobe`)
```bash
ffprobe -v error -show_entries stream=sample_rate,channels:format=duration -of default=nk=1 wynik.wav
```
Sprawdzono: `44100 / 2 / 2.999728`. Po każdym renderze potwierdź, że `sr`/`nchnls` z `.csd` zgadzają się
z plikiem, a czas trwania odpowiada ostatniemu zdarzeniu partytury (tu ostatnia nuta kończy się ~3 s).

### Przepis 4. Ton testowy o dokładnej częstotliwości
```csound
instr 1
  asig oscili 0.3, 440, 1
  outs asig, asig
endin
```
```
i 1 0 5
```
Precyzyjny ton 440 Hz przez 5 s — sygnał referencyjny do kalibracji i testów innych narzędzi audio
(`fpcalc`, korektory, `deepfilternet`) zamiast pliku o niepewnej zawartości. Amplituda 0,3 zostawia zapas
przed przesterowaniem (`0dbfs = 1`).

### Przepis 5. Obwiednia ADSR (naturalniejszy dźwięk)
```csound
instr 1
  aenv adsr 0.02, 0.1, 0.7, 0.3
  asig oscili ampdb(p4)*aenv, cpspch(p5), 1
  outs asig, asig
endin
```
`adsr` (Attack 0,02 s, Decay 0,1 s, Sustain 0,7, Release 0,3 s) daje naturalniejsze wejście/wyjście niż
liniowa `linen` — do syntetycznych instrumentów. Sustain to poziom (0–1), pozostałe to czasy w sekundach.

### Przepis 6. Akord — wiele głosów jednocześnie
```
i 1 0 2 -12 8.00
i 1 0 2 -12 8.04
i 1 0 2 -12 8.07
```
Trzy zdarzenia z tym samym startem (`0`) grają równocześnie — Csound sam zarządza polifonią, nie trzeba
ręcznie sumować sygnałów. Wysokości w notacji `oktawa.półton` (8.00=C5, 8.04=E5, 8.07=G5) to akord C-dur.

### Przepis 7. Synteza subtraktywna — bogaty sygnał + filtr
```csound
instr 1
  asig oscili 0.5, 220, 1     ; źródło bogate w harmoniczne (piła z GEN07)
  afilt tone asig, 800         ; filtr dolnoprzepustowy, granica 800 Hz
  outs afilt, afilt
endin
```
```
f 1 0 4096 7 -1 4096 1        ; GEN07: piła liniowa
```
Podstawowy wzorzec: fala bogata w harmoniczne + filtr kształtujący barwę. `tone` to filtr jednobiegunowy;
`moogladder`/`butterlp` dają ostrzejsze zbocze, gdy potrzeba wyraźniejszego odcięcia.

### Przepis 8. Pogłos (`reverbsc`)
```csound
instr 1
  asig oscili 0.3, 440, 1
  aL, aR reverbsc asig, asig, 0.85, 12000     ; feedback 0.85, cutoff 12 kHz
  outs aL, aR
endin
```
Sprawdzono: 0 errors, `rev.wav` 352 812 B. `reverbsc` to wysokiej jakości pogłos stereo (Feedback Delay
Network) — parametr feedback (0–1) steruje długością ogona, cutoff tłumi wysokie w pogłosie. Do
przestrzeni na syntetycznym dźwięku bez zewnętrznego efektu. `reverbsc` bierze dwa wejścia (L, R) i
zwraca dwa wyjścia, więc na sygnale mono podaj go dwa razy (`reverbsc asig, asig, …`). Do samego pogłosu na
nagraniu połącz z `diskin` (przepis 9): wczytaj plik, przepuść przez `reverbsc`, zapisz — proceduralny
pogłos bez otwierania edytora audio.

### Przepis 9. Przetworzenie istniejącego pliku WAV (`diskin`)
```csound
instr 1
  aL, aR diskin "wynik.wav", 1     ; 2 argumenty wyjścia = plik STEREO
  aLf tone aL, 500
  aRf tone aR, 500
  outs aLf, aRf
endin
```
Sprawdzono: `proc2.wav` 529 196 B. **Kluczowa pułapka:** liczba argumentów wyjścia `diskin` MUSI zgadzać
się z liczbą kanałów pliku — mono do 1 arg, stereo do 2. Błędne dopasowanie daje `INIT ERROR … number of
output args inconsistent with number of file channels` i pominięcie nuty (sekcja 8). Drugi argument (`1`)
to mnożnik prędkości/wysokości.

### Przepis 10. Losowość powtarzalna (`seed`)
```csound
seed 42
instr 1
  krand random -1, 1
  asig oscili 0.3*abs(krand), 300, 1
  outs asig, asig
endin
```
Jawne `seed 42` gwarantuje, że proceduralny efekt z losowością da identyczny wynik przy każdym
uruchomieniu — konieczne dla automatyzacji i reprodukowalności. Bez `seed` Csound losuje ziarno z zegara.

### Przepis 11. Nadpisanie częstotliwości próbkowania z linii poleceń
```bash
csound -r 48000 -d proba.csd -o wynik48.wav
```
`-r` nadpisuje `sr` z pliku bez jego edycji — dopasowanie do 48 kHz wymaganego przez materiał wideo
(`python-wideo`/`ffmpeg`), gdy `.csd` napisano w 44,1 kHz.

### Przepis 12. Wyższa rozdzielczość bitowa (24-bit / 32-bit float)
```bash
csound -3 -d proba.csd -o wynik24.wav       # 24-bit
csound -f -d proba.csd -o wynik32f.wav      # 32-bit float
```
Dla materiału do dalszej obróbki (miks/mastering w `python-dzwiek`) wyższa rozdzielczość ogranicza
kumulację błędów zaokrągleń przy kolejnych przetworzeniach. Do finalnej dystrybucji zwykle wraca się do 16-bit.

### Przepis 13. Test składni bez zapisu (`-n`)
```bash
csound -n -d proba.csd
```
Sprawdzono: `not writing to sound disk` — Csound kompiluje orkiestrę i wykonuje partyturę, ale nic nie
zapisuje. Szybki sposób sprawdzenia, czy `.csd` w ogóle się kompiluje i wykonuje, przed pełnym renderem.

### Przepis 14. Post-processing renderu (`sox`/`ffmpeg`)
```bash
csound -d proba.csd -o surowy.wav
ffmpeg -i surowy.wav -af loudnorm final.wav -y
```
Csound renderuje surowy sygnał zgodnie z zadanymi amplitudami; normalizacja głośności do standardu
dystrybucji (`loudnorm`/`pyloudnorm`) to osobny krok po renderze, nie zadanie silnika syntezy.

### Przepis 15. Diagnostyka błędu składni orkiestry
```bash
csound -d plik.csd 2>&1 | grep -iE 'error|warning'
```
Csound przerywa kompilację z dokładnym komunikatem (linia, natura błędu — brak `endin`, zła liczba
argumentów opcode'u). Zawsze filtruj obszerny log przez `error`/`warning`, żeby nie zgubić komunikatu
w standardowym logu startowym silnika.

### Przepis 16. Tablice funkcji (GEN) — kształtowanie spektrum
```
f 1 0 4096 10 1              ; GEN10: sinus (jedna harmoniczna)
f 2 0 4096 10 1 0.5 0.3      ; GEN10: 3 harmoniczne (bogatszy ton)
f 3 0 4096 7 -1 4096 1       ; GEN07: piła (segmenty liniowe)
f 4 0 16384 -1 "probka.wav"  ; GEN01: wczytanie sampla do tablicy
```
Tablice funkcji (`f`) definiują kształt fali/obwiedni. GEN10 buduje ton z harmonicznych (lista amplitud),
GEN07 rysuje odcinki liniowe, GEN01 wczytuje plik audio jako tablicę do odtwarzania/granulacji. Numer
tablicy podaje się oscylatorowi (`oscili …, …, NUMER`).

### Przepis 17. Echo/opóźnienie (`vdelay`) i miks sucho/mokro
```csound
instr 1
  asig oscili 0.3, 440, 1
  adel vdelay asig, 250, 500        ; opóźnienie 250 ms, bufor 500 ms
  amix = asig*0.6 + adel*0.4        ; miks sygnału suchego i opóźnionego
  outs amix, amix
endin
```
Sprawdzono: `del.wav` wygenerowany bez błędów. `vdelay` daje opóźnienie o zmiennym czasie (drugi argument
w ms, trzeci to rozmiar bufora); ręczny miks `asig*sucho + adel*mokro` steruje proporcją echa. Wzorzec do
efektów przestrzennych i rytmicznych bez zewnętrznego procesora.

### Przepis 18. Render dłuższej sekwencji i pomiar czasu
```bash
/usr/bin/time -v csound -d -m0 dluga.csd 2>&1 | grep -iE 'Elapsed|error in performance'
```
Render offline jest wielokrotnie szybszy niż czas trwania dźwięku (przepis 1: ~0,002 s CPU na 3 s audio).
`ksmps` wpływa na koszt: mniejsze (np. 1) = dokładniejsza automatyzacja per próbka, ale wolniej; 32 to
dobry kompromis dla większości syntez.

## 5a. Jakość syntezy – aliasing, trzaski, zapas, głośność (zmierzone 02.10.2026)

Pliki prób i skrypty pomiarowe: `references/` (`alias.csd`, `klik.csd`, `akord.csd`, `widmo.py`,
`klik.py`; skrypty Pythona uruchamiaj środowiskiem z numpy:
`/danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python`).

**1. Aliasing – fale o ostrych zboczach generuj oscylatorami ograniczonymi pasmowo.** Piła z tablicy
(`oscili` + GEN07) ma harmoniczne powyżej Nyquista, które odbijają się w dół jako nieharmoniczne,
„metaliczne” tony – tym gorzej, im wyższa nuta. Pomiar: piła 3520 Hz, sr 44,1 kHz, energia poza
harmonicznymi (`widmo.py 3520 al1.wav al2.wav`):

| Oscylator | energia poza harmonicznymi |
|---|---|
| `oscili` + tablica GEN07 (piła) | **−10,3 dB** (słyszalny aliasing) |
| `vco2` (piła ograniczona pasmowo) | **−81,0 dB** |

Reguła: piła/prostokąt/trójkąt → `vco2` (tryby 0/10/12…), sinus → `oscili`/`poscil` z GEN10
(sinus nie ma harmonicznych do odbicia), tablica z wieloma harmonicznymi → tylko dla niskich nut albo
`sr = 96000` i zmniejszenie po renderze.

**2. Trzaski – każda nuta potrzebuje obwiedni audio na początku i końcu.** Skok sygnału z wartości
≠ 0 do 0 to szerokopasmowy klik. Pomiar `klik.py` (największy skok na brzegu nuty / skok w środku,
sinus 440 Hz zaczynający się w szczycie):

| Wariant | stosunek |
|---|---|
| bez obwiedni | **16,0** (wyraźny trzask) |
| `linen` 5 ms jako sygnał `a` | **1,0** (czysto) |
| ta sama obwiednia jako `k` (`ksmps = 32`) | 3,0 (schodki co 32 próbki – „zipper”) |

Reguła: obwiednie mnożące sygnał audio licz w `a` (`aenv linen …`, `madsr`), minimum 2–5 ms ataku i
wyciszenia; zmienne `k` tylko dla wolnych zmian (filtry, LFO), a przy szybkich – `ksmps` 1–16.

**3. Zapas (headroom) – sumowanie głosów.** Akord 3 pił `vco2` przez `moogladder`, stereo, 48 kHz:

| Poziom głosu | szczyt (`overall amps`) | próbki poza zakresem | głośność / szczyt prawdziwy |
|---|---|---|---|
| −3 dB | **1,27** | **273 na kanał** (16-bit: przycięte do 0 dBFS) | – |
| −6 dB | 0,92 | 0 | −9,1 LUFS / −0,7 dBTP (za blisko granicy) |
| −12 dB | 0,47 | 0 | −15,0 LUFS / −6,5 dBTP |
| −18 dB | 0,24 | 0 | −21,0 LUFS / −12,4 dBTP |

Csound **sam raportuje przesterowanie**: `overall samples out of range: N` > 0 to błąd do poprawki,
nawet przy `0 errors in performance`. Zasada: suma szczytów głosów ≤ 0,7 (`0dbfs = 1`), szczyt
renderu ≤ −3 dBFS przed dalszą obróbką. Render w 32-bit float (`-f`) **nie przycina** (szczyt
+2,1 dBFS zachowany, w 16-bit ten sam render ucięty do 0,0 dBFS) – przy niepewnym poziomie renderuj
`-f`, a głośność ustaw dopiero potem.

**4. Głośność docelowa** – mierz i normalizuj po renderze:
```bash
ffmpeg -hide_banner -nostats -i wynik.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"
ffmpeg -i wynik_float.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 final.wav   # sprawdzone: wynik −16,0 LUFS
```
Cele: dźwięki interfejsu i powiadomienia −20…−16 LUFS, materiał web/podcast −16 LUFS, platformy
streamingowe −14 LUFS; szczyt prawdziwy ≤ −1 dBTP.

**5. Kontrola, że w ogóle coś zagrało.** `0 errors in performance` nie wystarczy: błąd parsowania
(np. `vco2` z obwiednią `a` jako amplitudą – `Unable to find opcode entry for 'vco2' with matching
argument types`) też kończy się renderem ciszy z `overall amps: 0.0`. Zawsze sprawdzaj `overall amps`
(> 0, < 1) i `samples out of range` (= 0):
```bash
csound -o w.wav plik.csd 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E "errors in|overall amps|out of range"
```

**6. Warianty z jednego pliku.** Makra partytury działają: `csound -o wynik_-12.wav --smacro:DB=-12
plik.csd` (w partyturze `$DB`). **Makra nie rozwijają się w `<CsOptions>`** – `-o $WY` utworzył plik o
nazwie dosłownie `$WY`; nazwę wyjścia podawaj w wierszu poleceń (`-o` nadpisuje `<CsOptions>`).

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `sox`/`ffmpeg` | konwersja formatu, normalizacja, przycięcie po renderze; `csound` robi surowy sygnał |
| `python-dzwiek` | miks/mastering/normalizacja LUFS wygenerowanego audio |
| `deepfilternet` | Csound tworzy sygnał czysty; odszumianie dotyczy nagrań, nie syntezy |
| `sfizz` | odtwarzanie bibliotek sampli SFZ — inne zadanie niż synteza Csound |
| `fpcalc`/testy | ton z przepisu 4 jako powtarzalny sygnał referencyjny do testów innych narzędzi |
| `python-wideo`/`ffmpeg` | dopasuj `sr` do 48 kHz (`-r 48000`) pod ścieżkę wideo |

`bramka` nie dotyczy Csounda (to narzędzie dźwięku, nie projekt kodu), choć plik `.csd` jest kodem —
jego „test" to render `-n` i kontrola `ffprobe`.

Rozgraniczenie z `sfizz`: `sfizz` odtwarza gotowe biblioteki sampli w formacie SFZ (mapowanie próbek na
klawisze, artykulacje) — to instrument samplowy sterowany MIDI. Csound *syntezuje* dźwięk z opisu DSP i
przetwarza go opcodami. Gdy masz bank sampli i chcesz zagrać nim melodię → `sfizz`; gdy chcesz zbudować
brzmienie/efekt od zera albo przetworzyć sygnał filtrem/pogłosem, którego nie ma w prostych narzędziach →
Csound. Oba renderują do WAV offline i oba wynik weryfikujesz `ffprobe`/`volumedetect`.

## 7. Wydajność

- Render offline jest **szybszy niż czas dźwięku** — 3 s audio w ~0,002 s CPU (przepis 1). Nawet długie,
  złożone syntezy renderują się w sekundach, więc Csound nie jest wąskim gardłem potoku.
- **`ksmps` to główny regulator** kosztu i dokładności: mniejszy blok sterowania = precyzyjniejsza
  automatyzacja parametrów w czasie, ale więcej obliczeń; 32 to rozsądny domyślny wybór, 1 tylko gdy
  potrzebna automatyzacja per próbka.
- Wariant „double samples" (64-bit) jest dokładniejszy przy długich łańcuchach opcode'ów kosztem nieco
  wolniejszego renderu niż wersja 32-bitowa — na tym CPU różnica jest nieistotna dla typowych zadań.
- Wiele głosów/instrumentów naraz skaluje się liniowo z liczbą aktywnych zdarzeń; render pozostaje offline i szybki.
- Do wsadowego generowania serii wariantów (np. ton dla każdej częstotliwości z listy) opłaca się jedna
  partytura z wieloma zdarzeniami `i` albo pętla powłoki nadpisująca parametr makrem partytury `--smacro:NAZWA=WART`
  i `-o` per wariant (5a.6) — silnik startuje szybko, więc nawet wiele wywołań jest tanie.
- Przy długich `diskin`/GEN01 (wczytanie dużego WAV do tablicy) koszt to głównie odczyt pliku, nie
  synteza — trzymaj wejście na szybkim dysku (`$TMPDIR`), nie na sieciowym udziale.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `INIT ERROR … number of output args inconsistent with number of file channels` | `diskin` z inną liczbą wyjść niż kanały pliku | mono→1 arg, stereo→`aL, aR` (przepis 9) |
| błąd RT audio / brak urządzenia | brak `-o plik.wav` (próba odtwarzania na żywo) | zawsze `-o plik.wav -W` do renderu offline |
| `unexpected T_IDENT` / brak `endin` | błąd składni orkiestry | `grep error` w logu (przepis 15); sprawdź parę `instr`/`endin` |
| cisza w wyniku mimo 0 errors | zły numer tablicy funkcji albo zerowa amplituda | sprawdź `f`-statement i wartość `p4`/amplitudy; `ffmpeg volumedetect` |
| przesterowanie/trzaski | suma amplitud > `0dbfs` | zmniejsz amplitudy albo dodaj margines; normalizuj po renderze |
| czas krótszy niż oczekiwano | ostatnie zdarzenie partytury kończy się wcześniej | wydłuż `p3` albo dodaj zdarzenie; `e` nie ucina brzmiących nut z release |
| różny wynik przy każdym renderze | brak `seed` przy losowości | dodaj `seed N` (przepis 10) |
| render AIFF zamiast WAV | brak `-W` | dodaj `-W` (albo `--format`) |
| `used a k-rate variable...`/`no legal opcode` | pomylone typy zmiennych (`a`/`k`/`i`) albo literówka w opcode | sprawdź prefiks zmiennej i pisownię opcode'u; audio→`a`, sterujące→`k`, init→`i` |

## 9. Checklista

- [ ] `<CsOptions>` ma `-o plik.wav -W -d` (render offline, WAV, bez okien); do skryptu `-m0`.
- [ ] `nchnls` zgadza się z liczbą argumentów `outs`/`diskin` (najczęstszy błąd).
- [ ] Amplitudy z zapasem względem `0dbfs = 1` (bez przesterowania).
- [ ] Losowość z jawnym `seed` (powtarzalność).
- [ ] `sr` dopasowane do celu (`-r 48000` pod wideo); rozdzielczość bitowa wg dalszej obróbki.
- [ ] Po renderze `ffprobe` (sr, kanały, czas) i ewentualnie `volumedetect`.
- [ ] Test składni `-n` przed długim renderem; log filtrowany przez `error`/`warning`.
- [ ] Pliki `.csd`/WAV w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Szkielet i render (15 min).** Struktura `.csd`, przepisy 1–3: render, cichy log, weryfikacja `ffprobe`.
2. **Instrument.** Przepisy 4–5, 16: oscylator, obwiednia ADSR, tablice GEN (kształt fali/spektrum).
3. **Polifonia i barwa.** Przepisy 6–7: akord z partytury, synteza subtraktywna (źródło + filtr).
4. **Efekty i przetwarzanie.** Przepisy 8–9, 17: `reverbsc`, `diskin` (pułapka kanałów), `vdelay` (echo, miks sucho/mokro).
5. **Powtarzalność i formaty.** Przepisy 10–13: `seed`, `-r`, `-3`/`-f`, `-n` (test składni).
6. **Potok i diagnostyka.** Przepisy 14–15, 17, sekcja 6: post-processing `sox`/`ffmpeg`, diagnostyka
   błędów, pomiar czasu, integracja z `python-dzwiek`/`python-wideo`.

## 11. Licencja

Csound — **LGPL-2.1**: bez ograniczeń użycia komercyjnego wygenerowanego dźwięku; jako biblioteka
współdzielona pozwala na użycie w zamkniętym oprogramowaniu przy zachowaniu warunków LGPL. Wersja 6.18
(double samples) na tym serwerze obejmuje pełny zestaw opcode'ów użytych w przepisach powyżej.
