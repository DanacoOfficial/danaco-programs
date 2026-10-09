---
name: scsynth
description: "scsynth 3.13 – serwer syntezy dźwięku SuperCollider na serwerze Danaco, używany w trybie bez czasu rzeczywistego (-N): renderuje partyturę OSC do WAV/AIFF bez karty dźwiękowej, setki razy szybciej niż czas rzeczywisty. Na serwerze nie ma sclang – skill daje bibliotekę Pythona references/scsyndef.py (SynthDef jak w SuperCollider: SinOsc, Saw, szumy, filtry LPF/HPF/RLPF, obwiednie perc/asr z EnvGen, Pan2, FreeVerb, PlayBuf, In/Out, arytmetyka na sygnałach + budowa partytury) i sprawdzone przepisy: akordy i melodie, nuty trzymane z /n_set gate, efekty przejść (swish), odtwarzanie i transpozycja próbek z bufora, pogłos na istniejącym pliku WAV. Użyj, gdy pada: SuperCollider, synthdef, dźwięk z kodu, efekt dźwiękowy interfejsu lub gry, sonifikacja danych, render partytury OSC. Brzmienia z banków – zynaddsubfx; efekty na plikach w języku DSP – faust; proste operacje – sox; muzyka z opisu – ace-step."
license: "SuperCollider (scsynth i wtyczki UGen) – GNU GPL v3; wyrenderowany dźwięk nie podlega licencji programu; references/scsyndef.py – napisany dla Danaco, do swobodnego użycia."
---

# scsynth – synteza dźwięku z partytury OSC, bez sclang

## 1. Do czego służy i kiedy nie

`scsynth` to silnik dźwiękowy SuperCollider: wykonuje graf **UGenów** (generatorów, filtrów, obwiedni,
efektów) opisany w definicji syntezatora (**SynthDef**) i sterowany komunikatami OSC. W trybie NRT
(`-N`) czyta partyturę – plik z komunikatami OSC opatrzonymi czasem – i zapisuje wynik do pliku, bez
karty dźwiękowej i znacznie szybciej niż czas rzeczywisty.

| Zadanie | Narzędzie |
|---|---|
| Dźwięk z kodu: tony, akordy, efekty interfejsu i gier, sonifikacja danych | **scsynth** + `scsyndef.py` |
| Odtwarzanie i transpozycja sampli według partytury | **scsynth** (przepis 6) |
| Własny efekt (filtr, kompresor, pogłos) na wielu plikach | `faust` (programy na WAV) albo **scsynth** (przepis 7) |
| Gotowe brzmienia syntezatora z banków | `zynaddsubfx` |
| Utwór z projektu DAW | `lmms` |
| Plik MIDI z bankiem SF2 | `fluidsynth` |
| Muzyka z opisu słownego | `ace-step`, `stable-audio` |
| Cięcie, głośność, format | `sox`, `ffmpeg` |

Kiedy **nie** używać: do realistycznych instrumentów akustycznych (próbki – fluidsynth/sfizz), do
gotowych utworów (DAW), gdy wystarczy jeden ton (`sox -n wynik.wav synth 1 sine 440`).

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Serwer syntezy | `scsynth` → `/danaco-nexus/danaco-programs/bin/scsynth` (pakiet systemu), `scsynth -v` → `scsynth 3.13.0` |
| Wtyczki UGen | `/usr/lib/SuperCollider/plugins/*.so` – Osc, Filter, Noise, Delay, Reverb, Pan, LF, Trigger, Grain, FFT/PV, Chaos, Demand, DiskIO, PhysicalModeling, ML (analiza) i inne |
| Biblioteka skilla | `/danaco-nexus/danaco-programs/katalog/skille/scsynth/references/scsyndef.py` (SynthDef + Partytura) |
| Pierwszy przykład (bajty ręcznie) | `references/partytura-nrt.py` – sinus, trzy nuty |
| Brak | `sclang`, `scide`, Quarks – definicje powstają w Pythonie |

Opcje ważne w NRT (`scsynth -h`):

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `-N partytura wejście wyjście SR nagłówek próbka` | tryb NRT; wejście `_` = brak; nagłówek `WAV`/`AIFF`; próbka `int16`, `int24`, `float` | – |
| `-o N`, `-i N` | liczba kanałów wyjścia/wejścia | **8 i 8** – zawsze podawaj (`-o 2`) |
| `-D 0` | nie wczytuj synthdefów z katalogu użytkownika | 1 |
| `-m KB` | pamięć czasu rzeczywistego (linie opóźniające, pogłosy) | 8192 |
| `-z N` | rozmiar bloku (rozdzielczość czasowa sterowania) | 64 |
| `-V -1` | mniej komunikatów | 0 |
| `-U ścieżki` | katalogi wtyczek UGen | systemowe |

## 3. Jak działa partytura i SynthDef (model pojęciowy)

- **Szyny audio**: 0…(o−1) to wyjścia (plik wynikowy), o…(o+i−1) to wejścia (plik wejściowy w NRT),
  wyżej – szyny prywatne do łączenia syntezatorów.
- **SynthDef**: parametry (`freq`, `amp`, `gate`…) + lista UGenów; każdy UGen ma tempo: `AR` audio,
  `KR` sterowanie (co blok), `IR` stała przy starcie. Biblioteka `scsyndef.py` zapisuje go w formacie
  SCgf v2 (wysyłany w partyturze komunikatem `/d_recv`).
- **Węzły**: `/s_new nazwa numer akcja grupa param wartość…` tworzy syntezator; `/n_set numer param
  wartość` zmienia parametr; `/n_free numer` usuwa. Obwiednia z `done=2` usuwa syntezator sama.
- **Bufory**: `/b_allocRead numer ścieżka 0 -1` wczytuje plik dźwiękowy do bufora (próbki).
- **Długość pliku** = czas ostatniego pakietu partytury (`Partytura.zapisz(plik, koniec)` dodaje go sam).

API biblioteki (`from scsyndef import *`):

| Element | Użycie |
|---|---|
| `with SynthDef("nazwa", freq=440.0, amp=0.2) as sd:` | definicja; parametry dostępne jako `sd.freq`, `sd.amp` |
| `SinOsc(f)`, `Saw(f)`, `Pulse(f, w)`, `LFTri(f)`, `WhiteNoise()`, `PinkNoise()` | źródła (AR) |
| `LPF(x, f)`, `HPF(x, f)`, `RLPF(x, f, rq)` | filtry |
| `Line(a, b, t)`, `XLine(a, b, t)` | przebiegi sterujące (KR) |
| `EnvGen(perc(a, z))`, `EnvGen(asr(a, p, w), gate=sd.gate, release_node=1)` | obwiednie; `done=2` zwalnia syntezator |
| `EnvGen([0, (1, 0.6, "sin"), (0, 0.4, "sin")], time_scale=…)` | obwiednia własna: (poziom, czas, krzywa `lin`/`exp`/`sin`/`step`/liczba) |
| `Pan2(x, pos)` → `p[0]`, `p[1]` | panorama stereo |
| `FreeVerb(x, mix, room, damp)`, `CombN(x, max, delay, decay)` | pogłos, echo |
| `PlayBuf(kanały, buf, rate, …)`, `In(szyna, n)`, `Out(szyna, *sygnały)` | bufory, wejścia, wyjścia |
| `a * b`, `a + b`, `a - b`, `a / b` | arytmetyka (BinaryOpUGen) – na sygnałach i liczbach |
| `UGen("Nazwa", AR, [wejścia], n_wy)` | dowolny inny UGen (kolejność wejść jak w dokumentacji SC) |
| `Partytura()`, `.definicja(sd)`, `.nuta(t, "nazwa", **param)`, `.dodaj(t, msg(...))`, `.zapisz(plik, koniec)` | partytura |

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

Na początku każdego skryptu:

```python
import sys; sys.path.insert(0, "/danaco-nexus/danaco-programs/katalog/skille/scsynth/references")
from scsyndef import *
```

Render zawsze tak samo (stereo, 48 kHz):

```bash
scsynth -D 0 -V -1 -N partytura.osc _ wynik.wav 48000 WAV int16 -o 2 2>&1 | grep -v nextOSCPacket
sox wynik.wav -n stats 2>&1 | grep -E 'Pk lev|RMS lev'       # brak ciszy i przesteru
```

### Przepis 1. Gotowe demo biblioteki – akord piłokształtny z filtrem i panoramą

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/scsynth/references/scsyndef.py demo.osc
scsynth -D 0 -N demo.osc _ demo.wav 48000 WAV int16 -o 2
```

Definicja w demo:

```python
with SynthDef("pila", freq=220.0, amp=0.2, pan=0.0) as sd:
    env = EnvGen(perc(0.01, 1.5), done=2)          # atak 10 ms, zanik 1,5 s, potem zwolnienie węzła
    x = LPF(Saw(sd.freq), 1800) * env * sd.amp
    p = Pan2(x, sd.pan)
    Out(0, p[0], p[1])
pt = Partytura(); pt.definicja(sd)
for i, (f, pan) in enumerate([(220, -0.5), (277.18, 0), (329.63, 0.5)]):
    pt.nuta(i * 0.25, "pila", freq=f, pan=pan)     # arpeggio A-dur
pt.zapisz("demo.osc", 2.5)
```

Wynik próby: 2,50 s, szczyt -17,3 dBFS, RMS -34,7 dB, render 0,04 s. Definicja zadziałała za
pierwszym razem – biblioteka sama numeruje stałe, wejścia i wyjścia (źródło błędów przy pisaniu bajtów
ręcznie, por. `partytura-nrt.py`).

### Przepis 2. Nuty trzymane: obwiednia ASR i puszczenie klawisza (/n_set gate 0)

```python
with SynthDef("organy", freq=220.0, amp=0.15, gate=1.0) as sd:
    env = EnvGen(asr(0.02, 1.0, 0.4), gate=sd.gate, release_node=1, done=2)
    x = (SinOsc(sd.freq) + SinOsc(sd.freq * 2) * 0.5 + SinOsc(sd.freq * 3) * 0.25) * env * sd.amp
    Out(0, x, x)
pt = Partytura(); pt.definicja(sd)
for t, d, f in [(0, 1.0, 261.63), (0, 1.0, 329.63), (1.0, 1.5, 293.66), (1.0, 1.5, 349.23)]:
    n = pt.nuta(t, "organy", freq=f)
    pt.dodaj(t + d, msg("/n_set", n, "gate", 0.0))          # puszczenie klawisza
pt.zapisz("organy.osc", 3.2)
```

Pomiar RMS w oknach 50 ms: 0,5 s → -15,1 dB, 1,5 s → -15,2 dB, 2,4 s (drugi akord jeszcze trzymany)
→ -15,2 dB, 2,95 s → cisza (wybrzmienie 0,4 s po puszczeniu w 2,5 s). `release_node=1` zatrzymuje
obwiednię na poziomie po ataku, dopóki `gate > 0`. Wartość w `msg` może być `0.0` albo `0` – scsynth
przyjmuje oba typy (sprawdzone: z `0` wynik identyczny).

### Przepis 3. Efekt przejścia „swish”: szum, filtr przemiatany, ruch w panoramie

```python
with SynthDef("swish", dur=0.8, amp=0.5) as sd:
    f = XLine(300, 8000, sd.dur)                                          # 300 Hz → 8 kHz wykładniczo
    env = EnvGen([0, (1, 0.6, "sin"), (0, 0.4, "sin")], time_scale=sd.dur, done=2)
    x = RLPF(WhiteNoise(), f, 0.3) * env * sd.amp
    p = Pan2(x, Line(-0.8, 0.8, sd.dur))                                  # z lewej do prawej
    Out(0, p[0], p[1])
pt = Partytura(); pt.definicja(sd); pt.nuta(0.05, "swish", dur=0.8)
pt.zapisz("swish.osc", 1.0)
```

```bash
scsynth -D 0 -N swish.osc _ swish.wav 48000 WAV float -o 2
sox swish.wav -t wav -e signed -b 24 swish24.wav        # float WAV → 24 bit (patrz pułapka)
```

Pomiar: na początku L -34,1 / P -41,2 dB, pod koniec L -27,8 / P -20,5 dB – dźwięk przesuwa się w
prawo; szczyt -2,8 dBFS. `time_scale` skaluje czasy obwiedni (0,6 + 0,4 = 1 × `dur`). Plik `float`
daje przy odczycie `soxi WARN wav: wave header missing extended part of fmt chunk` – działa, ale
niektóre programy go odrzucą; do oddania konwertuj na `int16`/`int24` albo renderuj od razu w `int24`.

### Przepis 4. Sonifikacja danych: wartość → wysokość, czas → panorama

```python
import math
dane = [math.sin(i / 7) * 50 + 50 + (i % 5) for i in range(480)]      # tu: Twoje dane
lo, hi = min(dane), max(dane)
with SynthDef("ping", freq=440.0, amp=0.15, pan=0.0) as sd:
    x = SinOsc(sd.freq) * EnvGen(perc(0.005, 0.25), done=2) * sd.amp
    p = Pan2(x, sd.pan); Out(0, p[0], p[1])
pt = Partytura(); pt.definicja(sd)
for i, v in enumerate(dane):
    midi = 48 + (v - lo) / (hi - lo) * 36                              # zakres 3 oktaw (C3–C6)
    pt.nuta(i / 8, "ping", freq=440 * 2 ** ((midi - 69) / 12), pan=-0.8 + 1.6 * i / len(dane))
pt.zapisz("sonif.osc", len(dane) / 8 + 0.5)
```

Wynik: 480 nut → 60,5 s audio wyrenderowane w **0,04 s** (15 MB pamięci), partytura 41 kB; RMS
-28,4 dB, szczyt -15,7 dBFS. Przelicznik nuta MIDI → Hz: `440 * 2 ** ((m - 69) / 12)`. Skala
pentatoniczna (przyjemniejsza dla ucha niż ciągła): zaokrąglaj `midi` do najbliższego z
`[0, 2, 4, 7, 9]` + 12·k. Sonifikacja przydaje się w dostępności (wykresy dla osób niewidomych) i jako
efekt w materiałach wideo o danych.

### Przepis 5. Odtwarzanie i transpozycja próbek z bufora

```python
with SynthDef("probka", buf=0.0, rate=1.0, amp=0.8, pan=0.0) as sd:
    x = PlayBuf(1, sd.buf, sd.rate, 1, 0, 0, 2)          # mono; done=2 – koniec próbki zwalnia syntezator
    p = Pan2(x * sd.amp, sd.pan)
    Out(0, p[0], p[1])
pt = Partytura()
pt.dodaj(0.0, msg("/b_allocRead", 0, "/pełna/ścieżka/probka.wav", 0, -1))   # bufor 0 ← cały plik
pt.definicja(sd)
for i, r in enumerate([1.0, 1.5, 0.75, 2.0]):            # 1.5 = kwinta wyżej, 2.0 = oktawa wyżej
    pt.nuta(0.1 + i * 0.6, "probka", buf=0, rate=r, pan=-0.6 + i * 0.4)
pt.zapisz("sample.osc", 3.5)
```

Wynik: 3,5 s, szczyt -13,4 dBFS. `PlayBuf(1, …)` – liczba kanałów musi zgadzać się z plikiem (`soxi -c`);
dla stereo `PlayBuf(2, …)` i `Out(0, x[0], x[1])` bez `Pan2`. Ścieżka do pliku **bezwzględna**. `rate`
zmienia jednocześnie wysokość i długość (jak taśma); transpozycja o n półtonów: `rate = 2 ** (n / 12)`.
Bufor można ładować wielokrotnie (`/b_allocRead 1 …`, `/b_allocRead 2 …`) i używać w wielu nutach.

### Przepis 6. Efekt na istniejącym pliku WAV (wejście NRT)

```python
with SynthDef("poglos", mix=0.4, room=0.8) as sd:
    we = In(2, 2)                                        # przy -o 2 -i 2 wejście pliku to szyny 2 i 3
    l = FreeVerb(we[0], sd.mix, sd.room, 0.3)
    p = FreeVerb(we[1], sd.mix, sd.room, 0.3)
    Out(0, l, p)
pt = Partytura(); pt.definicja(sd); pt.nuta(0, "poglos", mix=0.5, room=0.9)
pt.zapisz("poglos.osc", dlugosc_pliku_s)                 # np. float(subprocess soxi -D)
```

```bash
sox we.wav we-pad.wav pad 0 3                            # miejsce na ogon pogłosu
scsynth -D 0 -N poglos.osc we-pad.wav wy.wav 48000 WAV int16 -i 2 -o 2
```

Pomiar ogona (wejście od 3 s ma ciszę): wyjście 3 s → -56 dB, 4 s → -69 dB, 5 s → -85 dB – pogłos
wybrzmiewa. **Numer szyny wejścia zależy od `-o`**: przy domyślnym `-o 8` wejście zaczyna się od szyny 8,
nie 2 – zawsze podawaj `-i` i `-o` jawnie i licz `In(o, i)`. Częstotliwość w `-N` musi równać się częstotliwości
pliku wejściowego: przy 44,1 kHz na wejściu i `48000` scsynth tylko ostrzega (`WARNING: input file sample
rate does not equal output sample rate.`) i nie przelicza próbek (dźwięk przyspieszony i wyższy) –
najpierw `sox we.wav -r 48000 we48.wav`.

### Przepis 7. Szyny prywatne i kolejność węzłów: źródła → echo

```python
with SynthDef("blip", freq=880.0, bus=16.0) as zr:            # źródło gra na szynę 16 (nie na wyjście)
    x = SinOsc(zr.freq) * EnvGen(perc(0.002, 0.15), done=2) * 0.3
    Out(zr.bus, x)
with SynthDef("echo", bus=16.0, czas=0.25, zanik=2.0) as ef:   # efekt czyta szynę 16
    x = In(ef.bus, 1)
    e = CombN(x, 1.0, ef.czas, ef.zanik)
    p = Pan2(x + e * 0.5, 0)
    Out(0, p[0], p[1])
pt = Partytura(); pt.definicja(zr); pt.definicja(ef)
pt.nuta(0.0, "echo", bus=16, czas=0.25, zanik=2.0)                       # efekt: koniec grupy
for i, f in enumerate([880, 1175, 1318]):
    pt.nuta(0.1 + i * 0.5, "blip", akcja=0, freq=f, bus=16)              # źródła: początek grupy
pt.zapisz("echo.osc", 4.0)
```

scsynth liczy węzły po kolei. W pierwszej próbie źródła dodawane na koniec grupy (za efektem) dały
**całkowitą ciszę** (RMS -inf we wszystkich oknach) – efekt czytał szynę, zanim źródło do niej
zapisało. Z `akcja=0` dla źródeł: 0,12 s → -25,7 dB (dźwięk), 0,37 s → -31,7 dB (pierwsze echo po
0,25 s), 3,0 s → -112 dB (wygaszone). Szyny prywatne zaczynają się za wyjściami i wejściami
(przy `-o 2 -i 2` bezpiecznie od 16). Bufory opóźnień (`CombN` maks. 1 s) zużywają pamięć `-m`; przy
wielu długich echach zwiększ `-m 65536`.

### Przepis 8. Komplet dźwięków interfejsu jednym skryptem

```python
# zestaw.py – komplet dźwięków interfejsu: każdy dźwięk to osobna partytura i osobny plik
import sys, subprocess; sys.path.insert(0, "/danaco-nexus/danaco-programs/katalog/skille/scsynth/references")
from scsyndef import *
with SynthDef("ton", freq=880.0, amp=0.3, zanik=0.3) as sd:
    x = (SinOsc(sd.freq) + SinOsc(sd.freq * 2.01) * 0.3) * EnvGen(perc(0.003, 1.0), time_scale=sd.zanik, done=2) * sd.amp
    Out(0, x, x)
DZWIEKI = {                        # nazwa: [(czas, Hz, zanik)]
    "sukces": [(0.0, 659.25, 0.25), (0.09, 987.77, 0.4)],
    "blad":   [(0.0, 311.13, 0.3), (0.12, 233.08, 0.45)],
    "klik":   [(0.0, 1760.0, 0.04)],
    "powiadomienie": [(0.0, 880.0, 0.3), (0.15, 1318.5, 0.3), (0.3, 1760.0, 0.5)],
}
for nazwa, nuty in DZWIEKI.items():
    pt = Partytura(); pt.definicja(sd)
    for t, f, z in nuty:
        pt.nuta(t, "ton", freq=f, zanik=z)
    koniec = max(t + z for t, f, z in nuty) + 0.05
    pt.zapisz(f"{nazwa}.osc", koniec)
    subprocess.run(["scsynth", "-D", "0", "-V", "-1", "-N", f"{nazwa}.osc", "_", f"{nazwa}.wav",
                    "48000", "WAV", "int16", "-o", "2"], check=True, capture_output=True)
    print(nazwa, koniec)
```

```bash
python3 zestaw.py                                   # 4 pliki WAV w 0,19 s
for f in sukces blad klik powiadomienie; do ffmpeg -v error -y -i $f.wav -ac 1 -c:a libopus -b:a 48k $f.webm; done
```

Wyniki: sukces 0,54 s (pk -7,9), błąd 0,62 s (pk -8,2), klik 0,09 s (pk -9,4), powiadomienie 0,85 s
(pk -8,1); pliki WebM/Opus 1,3–6,3 kB. Sukces – interwał rosnący (kwinta E5→H5), błąd – opadający
(kwarta Es4→B3), klik – krótki wysoki ton. Do stron dodaj wersję AAC/M4A (Safari) i ogranicz głośność
(dźwięki UI ok. -20 LUFS, nie głośniej niż treść).

### Przepis 9. UGen spoza biblioteki – metronom z Impulse i Decay2

```python
with SynthDef("tik", rytm=4.0, freq=1200.0) as sd:
    imp = UGen("Impulse", AR, [sd.rytm, 0])                   # Impulse.ar(freq, phase)
    obw = UGen("Decay2", AR, [imp, 0.001, 0.05])              # Decay2.ar(in, attackTime, decayTime)
    x = SinOsc(sd.freq) * obw * 0.4 * EnvGen([0, (1, 0.01, "lin"), (1, 1.9, "lin"), (0, 0.01, "lin")], done=2)
    Out(0, x, x)
```

Wynik (2,1 s, 4 uderzenia/s): w uderzeniu (0,5 s) RMS -22,6 dB, w przerwie (0,3–0,45 s) -86,6 dB,
szczyt -8,8 dBFS. Wejścia podawaj w kolejności z dokumentacji klasy SuperCollider (bez `mul`/`add` –
mnożenie i dodawanie rób operatorami). Nazwa musi istnieć we wtyczkach (`strings
/usr/lib/SuperCollider/plugins/*.so | grep -x Decay2`).

## 5. Integracja z innymi programami serwera

- `sox`, `ffmpeg` – kontrola (`stats`), konwersja float→int, normalizacja (`loudnorm`), kodowanie Opus/AAC/MP3.
- `faust` – gdy efekt ma być osobnym programem na wielu plikach; scsynth – gdy dźwięk powstaje z partytury.
- `zynaddsubfx`, `fluidsynth` – gotowe brzmienia; ich pliki WAV jako próbki w `PlayBuf` (przepis 5).
- `python3` + dane (`duckdb`, `pandas` w środowiskach projektu) – sonifikacja (przepis 4).
- `ffmpeg` + wideo: `-i film.mp4 -i dzwiek.wav -map 0:v -map 1:a -c:v copy -shortest` (efekty do montażu).
- `lmms` – gdy z efektów ma powstać utwór z aranżacją.

## 6. Wydajność

- NRT jest wielokrotnie szybszy od czasu rzeczywistego: 60 s audio z 480 nutami w 0,04 s; komplet
  4 dźwięków UI w 0,19 s razem ze startem procesów.
- Pamięć: kilkanaście MB; efekty z opóźnieniem korzystają z puli `-m` (domyślnie 8 MB).
- Limity: `-n` 1024 węzłów jednocześnie, `-b` 1024 bufory – przy gęstych partyturach (tysiące
  nakładających się nut) zwiększ `-n 8192`; nuty z `done=2` zwalniają się same.
- Partytura jest binarna i mała (kilkadziesiąt bajtów na nutę) – generuj ją w pamięci, nie ma potrzeby
  cache'owania.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Cisza w całym pliku, brak komunikatów | efekt przed źródłem w kolejności węzłów | źródła `akcja=0`, efekty `akcja=1` (przepis 7) |
| Cisza mimo poprawnej kolejności | błąd bajtów definicji (pisanej ręcznie) | używaj `scsyndef.py`; sprawdzaj `sox … stats` |
| `SynthDef … not found` | inna nazwa w `/s_new` niż w definicji albo brak `/d_recv` przed nutą | `pt.definicja(sd)` przed nutami, ta sama nazwa |
| Efekt na pliku nic nie słyszy | wejście nie na szynie, którą czyta `In` | `-i 2 -o 2` i `In(2, 2)`; przy innym `-o` – `In(o, i)` |
| `WARNING: input file sample rate does not equal output sample rate.` | inna częstotliwość pliku wejściowego | `sox we.wav -r 48000 we48.wav` |
| Nuta nie kończy się | obwiednia z `release_node` bez `/n_set gate 0` | dodaj puszczenie albo użyj `perc` |
| Plik dłuższy/krótszy niż dźwięk | długość = czas ostatniego pakietu | `pt.zapisz(plik, koniec)` z zapasem na wybrzmienie |
| `soxi WARN … missing extended part of fmt chunk` | format `float` | `int16`/`int24` albo konwersja `sox` |
| `open directory failed …/synthdefs` | szukanie definicji w katalogu użytkownika | `-D 0` |
| `alloc failed` / brak echa przy wielu efektach | za mała pamięć RT | `-m 65536` |
| Setki linii `nextOSCPacket` w dzienniku | informacje NRT | `-V -1` i `grep -v nextOSCPacket` |

## 8. Checklista

- [ ] Definicje z `scsyndef.py`, parametry z wartościami domyślnymi, obwiednie z `done=2`.
- [ ] Kolejność węzłów: źródła przed efektami; szyny prywatne ≥ 16.
- [ ] `-D 0 -N … -o 2` (i `-i` przy pliku wejściowym), częstotliwość zgodna z wejściem.
- [ ] Wynik zmierzony: długość (`soxi -D`), szczyt < -1 dBFS, brak ciszy (RMS > -60 dB).
- [ ] Format oddania: WAV int16/int24 albo Opus/AAC/MP3; głośność dopasowana do zastosowania.
- [ ] Partytury, skrypty i wyniki w katalogu projektu; nic w `~`.

## 9. Ścieżka nauki

1. Przepis 1 i model z sekcji 3 – szyny, węzły, obwiednie.
2. Przepisy 2–3 – nuty trzymane i automatyka parametrów (XLine, Line, time_scale).
3. Przepisy 4–5 – dane i próbki.
4. Przepisy 6–9 – efekty na plikach, szyny prywatne, komplet dźwięków, dowolne UGeny.

Zasada: w scsynth cisza jest najczęstszym błędem i nie daje komunikatu – każdy render mierz `sox … stats`
i przy ciszy sprawdzaj najpierw kolejność węzłów i numery szyn.

## 10. Licencja

scsynth i wtyczki UGen – GPL v3; dźwięk wygenerowany przez program nie jest objęty GPL i należy do
użytkownika (można go używać komercyjnie, np. w aplikacjach i grach). Rozpowszechnianie samego scsynth
razem z produktem (np. w aplikacji) wymaga spełnienia GPL v3 – w produktach używaj wyrenderowanych plików.
`references/scsyndef.py` i `partytura-nrt.py` – przykłady skilla, do swobodnego użycia i zmian.
