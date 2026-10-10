---
name: python-dawdreamer
description: "Python z DawDreamer 0.9.0, czyli DAW w kodzie bez okna: graf procesorów z syntezatorem Surge XT (VST3, 3008 fabrycznych patchy wczytywanych skryptem surge_patch.py), nuty MIDI z kodu albo pliku .mid, DSP w języku Faust (pogłos zita, echo, oscylatory), kompresor, filtry i miks, render do numpy i WAV setki razy szybciej niż czas rzeczywisty; gotowy skrypt dżingla. Używaj zawsze, gdy pada: dżingiel albo sygnał dźwiękowy z kodu, wyrenderuj MIDI syntezatorem, brzmienie Surge XT, wiele wariantów jednego motywu do wyboru, efekty Faust w skrypcie. Wbudowany pogłos i delay dają ciszę, oscylator kumuluje amplitudę — w paczce są sprawdzone zamienniki. Render bankiem SF2 lub SFZ to fluidsynth i sfizz_render, efekty na gotowym pliku airwindows, pomiar i mastering python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0519
  program: python-dawdreamer
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "dawdreamer 0.9.0"
---

# python-dawdreamer

DawDreamer buduje graf procesorów (instrumenty VST3, Faust, efekty, sumowanie), podaje do nich nuty MIDI
i renderuje wynik offline do tablicy numpy, deterministycznie co do grafu. To narzędzie do wsadowej produkcji
krótkich dźwięków: dżingle, sygnały interfejsu, akcenty do wideo, warianty jednego motywu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-dawdreamer` → `/danaco-nexus/danaco-programs/dzwiek/dawdreamer/srodowisko/bin/python` |
| pakiety | `dawdreamer` 0.9.0, `numpy`, `scipy`, `soundfile` (ten sam DawDreamer jest też w `python-dzwiek`, razem z librosa i pyloudnorm) |
| Surge XT | `/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/lib/vst3/Surge XT.vst3` (spacja w nazwie) |
| patche Surge | `…/surge-xt/program/share/surge-xt/patches_factory/<kategoria>/*.fxp`: Basses, Brass, Chords, FX, Keys, Leads, Pads, Percussion, Plucks, Polysynths, Sequences, Winds i inne |
| koszt | wczytanie Surge 0,1–0,2 s, patch 0,3–0,45 s; dżingiel 5 s z dwoma Surge, kompresorem i pogłosem — ok. 1,5 s procesu |

Surge XT przy starcie zakłada katalog `~/.Surge XT`; przy zamkniętym `~` wypisuje
`Surge Error [Unable to set up User Directory.]` i działa dalej. Uruchamiaj z własnym `HOME`
(`HOME="$TMPDIR/surge-home"`), żeby komunikat nie zaśmiecał wyjścia.

## Kiedy co innego

| Zadanie | Program |
|---|---|
| render MIDI bankiem SF2 (General MIDI) | `fluidsynth` |
| instrumenty akustyczne SFZ (fortepian, orkiestra) | `sfizz_render` |
| efekty na gotowym pliku, mastering, pomiar LUFS | `python-dzwiek`, `airwindows`, `ffmpeg-normalize` |
| jeden efekt LV2 na pliku | `lv2apply` |
| DSP w Fauście kompilowany do programu | `faust` |
| muzyka z opisu słownego | `acestep-ace-synth`, `python-stable-audio` |

## Co działa, a czego nie używać (0.9.0)

| Procesor | Stan | Zamiast |
|---|---|---|
| `make_plugin_processor` (Surge XT) | działa, 2855 parametrów | — |
| `make_faust_processor` | działa (sinus `*0.3` → szczyt dokładnie 0,300; zita_rev1, freeverb, echo) | — |
| `make_compressor_processor(nazwa, próg, stosunek, atak, zwolnienie)` | działa | — |
| `make_filter_processor(nazwa, tryb, freq, q, gain)` | `low`, `high`, `band`, `notch`, `low_shelf`, `high_shelf`; inny tryb → ostrzeżenie i cisza | — |
| `make_add_processor(nazwa, [wzmocnienia])` | sumuje, nie uśrednia | — |
| `make_reverb_processor` | zawsze cisza | Faust `re.zita_rev1_stereo` |
| `make_delay_processor` | brak echa | Faust `ef.echo` |
| `make_oscillator_processor` | kumuluje amplitudę (szczyt 2,99 zamiast 1 przy bloku 512) | Faust `os.osc` |
| `PluginProcessor.load_preset(.fxp Surge)` | zwraca `False`, brzmienie bez zmian | `scripts/surge_patch.py` |

Brak wyjątku nie znaczy, że procesor działa: po każdym nowym procesorze zmierz szczyt i RMS wyniku,
a przy efektach przestrzennych energię po końcu sygnału. Parametr `gain` półek filtra jest liniowy
(0,25 ≈ −12 dB).

## Przepisy

### Faust: sinus i wbudowany pogłos, który milczy

```bash przepis
cat > faust.py <<'KONIEC'
import numpy as np, dawdreamer as daw
DSP = 'import("stdfaust.lib"); process = os.osc(440) * 0.3 <: _,_;'
e = daw.RenderEngine(48000, 512)
f = e.make_faust_processor('f'); f.set_dsp_string(DSP)
e.load_graph([(f, [])]); e.render(1.0)
a = e.get_audio(); print('ksztalt', a.shape, 'szczyt %.3f' % np.abs(a).max())
e2 = daw.RenderEngine(48000, 512)
g = e2.make_faust_processor('g'); g.set_dsp_string(DSP)
r = e2.make_reverb_processor('r')
e2.load_graph([(g, []), (r, ['g'])]); e2.render(1.0)
print('poglos-wbudowany szczyt %.3f' % np.abs(e2.get_audio()).max())
KONIEC
python-dawdreamer faust.py
# oczekiwane: ksztalt (2, 48000) szczyt 0.300
# oczekiwane: poglos-wbudowany szczyt 0.000
```

Procesory Fausta twórz przed pierwszym `e.render()`; później `make_faust_processor` kończy się
`ERROR : undefined symbol : process`. `compile()` zwraca `False` przy błędzie składni Fausta.

### Surge XT: akord z nut w kodzie

```bash przepis
mkdir -p surge-home
cat > akord.py <<'KONIEC'
import numpy as np, soundfile as sf, dawdreamer as daw
e = daw.RenderEngine(48000, 256)
s = e.make_plugin_processor('surge', '/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/lib/vst3/Surge XT.vst3')
for n in (60, 64, 67):
    s.add_midi_note(n, 100, 0.0, 1.0)
e.load_graph([(s, [])]); e.render(2.0)
a = e.get_audio()
sf.write('akord.wav', (a / np.abs(a).max() * 0.7).T, 48000, subtype='FLOAT')
print('ksztalt', a.shape, 'glosny', np.abs(a).max() > 0.05)
KONIEC
HOME="$PWD/surge-home" python-dawdreamer akord.py 2>/dev/null
# oczekiwane: ksztalt (2, 96000) glosny True
```

`add_midi_note(nuta, siła 0–127, start [s], długość [s])`; render dłuższy niż nuty zostawia miejsce na
wybrzmienie. Zapisuj w float z zapasem — poziom dostawy ustawia mastering.

### Fabryczny patch Surge XT

```bash przepis
mkdir -p surge-home
cat > patch.py <<'KONIEC'
import os, sys, numpy as np, dawdreamer as daw
sys.path.insert(0, os.environ['SKILL_DIR'] + '/scripts')
from surge_patch import wczytaj_patch, PATCHE, SURGE
e = daw.RenderEngine(48000, 256)
s = e.make_plugin_processor('surge', SURGE)
wczytaj_patch(s, PATCHE + 'Pads/Pad 1.fxp', e)
s.add_midi_note(60, 90, 0.0, 1.0)
e.load_graph([(s, [])]); e.render(1.5)
a = e.get_audio(); print('pad', 'gra' if np.sqrt((a ** 2).mean()) > 0.005 else 'cisza')
KONIEC
HOME="$PWD/surge-home" python-dawdreamer patch.py 2>/dev/null
# oczekiwane: pad gra
```

`load_preset` nie czyta plików `.fxp` Surge. `wczytaj_patch` podmienia surowy blok patcha `sub3…` w stanie
VST3 (XML JUCE, pole `<IComponent>`) i wczytuje stan przez `load_state`. Pierwszy render po zmianie patcha jest
ciszą, dlatego funkcja robi pusty render rozgrzewający i czyści nuty — nuty dodawaj po wczytaniu.
Dobór: sygnał interfejsu → Plucks, Keys; tło → Pads; motyw dżingla → Keys, Leads, Brass; bas → Basses.

### Gotowy dżingiel i warianty

```bash przepis
mkdir -p surge-home
HOME="$PWD/surge-home" python-dawdreamer "$SKILL_DIR/scripts/jingiel.py" dzingiel.wav 2>/dev/null
HOME="$PWD/surge-home" python-dawdreamer "$SKILL_DIR/scripts/jingiel.py" wariant.wav 'Plucks/80s Gliss.fxp' 'Brass/Brassy.fxp' 2>/dev/null
echo "dlugosc=$(soxi -D dzingiel.wav) kanaly=$(soxi -c wariant.wav)"
# oczekiwane: 5.00 s, szczyt
# oczekiwane: dlugosc=5.000000 kanaly=2
```

Skrypt: melodia C-E-G-C (120 BPM) na pierwszym patchu, akord Cmaj7 na drugim, suma 0,8/0,5, kompresor
−18 dB 3:1, pogłos zita z Fausta, render 5 s (2 s na ogon), zapis float z zapasem. Pomiar 02.10.2026:
−12,8 LUFS, −3,1 dBTP, ogon zmieszczony (koniec pliku −64 dBFS). Dwa uruchomienia różnią się bajtowo
(stan losowy Surge), więc zatwierdzony wariant zachowaj jako plik. Klientowi pokaż 2–3 warianty po
wyrównaniu głośności, nie 20.

## Plik MIDI zamiast nut w kodzie

```python
s.load_midi('melodia.mid', clear_previous=True, beats=False, all_events=True)
print(s.n_midi_events)        # gama 5 nut: 15 zdarzeń (włącz, wyłącz i meta)
```

`beats=False` oznacza czasy w sekundach według tempa zapisanego w pliku. Gama C-D-E-F-G z `pretty_midi`
zagrana patchem Keys/Dirt dała w widmie 260, 295, 330, 350, 390 Hz (oczekiwane 262, 294, 330, 349, 392).

## Kontrola i dostawa

```python
a = e.get_audio()
print('szczyt', np.abs(a).max(), 'RMS', np.sqrt((a ** 2).mean()))   # 0 = cichy błąd procesora
print('ogon', np.abs(a[:, -int(0.3 * 48000):]).max())                # > 0,01 = ogon ucięty, wydłuż render
```

Potem mastering i pomiar w `python-dzwiek` (cel −14 LUFS web, −16 podcast, sufit −1 dBTP), format docelowy
`ffmpeg -c:a libopus -b:a 96k` albo MP3. Pogłos Pad 1 jest bardzo szeroki (korelacja kanałów ≈ 0) — dźwięk
na głośnik telefonu sprawdź po sumie mono (`ffmpeg -ac 1`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cisza po dodaniu pogłosu | `make_reverb_processor` | Faust zita |
| szczyt 3 albo 30 przy oscylatorze | oscylator kumuluje | Faust `os.osc` |
| `Unrecognized filter mode` i cisza | zła nazwa trybu | sześć trybów z tabeli |
| patch się nie zmienia | `.fxp` Surge to nie preset VST2 | `scripts/surge_patch.py` |
| węzeł grafu bez sygnału | zależności po nazwie procesora, literówka | nazwy jak przy tworzeniu |
| trzaski w pliku 16 bit | szczyt > 1 | zapis float albo normalizacja przed zapisem |
| `TypeError` z sygnaturą | zła kolejność argumentów | `help(daw.RenderEngine.make_…)` |

## Pliki paczki

- `scripts/surge_patch.py` — `wczytaj_patch(procesor, plik_fxp, silnik)` oraz stałe `PATCHE` i `SURGE`; importuj, gdy potrzebujesz konkretnego brzmienia Surge XT.
- `scripts/jingiel.py` — gotowy dżingiel 5 s: `jingiel.py WYJŚCIE.wav [patch_melodii] [patch_akordów]`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-dawdreamer` · danaco-id-0519 · plik `SKILL.md`
