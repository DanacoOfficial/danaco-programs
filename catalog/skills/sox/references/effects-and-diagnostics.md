---
skill: sox
danaco-id: danaco-id-0533
program: sox
plik: references/effects-and-diagnostics.md
temat: "Efekty, redukcja szumu profilem, kompresja, kanały, przygotowanie mowy, diagnostyka, wydajność"
---

# sox — efekty i diagnostyka

Kiedy czytać ten plik: przy odszumianiu, wyrównywaniu dynamiki lektora, przemapowaniu kanałów,
przygotowaniu nagrania pod model mowy albo gdy trzeba zinterpretować `stat` i spektrogram.

## Najważniejsze efekty

| Efekt | Działanie |
|---|---|
| `norm [dBFS]`, `gain N`, `gain -n -3`, `vol X` | poziom: normalizacja szczytowa, wzmocnienie dB, normalizacja do −3 dBFS, mnożnik |
| `fade [typ] in [stop] [out]` | narastanie i wyciszenie (`-0` = do końca) |
| `trim START [DŁ]`, `trim -3` | wycinek; ujemny początek liczy od końca |
| `silence 1 0.1 1%` | usuwa ciszę z początku; z `reverse … reverse` także z końca |
| `vad -t 3` | obcina ciszę przed mową (detekcja mowy) |
| `rate -v 24000` | resampling najwyższej jakości |
| `tempo`, `pitch`, `speed` | tempo bez zmiany wysokości, wysokość bez zmiany tempa, oba |
| `channels 1`, `remix 1`, `remix 1,2` | mono (średnia), wybrany kanał, suma kanałów |
| `highpass 80`, `lowpass`, `equalizer`, `bass`, `treble` | filtry |
| `compand 0.3,1 -90,-60,-60,-30,-20,-20 -5` | wyrównanie dynamiki mowy |
| `noiseprof`, `noisered PROFIL 0.21` | redukcja szumu profilem |
| `reverb`, `echo`, `chorus` | efekty przestrzenne |
| `splice` | płynne sklejenie |
| `stat`, `stats`, `spectrogram` | analiza (`-n` jako wyjście) |

## Redukcja szumu profilem

```bash
sox nagranie.wav -n trim 0 0.5 noiseprof szum.prof   # profil z fragmentu SAMEGO szumu
sox nagranie.wav czyste.wav noisered szum.prof 0.21
```

Pomiar (02.10.2026; mowa 41 s z szumem różowym; ocena jakości Audiobox PQ, oryginał 5,42; WER whisperx):

| Wariant | PQ | WER |
|---|---|---|
| profil z fragmentu, w którym była mowa, siła 0,21 / 0,3 / 0,5 | 4,26 / 3,68 / 3,23 (gorzej niż bez odszumiania) | — |
| profil z czystego szumu, siła 0,21 / 0,3 | 5,84 / 5,69 | 4,3% |
| `deep-filter` | 6,82 | 4,3% |

Przerwę z samym szumem znajdziesz `ffmpeg -af silencedetect=noise=-35dB:d=0.4`. Odszumianie nie
poprawia zrozumiałości dla ASR — robi się je dla słuchacza. `noisered` zostaw dla szumu stałego pod
muzyką i efektami.

## Lektor: kolejność łańcucha

```bash
sox surowe.wav lektor.wav gain -n -3 highpass 80 vad -t 3 reverse vad -t 3 reverse compand 0.3,1 -90,-60,-60,-30,-20,-20 -5 norm -1
```

`gain -n -3` daje zapas przed `compand` i `highpass` (bez niego `clipped 93 samples`). Głębokie głosy
męskie mają energię blisko 80–100 Hz — wtedy `highpass 60`. Głośność docelową w LUFS ustaw potem
`ffmpeg-normalize`.

## Wejście dla modeli mowy

| Wymaganie modelu | Efekt |
|---|---|
| częstotliwość (16 kHz ASR, 22,05–24 kHz wiele TTS) | `rate -v 16000` |
| mono | `channels 1` |
| bez ciszy na brzegach | `silence 1 0.1 1% reverse silence 1 0.1 1% reverse` |
| próbka głosu 5–15 s do klonowania | `trim START DŁUGOŚĆ` |

## Czytanie diagnostyki

- `Maximum amplitude` równe lub bliskie 1,0 — przester (nie do odzyskania; `norm` zapobiega pogłębieniu).
- `RMS amplitude` poniżej ok. 0,05 — nagranie za ciche.
- niezerowy `DC offset` — przesunięcie linii zera (`highpass 10` albo `dcshift`).
- spektrogram: rozmyte pasmo w tle = szum; poziome nasycenie = klipping; obcięte górne pasmo = niska
  częstotliwość albo wcześniejsza kompresja stratna.

## Wydajność

- `rate -v` jest wolniejszy niż domyślny `rate`; opłaca się przy dużej zmianie częstotliwości.
- `noisered`, `compand`, `reverb` liczą więcej niż `trim` i `gain`.
- Formaty stratne koduj raz, na końcu; obróbkę pośrednią rób w WAV lub FLAC.
- Setki plików: `xargs -P 4` (kilka procesów), nie wątki sox.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sox` · danaco-id-0533 · plik `references/effects-and-diagnostics.md`
