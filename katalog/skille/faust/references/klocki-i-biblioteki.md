---
skill: faust
danaco-id: danaco-id-0495
program: faust
plik: references/klocki-i-biblioteki.md
temat: "Składnia Fausta, przestrzenie nazw bibliotek, sprawdzone klocki efektów i łańcuchy mastering i pogłos"
---

# Składnia, biblioteki i klocki

## Kiedy czytać ten plik

Gdy piszesz własny plik `.dsp`: potrzebujesz operatora kompozycji, nazwy funkcji z biblioteki
standardowej, gotowego łańcucha (górnoprzepustowy, korektor, kompresor, ogranicznik, pogłos)
albo sygnatury funkcji, której nie ma w `SKILL.md`.

## Operatory

| Zapis | Znaczenie |
|---|---|
| `A : B` | szeregowo (wyjścia A do wejść B) |
| `A , B` | równolegle |
| `A <: B` | rozgałęzienie (kopia wyjść A na wejścia B) |
| `A :> B` | sumowanie wyjść A na mniej wejść B |
| `A ~ B` | sprzężenie zwrotne z opóźnieniem 1 próbki |
| `_`, `!` | przewód, odcięcie |
| `x'`, `x@(n)` | opóźnienie o 1 i o n próbek |
| `par(i, N, E)`, `seq(…)`, `sum(…)` | N kopii równolegle, szeregowo, z sumą |
| `hslider("nazwa[unit:Hz]", init, min, max, krok)` | parametr; w programie `sndfile.cpp` opcja `-nazwa` |
| `ma.SR` | częstotliwość próbkowania |
| `process = …;` | definicja główna |

## Przestrzenie nazw po `import("stdfaust.lib");`

`fi.` filtry, `os.` oscylatory, `re.` pogłosy, `co.` kompresory, `en.` obwiednie, `no.` szumy,
`de.` linie opóźniające, `ef.` efekty różne, `pf.` fazery i flangery, `an.` analizatory, `ba.`
podstawy, `ma.` matematyka, `ro.` trasowanie, `si.` sygnały, `sp.` przestrzeń, `ve.` efekty
analogowe, `pm.` modele fizyczne, `sy.` syntezatory. Pliki: `/usr/share/faust/*.lib` (50 plików).
Sygnatura funkcji z sekcji `#### Usage`:

```bash
grep -n -A14 '(co.)compressor_stereo' /usr/share/faust/compressors.lib
```

## Klocki sprawdzone kompilacją

```faust
import("stdfaust.lib");
fc   = hslider("fc", 800, 50, 15000, 1) : si.smoo;   // wygładzony parametr, bez trzasków
hp   = fi.highpass(2, 80);
lp   = fi.lowpass(2, fc);
eq   = fi.peak_eq(3, 3000, 1000);                     // dB, Hz, szerokość pasma Hz
komp = co.compressor_mono(4, -24, 0.01, 0.2);         // stosunek, próg dB, atak s, zwolnienie s
lim  = co.limiter_1176_R4_mono;
pog  = re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000);
ton  = os.osc(440);  pila = os.sawtooth(110);  szum = no.noise;
env  = en.ar(0.005, 1.2);  adsr = en.adsr(0.01, 0.1, 0.7, 0.3);
```

Faust nie sprawdza nieużywanych definicji — testowy `process` musi z nich korzystać.

## Łańcuch mastering (stereo)

```faust
import("stdfaust.lib");
kanal = fi.highpass(2, 80) : fi.peak_eq(3, 3000, 1000) : co.compressor_mono(4, -24, 0.01, 0.2)
      : *(ba.db2linear(6)) : co.limiter_1176_R4_mono;
process = kanal, kanal;
```

Próba (5 s melodii): szczyt −16,7 → −9,8 dBFS, RMS −31,2 → −26,4 dB; 5 min stereo w 1,4 s.
Docelowe LUFS ustaw potem `ffmpeg-normalize` — Faust zajmuje się barwą i dynamiką.

## Pogłos z mieszaniem

```faust
import("stdfaust.lib");
mix = hslider("mieszanie", 0.3, 0, 1, 0.01);
process = _, _ <: (_, _), re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000) : ro.interleave(2,2)
        : (*(1-mix) + *(mix)), (*(1-mix) + *(mix));
```

`<:` kopiuje parę wejść na tor suchy i mokry, `ro.interleave(2,2)` układa pary (suchyL, mokryL,
suchyP, mokryP). Wyjście ma długość wejścia — przed pogłosem dopisz ciszę (`sox we.wav p.wav pad 0 3`).

## Wydajność

`faust -vec -vs 32` i `g++ -O3 -march=native` skróciły łańcuch mastering 5 min stereo z 1,43 s do
0,66 s (`-march=native` tylko dla programów uruchamianych na tej maszynie). `-double` (2,15 s) dla
filtrów bardzo niskich częstotliwości i długich sprzężeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faust` · danaco-id-0495 · plik `references/klocki-i-biblioteki.md`
