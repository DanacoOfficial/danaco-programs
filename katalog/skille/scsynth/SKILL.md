---
name: scsynth
description: "scsynth 3.13 renderuje syntezę dźwięku SuperCollider bez karty dźwiękowej: partytura OSC z definicjami syntezatorów (SynthDef) trafia do pliku WAV lub AIFF w trybie bez czasu rzeczywistego (-N), setki razy szybciej niż czas rzeczywisty. Na serwerze nie ma sclang, więc paczka daje bibliotekę Pythona scripts/scsyndef.py (SinOsc, Saw, szumy, filtry, obwiednie, Pan2, FreeVerb, PlayBuf, bufory) i skrypt renderuj.sh, który wykrywa ciszę. Używaj, gdy padają słowa SuperCollider, synthdef, dźwięk z kodu, efekt dźwiękowy interfejsu lub gry, sonifikacja danych, akordy i melodie z algorytmu, pogłos albo echo na istniejącym pliku WAV, odtwarzanie i transpozycja próbek. Gotowe brzmienia z banków to zynaddsubfx, język DSP na plikach to faust, proste operacje to sox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0531
  program: scsynth
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "3.13.0"
---

# scsynth

`scsynth` to silnik dźwiękowy SuperCollider: wykonuje graf generatorów (UGenów) opisany w definicji
syntezatora i sterowany komunikatami OSC. W trybie `-N` czyta partyturę (komunikaty OSC z czasem)
i zapisuje plik, więc godzina dźwięku powstaje w ułamku sekundy. Bez `sclang` definicje buduje się
w Pythonie biblioteką ze `scripts/`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scsynth` → `/danaco-nexus/danaco-programs/bin/scsynth`, `scsynth -v` → `scsynth 3.13.0` |
| wtyczki UGen | `/usr/lib/SuperCollider/plugins/*.so` (oscylatory, filtry, szum, opóźnienia, pogłos, FFT, ziarna, chaos) |
| brak | `sclang`, `scide`, Quarks |
| renderowanie | tylko tryb NRT; karty dźwiękowej nie ma |

Kiedy co innego: brzmienia z banków — `zynaddsubfx`; MIDI z bankiem SF2 — `fluidsynth`; efekt jako
osobny program na wielu plikach — `faust`; jeden ton — `sox -n t.wav synth 1 sine 440`; muzyka z opisu
słownego — `ace-step`; cięcie i konwersja — `sox`, `ffmpeg`.

## Model: szyny, węzły, partytura

- Szyny audio: `0…o-1` to wyjścia (plik), `o…o+i-1` to wejścia (plik wejściowy NRT), wyżej szyny
  prywatne do łączenia syntezatorów (przy `-o 2 -i 2` bezpiecznie od 16).
- Komunikaty: `/d_recv` wysyła definicję, `/s_new nazwa numer akcja grupa parametr wartość…` tworzy
  syntezator, `/n_set` zmienia parametr, `/b_allocRead` wczytuje plik do bufora.
- Długość pliku to czas ostatniego pakietu partytury; `Partytura.zapisz(plik, koniec)` dodaje go sam.
- Kolejność węzłów decyduje o dźwięku: źródła (`akcja=0`, początek grupy) muszą być przed efektami.

Opcje trybu NRT: `-N partytura wejście wyjście częstotliwość nagłówek próbka`, gdzie wejście `_` oznacza
brak, nagłówek to `WAV` lub `AIFF`, próbka `int16`, `int24` albo `float`. Zawsze podawaj `-o 2` (domyślnie
8 kanałów, a szyny wejścia przesuwają się wtedy na 8) i `-i` przy pliku wejściowym; `-D 0` wyłącza
szukanie definicji w katalogu użytkownika, `-V -1` ucisza dziennik, `-m KB` zwiększa pamięć opóźnień.

API biblioteki (`from scsyndef import *`):

| Element | Użycie |
|---|---|
| `with SynthDef("nazwa", freq=440.0, amp=0.2) as sd:` | definicja; parametry jako `sd.freq`, `sd.amp` |
| `SinOsc`, `Saw`, `Pulse`, `LFTri`, `WhiteNoise`, `PinkNoise` | źródła |
| `LPF`, `HPF`, `RLPF` | filtry |
| `Line`, `XLine` | przebiegi sterujące |
| `EnvGen(perc(a, z), done=2)`, `EnvGen(asr(a, p, w), gate=sd.gate, release_node=1)` | obwiednie; `done=2` zwalnia syntezator |
| `Pan2(x, pos)` → `p[0]`, `p[1]` | panorama |
| `FreeVerb`, `CombN` | pogłos, echo |
| `PlayBuf`, `In`, `Out` | bufory, wejścia, wyjścia |
| `UGen("Nazwa", AR, [wejścia], n_wy)` | dowolny inny generator (kolejność wejść jak w dokumentacji SuperCollider) |
| `Partytura()`, `.definicja(sd)`, `.nuta(t, "nazwa", **param)`, `.dodaj(t, msg(...))`, `.zapisz(plik, koniec)` | partytura |

## Koncepcja przed syntezą

Dźwięk z kodu ma coś znaczyć: najpierw funkcja (potwierdzenie, błąd, przejście, tło), potem kształt w czasie (obwiednia, wysokość),
trzy kierunki różniące się ideą (interwał, tekstura, rytm), test na jednej nucie i ocena miarą oraz widmem. Banały do ominięcia:
czysty sinus bez obwiedni, wszystkie dźwięki interfejsu o tej samej wysokości, szczyt blisko 0 dBFS. Szczegóły, czasy i poprawki:
`references/koncepcja-i-ocena-dzwieku.md`.

## Przepisy

Każdy render kończy się pomiarem: cisza nie daje żadnego komunikatu, a jest najczęstszym błędem.
`scripts/renderuj.sh` renderuje, wypisuje długość i poziomy, a przy ciszy kończy się kodem 3.

### Gotowy akord z biblioteki

```bash przepis
python3 $SKILL_DIR/scripts/scsyndef.py demo.osc
$SKILL_DIR/scripts/renderuj.sh demo.osc demo.wav
# oczekiwane: długość: 2.501333 s
# oczekiwane: dźwięk: tak
```

Skrypt demo definiuje piłokształtny syntezator z filtrem i panoramą oraz trzy nuty arpeggia A-dur.

### Własna definicja: efekt przejścia „swish”

```bash przepis
python3 $SKILL_DIR/scripts/przyklad-swish.py
$SKILL_DIR/scripts/renderuj.sh swish.osc swish.wav
# oczekiwane: długość: 1.00
# oczekiwane: dźwięk: tak
```

Szum filtrowany przemiatanym filtrem RLPF z obwiednią sinusoidalną i ruchem z lewej do prawej;
`time_scale` skaluje czasy obwiedni do `dur`.

### Pułapka kolejności: efekt przed źródłem daje ciszę

```bash przepis
python3 $SKILL_DIR/scripts/przyklad-kolejnosc.py
$SKILL_DIR/scripts/renderuj.sh dobrze.osc dobrze.wav | tail -1
$SKILL_DIR/scripts/renderuj.sh zle.osc zle.wav | tail -1 || true
# oczekiwane: dźwięk: tak
# oczekiwane: CISZA
```

Źródło dodane na początek grupy (`akcja=0`) gra przed efektem; dodane na koniec (`akcja=1`) powstaje
za efektem, który czyta pustą szynę.

### Pogłos na istniejącym pliku WAV

```bash przepis
sox -n -r 48000 -c 2 we.wav synth 1 sine 440 vol 0.5 fade 0.01 1 0.3
sox we.wav we-pad.wav pad 0 3
python3 $SKILL_DIR/scripts/przyklad-poglos.py
$SKILL_DIR/scripts/renderuj.sh poglos.osc wy.wav we-pad.wav 48000 2
# oczekiwane: długość: 4.00
# oczekiwane: dźwięk: tak
```

Wejście pliku leży na szynach za wyjściami: przy `-o 2 -i 2` to szyny 2 i 3, stąd `In(2, 2)`. Częstotliwość
w `-N` musi równać się częstotliwości pliku wejściowego (inaczej scsynth tylko ostrzega i zmienia
wysokość) — wcześniej `sox we.wav -r 48000 we48.wav`. `pad 0 3` zostawia miejsce na ogon pogłosu.

### Ocena miarami: długość, szczyt, RMS, cisza na początku i końcu

```bash przepis
python3 $SKILL_DIR/scripts/przyklad-swish.py
$SKILL_DIR/scripts/renderuj.sh swish.osc swish.wav > /dev/null
bash $SKILL_DIR/scripts/ocena-dzwieku.sh swish.wav efekt || true
# oczekiwane: dlugosc 1.0
# oczekiwane: rodzaj: efekt
# oczekiwane: uwagi:
```

Skrypt oznacza ciszę na początku „swish” jako uwagę, bo narastanie obwiedni trwa 0,1 s; dla przejść jest to zamierzone,
dla kliknięcia — błąd. Rodzaje: `efekt`, `muzyka`, `mowa` (inne progi poziomu i ciszy).

### Próba generatora spoza biblioteki

```bash przepis
python3 -I "$SKILL_DIR/scripts/probuj-ugen.py" BPF ar SZUM 1000 0.3
python3 -I "$SKILL_DIR/scripts/probuj-ugen.py" NieIstnieje ar 1 || echo "kod=$?"
# oczekiwane: dźwięk: tak
# oczekiwane: CISZA
# oczekiwane: kod=3
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cisza w całym pliku, brak komunikatów | efekt przed źródłem, zły numer szyny albo nieistniejąca nazwa generatora | źródła `akcja=0`, efekty `akcja=1`; mierz `renderuj.sh` |
| `SynthDef … not found` | inna nazwa w `/s_new` niż w definicji albo brak `/d_recv` przed nutą | `pt.definicja(sd)` przed nutami |
| efekt na pliku nic nie słyszy | wejście nie na szynie, którą czyta `In` | `-i 2 -o 2` i `In(2, 2)`; przy innym `-o` użyj `In(o, i)` |
| nuta nie kończy się | obwiednia z `release_node` bez `/n_set gate 0` | dodaj puszczenie albo użyj `perc` |
| plik dłuższy lub krótszy niż dźwięk | długość = czas ostatniego pakietu | `pt.zapisz(plik, koniec)` z zapasem na wybrzmienie |
| `soxi WARN … missing extended part of fmt chunk` | próbka `float` | renderuj w `int16` albo `int24` |
| `open directory failed …/synthdefs` | szukanie definicji w katalogu użytkownika | `-D 0` |
| `alloc failed`, brak echa przy wielu efektach | za mała pamięć czasu rzeczywistego | `-m 65536` |
| setki linii `nextOSCPacket` | komunikaty trybu NRT | `-V -1` albo `grep -v nextOSCPacket` |

Gęste partytury (tysiące nakładających się nut) wymagają `-n 8192`; nuty z `done=2` zwalniają się same.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/koncepcja-i-ocena-dzwieku.md` | projektujesz dźwięk z kodu: funkcja, kierunki, czasy dźwięków interfejsu, ocena miarą i widmem, poprawki |
| `scripts/ocena-dzwieku.sh` | po renderze: szczyt, RMS, przesterowanie, DC, cisza na początku i końcu z uwagami |
| `scripts/scsyndef.py` | zawsze przy budowie definicji i partytur; `python3 scsyndef.py demo.osc` zapisuje przykład |
| `scripts/przyklad-swish.py`, `scripts/przyklad-kolejnosc.py`, `scripts/przyklad-poglos.py` | wzorce do przepisów w tym pliku; kopiuj i przerabiaj |
| `references/ugeny-spoza-biblioteki.md` | gdy potrzebny jest generator spoza API albo dźwięk wychodzi cichy lub niespodziewanie głośny: sprawdzone wejścia, ciche błędy |
| `scripts/probuj-ugen.py` | próba jednego generatora z podanymi wejściami: render, RMS, kod 3 przy ciszy |
| `scripts/renderuj.sh` | render partytury i pomiar wyniku (długość, szczyt, RMS, wykrycie ciszy) |
| `references/przepisy-rozszerzone.md` | nuty trzymane z puszczeniem klawisza, sonifikacja danych, próbki z bufora, komplet dźwięków interfejsu, UGeny spoza biblioteki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scsynth` · danaco-id-0531 · plik `SKILL.md`
