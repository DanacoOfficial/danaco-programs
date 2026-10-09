---
name: faust
description: "FAUST 2.81 – kompilator języka DSP Faust na serwerze Danaco: efekt, filtr, pogłos, kompresor albo syntezator opisany w pliku .dsp zamienia na C++, C, Rust, WebAssembly i inne; z architekturą sndfile.cpp i g++ buduje program, który przetwarza plik WAV (filtr, korektor, kompresja, ogranicznik, pogłos – parametry z wiersza poleceń) albo generuje dźwięk do pliku; moduł WASM uruchamia się w Node i przeglądarce bez bibliotek; opis JSON, schemat SVG, faust2plot. Użyj, gdy pada: napisz efekt dźwiękowy w Faust, przepuść nagranie przez filtr/kompresor/pogłos własnego projektu, wygeneruj dźwięk z równania, skompiluj .dsp do C++/Rust/WASM, efekt audio do strony WWW. Skrypty faust2sndfile, faust2lv2, faust2ladspa, faust2wasm nie działają – zamienniki w skillu. Gotowe wtyczki LV2 – lv2apply; partytury – scsynth; proste efekty bez programowania – sox."
license: "FAUST – GNU GPL v2 lub nowsza dla kompilatora; kod wygenerowany z własnego .dsp (także z plikami architektur) można używać bez ograniczeń dzięki wyjątkowi licencyjnemu; biblioteki .lib mają licencje wolne (głównie MIT-STK, LGPL) podane w nagłówkach plików."
---

# FAUST – kompilator języka DSP, efekty i generatory do plików

## 1. Do czego służy i kiedy nie

Faust (Functional AUdio STream) to funkcyjny język opisu przetwarzania sygnału. Jeden plik `.dsp`
z równaniem efektu kompiluje się do wydajnego kodu C++/C/Rust/WebAssembly, z którego powstaje program,
wtyczka albo moduł przeglądarki. Biblioteki standardowe zawierają gotowe filtry, korektory, kompresory,
ograniczniki, pogłosy, oscylatory, obwiednie i modele fizyczne.

| Zadanie | Narzędzie |
|---|---|
| Własny efekt lub łańcuch (filtr + kompresor + ogranicznik) na plikach WAV | **faust** + `sndfile.cpp` (przepisy 2–5) |
| Generator dźwięku z równania do pliku (dzwonek, ton, szum) | **faust** (przepis 6) |
| Efekt audio na stronie WWW (Web Audio, AudioWorklet) | **faust -lang wasm** (przepis 8) |
| Kod DSP do własnego programu/wtyczki (C++, Rust) | **faust -lang cpp/rust** (przepis 9) |
| Typowe operacje bez programowania (głośność, cięcie, gotowy pogłos, zmiana tempa) | `sox`, `ffmpeg` |
| Gotowe wtyczki LV2 na pliku | `lv2apply`, `carla` |
| Partytura i synteza algorytmiczna | `scsynth`, `csound` |
| Brzmienia z banków syntezatora | `zynaddsubfx` |

Kiedy **nie** używać: gdy wystarczy jeden filtr `sox` (szybciej), gdy potrzebna jest analiza (widmo,
głośność – `ffmpeg ebur128`, `sox stat`), gdy efekt ma działać jako wtyczka DAW (`faust2lv2` nie buduje
się tutaj – kod C++ trzeba opakować samodzielnie).

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Kompilator | `faust` → `/usr/bin/faust` (pakiet systemu), `faust --version` → `FAUST Version 2.81.10` |
| Generatory kodu | C, C++, Cmajor, Codebox, C#, D, FIR, interpreter, Java, JAX, Julia, JSFX, LLVM IR, Rust, SDF3, VHDL, WebAssembly |
| Biblioteki | `/usr/share/faust/*.lib` – 50 plików: `stdfaust.lib` (wszystko), `filters`, `oscillators`, `reverbs`, `compressors`, `envelopes`, `noises`, `delays`, `misceffects`, `phaflangers`, `analyzers`, `physmodels`, `synths`, `spats`, `vaeffects`, `maths`, `basics`, `routes`, `signals`… |
| Architektury | `/usr/share/faust/*.cpp` – m.in. `sndfile.cpp` (pliki), `minimal.cpp`, `plot.cpp`, `csvplot.cpp`, `bench.cpp`, `dummy.cpp` |
| Nagłówki | `/usr/include/faust/` (dsp, gui, audio, midi), `libsndfile` (`/usr/include/sndfile.h`) |
| Kompilatory C++ | `g++` (`/usr/bin/g++`), `clang++` (`/danaco-nexus/danaco-programs/bin/clang++`) |
| Skrypty | `faust2*` (ponad sto); działają m.in. `faust2plot`; nie działają `faust2sndfile`, `faust2lv2`, `faust2ladspa`, `faust2wasm` |

Przestrzenie nazw po `import("stdfaust.lib");`: `fi.` filtry, `os.` oscylatory, `re.` pogłosy,
`co.` kompresory, `en.` obwiednie, `no.` szumy, `de.` linie opóźniające, `ef.` efekty różne,
`pf.` fazery/flangery, `an.` analizatory, `ba.` podstawy, `ma.` matematyka, `ro.` trasowanie,
`si.` sygnały, `sp.` przestrzeń, `ve.` efekty analogowe, `pm.` modele fizyczne, `sy.` syntezatory.
Dokumentacja funkcji jest w komentarzach plików (sekcje `#### Usage`): `grep -n -A14 '(co.)compressor_stereo' /usr/share/faust/compressors.lib`.

## 3. Składnia w pigułce

| Zapis | Znaczenie |
|---|---|
| `A : B` | szeregowo (wyjścia A do wejść B) |
| `A , B` | równolegle |
| `A <: B` | rozgałęzienie (kopiowanie wyjść A na wejścia B) |
| `A :> B` | sumowanie (zbieranie wyjść A na mniej wejść B) |
| `A ~ B` | sprzężenie zwrotne (z opóźnieniem 1 próbki) |
| `_` | przewód (sygnał bez zmian); `!` – odcięcie |
| `x'` | `x` opóźnione o 1 próbkę; `@(n)` – o n próbek |
| `par(i, N, E)`, `seq(…)`, `sum(…)` | N kopii równolegle, szeregowo, z sumą |
| `hslider("nazwa[unit:Hz]", init, min, max, krok)` | parametr – w programie z `sndfile.cpp` staje się opcją `-nazwa` |
| `ma.SR` | częstotliwość próbkowania |
| `process = …;` | definicja główna (wejścia → wyjścia) |

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

### Przepis 1. Kompilacja do kodu, opis JSON, schemat SVG

```faust
// efekt.dsp – filtr dolnoprzepustowy 2. rzędu 800 Hz i wzmocnienie 0,8
import("stdfaust.lib");
process = _ : fi.lowpass(2, 800) : *(0.8);
```

```bash
faust -lang cpp efekt.dsp -o efekt.cpp        # klasa C++ „mydsp” (ok. 4,8 kB)
faust -lang c efekt.dsp -o efekt.c
faust -lang rust efekt.dsp -o efekt.rs
faust -json efekt.dsp > /dev/null             # efekt.dsp.json: wejścia, wyjścia, parametry
faust -svg efekt.dsp -o /dev/null             # katalog efekt-svg/: process.svg + schematy podbloków
```

Próba: `efekt-svg/` zawiera `process.svg` i 12 schematów podbloków (`lowpass-….svg`, `tf2s-….svg`…) –
dobre do dokumentacji projektu i do sprawdzenia, czy połączenia są takie, jak zamierzone.

### Przepis 2. Program przetwarzający plik WAV (zamiast niedziałającego faust2sndfile)

```bash
faust -a sndfile.cpp efekt.dsp -o efekt.cpp
g++ -O2 -DFILE_MODE=INPUT_OUTPUT_FILE efekt.cpp -lsndfile -o efekt     # 1,5 s
./efekt we-mono.wav wy.wav
```

Kluczowe jest `-DFILE_MODE=INPUT_OUTPUT_FILE` – bez niego kompilacja kończy się
`error: 'FILE_MODE' was not declared in this scope` (skrypt `faust2sndfile` ustawia to sam, ale pada
na `cannot find -lmp3lame`). Liczba kanałów pliku musi pasować do wejść `process` (tu 1 – plik mono:
`sox we.wav -c 1 we-mono.wav`). Próba: RMS -31,96 dB → -34,19 dB (filtr 800 Hz + 0,8), plik wynikowy ma
format wejścia (48 kHz, 16 bit). Program ma 131 kB i nie wymaga Fausta do uruchomienia (tylko `libsndfile`).

### Przepis 3. Parametry z wiersza poleceń i stereo

```faust
// filtr.dsp
import("stdfaust.lib");
fc = hslider("czestotliwosc[unit:Hz]", 800, 50, 15000, 1);
g  = hslider("wzmocnienie[unit:dB]", 0, -24, 12, 0.1) : ba.db2linear;
process = par(i, 2, fi.lowpass(2, fc) : *(g));      // stereo: dwa niezależne kanały
```

```bash
faust -a sndfile.cpp filtr.dsp -o filtr.cpp && g++ -O2 -DFILE_MODE=INPUT_OUTPUT_FILE filtr.cpp -lsndfile -o filtr
./filtr -h        # ./filtr [ -czestotliwosc 50..15000 ] [ -wzmocnienie -24..12 ] infile outfile
./filtr we.wav wy800.wav                                    # wartości domyślne
./filtr -czestotliwosc 300 -wzmocnienie -6 we.wav wy300.wav
```

Wynik (RMS): wejście -31,23 dB, 800 Hz/0 dB → -31,52 dB, 300 Hz/-6 dB → -41,19 dB. Opcje mają **jeden
myślnik** (`--czestotliwosc` nie działa – program wypisuje tylko pomoc). Nazwy suwaków bez polskich
znaków i spacji, bo stają się nazwami opcji. Jeden program obsłuży wiele plików z różnymi ustawieniami.

### Przepis 4. Łańcuch „mastering”: górnoprzepustowy, korektor, kompresor, ogranicznik

```faust
// mastering.dsp
import("stdfaust.lib");
hp   = fi.highpass(2, 80);
eq   = fi.peak_eq(3, 3000, 1000);                 // wzmocnienie dB, częstotliwość, szerokość pasma Hz
komp = co.compressor_mono(4, -24, 0.01, 0.2);     // stosunek, próg dB, atak s, zwolnienie s
lim  = co.limiter_1176_R4_mono;
kanal = hp : eq : komp : *(ba.db2linear(6)) : lim;
process = kanal, kanal;
```

```bash
faust -a sndfile.cpp mastering.dsp -o mastering.cpp && g++ -O2 -DFILE_MODE=INPUT_OUTPUT_FILE mastering.cpp -lsndfile -o mastering
./mastering we.wav wym.wav
```

Próba (melodia syntezatora, 5 s): szczyt -16,70 → -9,82 dBFS, RMS -31,23 → -26,43 dB (kompresja + 6 dB
podbicia, ogranicznik pilnuje szczytów); 0,02 s. Plik 5 min stereo: 1,43 s, 6,4 MB pamięci.
Docelową głośność (LUFS) ustaw potem `ffmpeg -af loudnorm` – Faust zajmuje się barwą i dynamiką.

### Przepis 5. Pogłos z parametrem mieszania – i ogon pogłosu

```faust
// poglos.dsp – zita_rev1_stereo(opóźnienie ms, f1 Hz, f2 Hz, T60 niskie s, T60 średnie s, maks. SR)
import("stdfaust.lib");
mix = hslider("mieszanie", 0.3, 0, 1, 0.01);
process = _, _ <: (_, _), re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000) : ro.interleave(2,2)
        : (*(1-mix) + *(mix)), (*(1-mix) + *(mix));
```

```bash
faust -a sndfile.cpp poglos.dsp -o poglos.cpp && g++ -O2 -DFILE_MODE=INPUT_OUTPUT_FILE poglos.cpp -lsndfile -o poglos
sox we.wav we-pad.wav pad 0 3                  # 3 s ciszy na końcu – miejsce na ogon pogłosu
./poglos -mieszanie 0.5 we-pad.wav wy.wav
```

Program zapisuje **dokładnie tyle próbek, ile wczytał** (5,03 s → 5,03 s) – bez dopisanej ciszy ogon
pogłosu jest ucięty. Z `pad 0 3`: 8,03 s. Wydajność: plik 5 min stereo w 0,45 s (7 MB pamięci).
`<:` kopiuje parę wejść na tor suchy i mokry, `ro.interleave(2,2)` układa je w pary (suchyL, mokryL,
suchyP, mokryP), `A + B` sumuje dwa sygnały.

### Przepis 6. Generator do pliku: dźwięk powiadomienia z równania

```faust
// dzwonek.dsp – dwa tony z obwiednią, wyzwalany raz na starcie
import("stdfaust.lib");
trig = 1 - 1';                                  // impuls w pierwszej próbce
env  = trig : en.ar(0.005, 1.2);                // atak 5 ms, zanikanie 1,2 s
process = (os.osc(880) + 0.5*os.osc(1320)) * env * 0.4 <: _, _;
```

```bash
faust -a sndfile.cpp dzwonek.dsp -o dzwonek.cpp
g++ -O2 -DFILE_MODE=OUTPUT_FILE dzwonek.cpp -lsndfile -o dzwonek
./dzwonek -sr 48000 -s 72000 -bd 24 dz.wav      # 1,5 s, 48 kHz, stereo, 24 bit
```

Opcje trybu `OUTPUT_FILE`: `-sr` częstotliwość (domyślnie 44100), `-s` długość w próbkach (domyślnie
SR×5), `-bd 16|24|32` głębia, `-bs` bufor, `-ct plik` komunikaty sterujące w czasie. `-n` nie istnieje
(`unrecognized option -n`). Wynik próby: szczyt -4,88 dBFS, RMS -15,72 dB.

### Przepis 7. Sprawdzenie wartości próbek (faust2plot)

```bash
printf 'import("stdfaust.lib");\nprocess = os.osc(440) * 0.3;\n' > sinus.dsp
faust2plot sinus.dsp && ./sinus -n 6
# faustout = [ ... 0; ... 0.0187694114; ... 0.0374938175; ... 0.0560708717; ...
```

Działa tylko dla programów **bez wejść** (efekt z wejściem: `no inputs allowed`). Do efektów: przepuść
sygnał testowy przez program z przepisu 2 i zmierz `sox … stats` albo użyj WASM w Node (przepis 8).
Wynik to plik Octave/Matlab – wartości łatwo przetworzyć skryptem.

### Przepis 8. WebAssembly w Node lub przeglądarce – bez bibliotek

```bash
faust -lang wasm filtr.dsp -o filtr.wasm          # filtr.wasm 4,3 kB + filtr.json 3,2 kB
```

`filtr.json` opisuje kanały i parametry: `name filtr`, wejścia 2, wyjścia 2, `size` struktury dsp (40 B),
parametry z `index` (przesunięcie w pamięci: `czestotliwosc` 0, `wzmocnienie` 24). Moduł importuje tylko
potrzebne funkcje matematyczne (tu `env._powf`, `env._tanf`) i eksportuje `init`, `compute`,
`setParamValue`, `getParamValue`, `getNumInputs`, `getNumOutputs`, `memory`…

```js
// wasm2.mjs – node wasm2.mjs
import fs from "fs";
const opis = JSON.parse(fs.readFileSync("filtr.json", "utf8"));
const { instance } = await WebAssembly.instantiate(fs.readFileSync("filtr.wasm"), {
  env: { _powf: Math.pow, _tanf: Math.tan },
});
const e = instance.exports, mem = e.memory, N = 1024;
const DSP = 0, wej = opis.size + 16;                        // struktura dsp na początku pamięci
const bufor = (i) => wej + 64 + i * N * 4;                  // 4 bufory po N próbek float32
const tab = new Uint32Array(mem.buffer, wej, 4);            // [wejL, wejP, wyjL, wyjP]
for (let i = 0; i < 4; i++) tab[i] = bufor(i);
e.init(DSP, 48000);
const parametr = Object.fromEntries(opis.ui.flatMap(g => g.items).map(u => [u.label, u.index]));
e.setParamValue(DSP, parametr.czestotliwosc, 300);
const L = new Float32Array(mem.buffer, bufor(0), N), P = new Float32Array(mem.buffer, bufor(1), N);
for (let i = 0; i < N; i++) L[i] = P[i] = Math.sin(2 * Math.PI * 5000 * i / 48000);   // 5 kHz
e.compute(DSP, N, wej, wej + 8);
const wy = new Float32Array(mem.buffer, bufor(2), N);
const rms = (a) => Math.sqrt(a.slice(256).reduce((s, x) => s + x * x, 0) / (a.length - 256));
console.log("RMS wejścia", rms(L).toFixed(4), "RMS wyjścia", rms(wy).toFixed(4));
```

Wynik: `RMS wejścia 0.7071 RMS wyjścia 0.0024` – sinus 5 kHz stłumiony o ok. 49 dB przez filtr
2. rzędu 300 Hz (zgodnie z teorią: 40 dB/dekadę × 1,22 dekady). W przeglądarce ten sam kod działa
w `AudioWorkletProcessor` (`process(inputs, outputs)` kopiuje bloki 128 próbek do/z pamięci WASM).
Lista importów do uzupełnienia: `WebAssembly.Module.imports(await WebAssembly.compile(bin))`.

### Przepis 9. Klasa C++ we własnym programie (wtyczka, aplikacja, serwer)

```bash
faust -lang cpp -cn Filtr -scn dsp filtr.dsp -o filtr.h     # klasa „Filtr” dziedzicząca po „dsp”
```

```cpp
// main.cpp – własny program z klasą wygenerowaną przez Fausta
#include <faust/dsp/dsp.h>
#include <faust/gui/MapUI.h>
#include <faust/gui/meta.h>
#include <cmath>
#include <cstdio>
#include <vector>
#include "filtr.h"
int main() {
    Filtr f; f.init(48000);
    MapUI ui; f.buildUserInterface(&ui);
    ui.setParamValue("/filtr/czestotliwosc", 300);           // adres z opisu JSON
    const int N = 4800;
    std::vector<float> L(N), P(N), oL(N), oP(N);
    for (int i = 0; i < N; i++) L[i] = P[i] = std::sin(2 * M_PI * 5000 * i / 48000.0);
    float* we[2] = {L.data(), P.data()}; float* wy[2] = {oL.data(), oP.data()};
    f.compute(N, we, wy);
    double s = 0; for (int i = 480; i < N; i++) s += oL[i] * oL[i];
    std::printf("RMS wyjścia %.4f\n", std::sqrt(s / (N - 480)));
}
```

```bash
g++ -O2 main.cpp -o main && ./main          # RMS wyjścia 0.0024 – identycznie jak w WASM (przepis 8)
```

`-cn` nadaje nazwę klasie (kilka efektów w jednym programie), `-scn dsp` – klasę bazową z
`<faust/dsp/dsp.h>`. Parametry ustawiasz przez `MapUI` adresem (`/filtr/czestotliwosc`, z JSON) albo
krótką nazwą. `compute(n, wejścia, wyjścia)` przetwarza bloki dowolnej długości – w wtyczce wywołuj
w wywołaniu zwrotnym hosta. Gotowy samodzielny przykład z `main()`: `faust -i -a minimal.cpp …`
(`-i` wkleja nagłówki architektury do pliku; ok. 3 700 linii). Rust: `faust -lang rust`, struktura
z metodami `init`, `compute`, `set_param`.

### Przepis 10. Przetwarzanie wsadowe katalogu

```bash
mkdir -p wsad/wy
for f in wsad/we/*.wav; do
  ./mastering "$f" "wsad/wy/$(basename "$f")" || echo "BŁĄD $f"
done
```

Próba: 3 pliki po 5 s w 0,07 s. Kod wyjścia programu: 1 przy braku pliku (`ERROR : input file not
found`, `System error.`), 0 przy sukcesie. **Uwaga**: plik stereo podany do programu mono (`efekt` z
przepisu 2) nie powoduje błędu – wynik jest mono z pierwszego kanału (kod 0). Sprawdzaj liczbę kanałów
przed przetwarzaniem: `soxi -c plik.wav` i porównaj z `faust -json` (pole `inputs`). Wiele rdzeni:
`ls wsad/we/*.wav | xargs -P 8 -I{} sh -c './mastering "{}" "wsad/wy/$(basename "{}")"'`.

### Przepis 11. Typowe klocki – ściąga sprawdzona kompilacją

```faust
import("stdfaust.lib");
fc   = hslider("fc", 800, 50, 15000, 1) : si.smoo;   // wygładzony parametr (bez trzasków)
hp   = fi.highpass(2, 80);                            // górnoprzepustowy (rumble, wiatr)
lp   = fi.lowpass(2, fc);                             // dolnoprzepustowy
eq   = fi.peak_eq(3, 3000, 1000);                     // korektor parametryczny: dB, Hz, szerokość Hz
komp = co.compressor_mono(4, -24, 0.01, 0.2);         // kompresor: stosunek, próg, atak, zwolnienie
lim  = co.limiter_1176_R4_mono;                       // ogranicznik
pog  = re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000);   // pogłos stereo (2 we, 2 wy)
ton  = os.osc(440);  pila = os.sawtooth(110);  szum = no.noise;   // źródła
env  = en.ar(0.005, 1.2);  adsr = en.adsr(0.01, 0.1, 0.7, 0.3);   // obwiednie (wejście: bramka)
db   = ba.db2linear(-6);                              // dB → współczynnik
```

Wszystkie klocki sprawdzono kompilacją jednego programu, który ich używa (Faust nie sprawdza
nieużywanych definicji – testowy `process` musi z nich korzystać). Sygnatury pozostałych
funkcji: `grep -n -A14 '(fi.)peak_eq' /usr/share/faust/filters.lib` (wzorzec `(przestrzeń.)nazwa`).

## 5. Integracja z innymi programami serwera

- `sox`, `ffmpeg` – przygotowanie wejścia (kanały: `sox we.wav -c 1`, próbkowanie: `-r 48000`, cisza
  na ogon: `pad 0 3`), pomiary (`sox … stats`, `ebur128`), kodowanie wyniku (MP3/Opus/AAC).
- `zynaddsubfx`, `lmms`, `fluidsynth` – źródła dźwięku do obróbki efektami Fausta.
- `node`, `deno` – test modułów WASM bez przeglądarki (przepis 8); `playwright` – test AudioWorklet w Chromium.
- `lv2apply`, `carla` – gotowe wtyczki, gdy nie trzeba pisać własnego efektu.
- `clang++`/`g++`, `cmake` – budowa programów z klasą Fausta (przepis 9).
- `plantuml`/dokumentacja – schematy SVG z `faust -svg` do opisu projektu.

## 6. Wydajność

- Kompilacja: `faust` ułamek sekundy, `g++ -O2` ok. 1,5 s na program.
- Przetwarzanie: ogranicznik/kompresor/korektor 5 min stereo – 1,43 s; pogłos zita – 0,45 s; wielokrotnie
  szybciej niż czas rzeczywisty, pamięć kilka MB.
- Szybszy kod: `faust -vec -vs 32` (wektoryzacja) i `g++ -O3 -march=native` – próba: łańcuch z przepisu 4
  na 5 min stereo 1,43 s → **0,66 s**. `-march=native` tylko dla programów uruchamianych na tej maszynie.
- Precyzja: domyślnie `float`; `-double` (próba: 2,15 s zamiast 1,43 s) dla filtrów o bardzo niskich
  częstotliwościach i długich sprzężeń zwrotnych.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: 'FILE_MODE' was not declared in this scope` | architektura `sndfile.cpp` bez definicji trybu | `-DFILE_MODE=INPUT_OUTPUT_FILE` (efekt) lub `OUTPUT_FILE` (generator) |
| `faust2sndfile`: `cannot find -lmp3lame` | skrypt linkuje statycznie z MP3 | ręcznie: przepis 2 |
| `faust2lv2`: `faust include files not found`; `faust2ladspa`: brak nagłówka LADSPA | brak plików dla skryptów | kod C++ (przepis 9) i własne opakowanie; albo gotowe wtyczki `lv2apply` |
| `faust2wasm`: `failed to execute process` | brak narzędzi skryptu | `faust -lang wasm` (przepis 8) |
| `zly.dsp:2 : ERROR : undefined symbol : lowpass` | brak przestrzeni nazw | `fi.lowpass` po `import("stdfaust.lib");` |
| Program wypisuje tylko pomoc | opcje z dwoma myślnikami | jeden myślnik: `-czestotliwosc 300` |
| Wynik mono z pliku stereo, kod 0 | program ma 1 wejście | `process = par(i, 2, …)` albo `sox -c 1` świadomie |
| Ogon pogłosu ucięty | długość wyjścia = długość wejścia | `sox we.wav we-pad.wav pad 0 3` |
| `faust2plot`: `no inputs allowed` | program z wejściami | przepis 2 lub 8 |
| `unrecognized option -n` w generatorze | długość podaje `-s` (próbki) | `-s 72000` |
| Brak dźwięku z WASM | brak importów matematycznych lub złe wskaźniki | `WebAssembly.Module.imports`, układ pamięci z przepisu 8 |
| Głośny trzask na początku | skokowa zmiana parametru | wygładzanie `: si.smoo` na suwaku |

## 8. Checklista

- [ ] `.dsp` w repozytorium projektu, parametry jako `hslider` z jednostkami i zakresami.
- [ ] Liczba wejść/wyjść (`faust -json`) zgodna z plikami (`soxi -c`).
- [ ] Program zbudowany z `-DFILE_MODE=…`, sprawdzony na krótkim pliku: długość, RMS, szczyt (`sox stats`).
- [ ] Efekty z ogonem (pogłos, echo) – cisza dopisana na końcu wejścia.
- [ ] Głośność docelowa ustawiona po efektach (`ffmpeg loudnorm`), szczyt < -1 dBFS.
- [ ] Wyniki i programy w katalogu projektu, nie w `~`.

## 9. Ścieżka nauki

1. Przepisy 1–3 – składnia, kompilacja, program na plikach z parametrami.
2. Przepisy 4–6 – realne łańcuchy (mastering, pogłos) i generatory.
3. Przepisy 7–8 – weryfikacja liczbowa i WebAssembly.
4. Przepisy 9–10 – integracja z własnym kodem i praca wsadowa.

Zasada: Faust gwarantuje poprawność składni i typów sygnałów, nie brzmienia – każdy efekt sprawdzaj
pomiarem (RMS, szczyt, długość) i odsłuchem przez człowieka przed oddaniem.

## 10. Licencja

Kompilator Faust – GPL v2+; **kod wygenerowany** z Twojego `.dsp` (także z dołączonymi plikami
architektur Fausta) jest objęty wyjątkiem licencyjnym i można go używać bez ograniczeń, również w
zamkniętych produktach komercyjnych. Biblioteki `.lib` deklarują licencje funkcji (`declare … license`):
najczęściej MIT-style STK-4.3 (np. `compressor_mono`), LGPL, BSD – sprawdź `grep -n 'license' plik.lib`
dla użytych funkcji. `libsndfile` – LGPL (łączenie dynamiczne jak w przepisie 2 jest zgodne).
