---
skill: scsynth
danaco-id: danaco-id-0531
program: scsynth
plik: references/przepisy-rozszerzone.md
temat: "Przepisy rozszerzone scsynth"
---

# Przepisy rozszerzone scsynth

## Kiedy czytać ten plik

Czytaj go, gdy zadanie wykracza poza prosty akord: nuty trzymane z puszczeniem klawisza, efekt przejścia,
sonifikacja danych, próbki z bufora, efekt na istniejącym pliku WAV, szyny prywatne, komplet dźwięków
interfejsu albo UGen spoza biblioteki. Każdy przepis zaczyna się od importu biblioteki ze `scripts/`.

W skryptach Pythona zacznij od:

```python
import os, sys; sys.path.insert(0, os.environ.get("SKILL_DIR", ".") + "/scripts")
from scsyndef import *
```

## Przepis 1. Nuty trzymane: obwiednia ASR i puszczenie klawisza (/n_set gate 0)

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

## Przepis 2. Efekt przejścia „swish”: szum, filtr przemiatany, ruch w panoramie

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

## Przepis 3. Sonifikacja danych: wartość → wysokość, czas → panorama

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

## Przepis 4. Odtwarzanie i transpozycja próbek z bufora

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

## Przepis 5. Efekt na istniejącym pliku WAV (wejście NRT)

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

## Przepis 6. Szyny prywatne i kolejność węzłów: źródła → echo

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

## Przepis 7. Komplet dźwięków interfejsu jednym skryptem

```python
# zestaw.py – komplet dźwięków interfejsu: każdy dźwięk to osobna partytura i osobny plik
import os, sys, subprocess; sys.path.insert(0, os.environ.get("SKILL_DIR", ".") + "/scripts")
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

## Przepis 8. UGen spoza biblioteki – metronom z Impulse i Decay2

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

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scsynth` · danaco-id-0531 · plik `references/przepisy-rozszerzone.md`