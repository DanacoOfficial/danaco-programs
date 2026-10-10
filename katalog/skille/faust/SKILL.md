---
name: faust
description: "Kompilator języka DSP Faust 2.81: efekt, filtr, korektor, kompresor, pogłos albo syntezator opisany w pliku .dsp zamienia na C++, C, Rust lub WebAssembly; z architekturą sndfile.cpp i g++ buduje program przetwarzający pliki WAV z parametrami z wiersza poleceń albo generujący dźwięk do pliku; opis JSON i schemat SVG. Używaj zawsze, gdy pada „napisz efekt dźwiękowy w Faust”, „przepuść nagranie przez własny filtr, kompresor albo pogłos”, „wygeneruj dźwięk z równania”, „skompiluj .dsp do C++, Rust albo WASM”, „efekt audio na stronę WWW”. Skrypty faust2sndfile, faust2lv2, faust2ladspa i faust2wasm nie działają na serwerze — skill podaje zamienniki. Gotowe wtyczki LV2 obsłuży lv2apply, odsłuch Fausta w Pythonie python-dawdreamer, partytury csound, proste efekty bez programowania sox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0495
  program: faust
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2.81.10"
---

# faust — efekty i generatory dźwięku z języka DSP

Jeden plik `.dsp` z równaniem efektu kompiluje się do wydajnego kodu, z którego powstaje program na
plikach, klasa do własnej aplikacji albo moduł przeglądarki. Faust gwarantuje poprawność składni
i typów sygnałów, nie brzmienia — każdy efekt sprawdzaj pomiarem (RMS, szczyt, długość) i odsłuchem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `faust` → `/usr/bin/faust` (pakiet systemowy), `FAUST Version 2.81.10` |
| biblioteki | `/usr/share/faust/*.lib` (`stdfaust.lib` łączy wszystkie) |
| architektury | `/usr/share/faust/sndfile.cpp` (pliki), `minimal.cpp`, `plot.cpp` |
| budowa programu | `g++ -O2 -DFILE_MODE=… plik.cpp -lsndfile` — ok. 4 s |
| nie działają | `faust2sndfile`, `faust2lv2`, `faust2ladspa`, `faust2wasm` |

| Zadanie | Program |
|---|---|
| własny efekt lub łańcuch na plikach WAV | `faust` + `sndfile.cpp` (przepisy 2–3) |
| dźwięk powiadomienia, ton z równania do pliku | `faust` z `FILE_MODE=OUTPUT_FILE` (przepis 4) |
| efekt na stronę WWW | `faust -lang wasm` (przepis 5) |
| odsłuch i strojenie efektu Fausta w Pythonie | `python-dawdreamer` |
| gotowe wtyczki LV2 na pliku | `lv2apply` |
| głośność, cięcie, gotowy pogłos bez programowania | `sox`, `ffmpeg` |
| partytura i synteza algorytmiczna | `csound` |

## Przepisy

### Przepis 1. Kompilacja do kodu i opis JSON

```bash przepis
cat > efekt.dsp <<'EOF2'
import("stdfaust.lib");
process = _ : fi.lowpass(2, 800) : *(0.8);
EOF2
faust -lang cpp efekt.dsp -o efekt.cpp
faust -lang rust efekt.dsp -o efekt.rs
faust -json efekt.dsp > /dev/null
grep -c 'class mydsp' efekt.cpp; jq -c '{inputs, outputs}' efekt.dsp.json
# oczekiwane: 1
# oczekiwane: {"inputs":1,"outputs":1}
```

`faust -svg efekt.dsp` rysuje schemat połączeń w katalogu `efekt-svg/` — sprawdzisz, czy sygnał płynie
tak, jak zamierzono.

### Przepis 2. Program na plikach WAV z parametrami

```bash przepis
cat > filtr.dsp <<'EOF2'
import("stdfaust.lib");
fc = hslider("czestotliwosc[unit:Hz]", 800, 50, 15000, 1);
g  = hslider("wzmocnienie[unit:dB]", 0, -24, 12, 0.1) : ba.db2linear;
process = par(i, 2, fi.lowpass(2, fc) : *(g));
EOF2
faust -a sndfile.cpp filtr.dsp -o filtr.cpp
g++ -O2 -w -DFILE_MODE=INPUT_OUTPUT_FILE filtr.cpp -lsndfile -o filtr
sox -n -r 48000 -c 2 -b 16 we.wav synth 2 sine 5000 vol 0.5
./filtr -czestotliwosc 300 -wzmocnienie -6 we.wav wy.wav
./filtr -h > pomoc.txt 2>&1 || true; head -1 pomoc.txt
sox wy.wav -n stats 2>&1 | awk '/RMS lev dB/ {print ($4 < -50) ? "stłumione" : "za głośno"}'
# oczekiwane: [ -czestotliwosc 50..15000 ] [ -wzmocnienie -24..12 ] infile outfile
# oczekiwane: stłumione
```

Bez `-DFILE_MODE=INPUT_OUTPUT_FILE` kompilacja kończy się `'FILE_MODE' was not declared`. Suwaki
stają się opcjami z **jednym** myślnikiem (`--czestotliwosc` wypisuje tylko pomoc), więc nazywaj je bez
polskich znaków i spacji. Gotowy program nie wymaga Fausta, tylko `libsndfile`.

### Przepis 3. Pogłos: ogon wymaga ciszy na końcu wejścia

```bash przepis
cat > poglos.dsp <<'EOF2'
import("stdfaust.lib");
mix = hslider("mieszanie", 0.3, 0, 1, 0.01);
process = _, _ <: (_, _), re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000) : ro.interleave(2,2)
        : (*(1-mix) + *(mix)), (*(1-mix) + *(mix));
EOF2
faust -a sndfile.cpp poglos.dsp -o poglos.cpp && g++ -O2 -w -DFILE_MODE=INPUT_OUTPUT_FILE poglos.cpp -lsndfile -o poglos
sox -n -r 48000 -c 2 -b 16 klik.wav synth 0.1 sine 1000
./poglos -mieszanie 0.5 klik.wav bez-ciszy.wav
sox klik.wav klik-pad.wav pad 0 3
./poglos -mieszanie 0.5 klik-pad.wav z-cisza.wav
soxi -D bez-ciszy.wav z-cisza.wav
# oczekiwane: 0.100000
# oczekiwane: 3.100000
```

Program zapisuje dokładnie tyle próbek, ile wczytał — bez dopisanej ciszy ogon pogłosu jest ucięty.

### Przepis 4. Generator do pliku: dźwięk powiadomienia

```bash przepis
cat > dzwonek.dsp <<'EOF2'
import("stdfaust.lib");
trig = 1 - 1';
env  = trig : en.ar(0.005, 1.2);
process = (os.osc(880) + 0.5*os.osc(1320)) * env * 0.4 <: _, _;
EOF2
faust -a sndfile.cpp dzwonek.dsp -o dzwonek.cpp && g++ -O2 -w -DFILE_MODE=OUTPUT_FILE dzwonek.cpp -lsndfile -o dzwonek
./dzwonek -sr 48000 -s 72000 -bd 24 dzwonek.wav
soxi -D dzwonek.wav; soxi -b dzwonek.wav
# oczekiwane: 1.500000
# oczekiwane: 24
```

Opcje trybu `OUTPUT_FILE`: `-sr` częstotliwość (domyślnie 44100), `-s` długość w próbkach (domyślnie
SR×5), `-bd 16|24|32` głębia; `-n` nie istnieje.

### Przepis 5. WebAssembly sprawdzony w Node

```bash przepis
cat > filtr.dsp <<'EOF2'
import("stdfaust.lib");
fc = hslider("czestotliwosc[unit:Hz]", 800, 50, 15000, 1);
process = par(i, 2, fi.lowpass(2, fc));
EOF2
faust -lang wasm filtr.dsp -o filtr.wasm
node "$SKILL_DIR/scripts/wasm-rms.mjs" filtr.wasm filtr.json 5000 czestotliwosc=300
node "$SKILL_DIR/scripts/wasm-rms.mjs" filtr.wasm filtr.json 100 czestotliwosc=300
# oczekiwane: tłumienie -49.5 dB
# oczekiwane: tłumienie -0.1 dB
```

Moduł (ok. 4 kB) nie wymaga bibliotek; `filtr.json` opisuje kanały i parametry. Skrypt podstawia
importy matematyczne, ustawia parametry i mierzy tłumienie sinusa — tak sprawdzisz efekt przed
osadzeniem w AudioWorklet.

### Przepis 6. Błąd przestrzeni nazw

```bash przepis
printf 'process = lowpass(2, 800);\n' > zly.dsp
faust zly.dsp > blad.txt 2>&1 || true
grep -o 'undefined symbol : lowpass' blad.txt
# oczekiwane: undefined symbol : lowpass
```

Funkcje bibliotek są w przestrzeniach nazw (`fi.lowpass`) i wymagają `import("stdfaust.lib");`.

### Wsad katalogu

```bash
mkdir -p wy
for f in we/*.wav; do
  test "$(soxi -c "$f")" = "$(jq .inputs filtr.dsp.json)" || { echo "POMINIĘTY (kanały) $f"; continue; }
  ./filtr -czestotliwosc 300 "$f" "wy/$(basename "$f")" || echo "BŁĄD $f"
done
```

Program mono z plikiem stereo kończy się kodem 0 i zapisuje mono z pierwszego kanału — liczbę kanałów
sprawdzaj przed przetwarzaniem. Brak pliku wejściowego: kod 1 i `ERROR : input file not found`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `'FILE_MODE' was not declared` | `sndfile.cpp` bez trybu | `-DFILE_MODE=INPUT_OUTPUT_FILE` albo `OUTPUT_FILE` |
| `faust2sndfile`: `cannot find -lmp3lame` | skrypt linkuje MP3 | ręcznie: przepis 2 |
| `undefined symbol : lowpass` | brak przestrzeni nazw | `fi.lowpass` po imporcie |
| program wypisuje tylko pomoc | dwa myślniki w opcji | `-czestotliwosc 300` |
| ogon pogłosu ucięty | wyjście ma długość wejścia | `sox … pad 0 3` |
| wynik mono z pliku stereo, kod 0 | 1 wejście w `process` | `par(i, 2, …)` |
| trzask przy zmianie parametru | skok wartości | `: si.smoo` na suwaku |
| `faust2plot`: `no inputs allowed` | program z wejściami | przepis 2 albo 5 |

Głośność docelową (LUFS) ustawiaj po efektach: `ffmpeg-normalize`; szczyt poniżej −1 dBFS.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/wasm-rms.mjs` | pomiar tłumienia modułu WASM w Node przed osadzeniem na stronie (przepis 5) |
| `references/klocki-i-biblioteki.md` | pisanie własnego `.dsp`: operatory, przestrzenie nazw, klocki, łańcuch mastering, pogłos, wydajność |
| `references/cpp-i-wasm.md` | efekt we własnej aplikacji C++ lub Rust, AudioWorklet, zamienniki niedziałających skryptów `faust2*` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faust` · danaco-id-0495 · plik `SKILL.md`
