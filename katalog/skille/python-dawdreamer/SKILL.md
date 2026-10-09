---
name: python-dawdreamer
description: "DawDreamer 0.9.0 — render dźwięku bez okna sterowany z Pythona jak DAW w kodzie: syntezator Surge XT (VST3, 3008 fabrycznych patchy .fxp ładowanych przez references/surge_patch.py), nuty MIDI z kodu albo pliku .mid, procesory Faust (pogłos zita, echo, własny DSP), kompresor, filtry, miks; wynik numpy/WAV, renderuje setki razy szybciej niż czas rzeczywisty. Gotowy przepis dżingla (references/jingiel.py). Opisane pułapki: wbudowany pogłos i delay dają ciszę, oscylator kumuluje amplitudę, load_preset nie czyta patchy Surge, pierwszy render po zmianie patcha jest cichy, Faust po render() nie kompiluje się, Surge chce pisać do zamkniętego ~. Sięgaj przy „dżingiel/sygnał dźwiękowy z kodu”, „wyrenderuj MIDI syntezatorem”, „brzmienie Surge XT”, „wiele wariantów jednego dźwięku”. Render bankiem SF2/SFZ → fluidsynth/sfizz; efekty na gotowym pliku → airwindows; mastering i pomiar → python-dzwiek."
---

# python-dawdreamer — DAW w kodzie: Surge XT, MIDI, Faust

DawDreamer buduje **graf procesorów** (instrumenty VST3, Faust, efekty, sumowanie), podaje do nich
nuty MIDI i renderuje wynik do tablicy numpy offline, deterministycznie. To narzędzie do produkcji
wsadowej krótkich dźwięków: dżingle, sygnały interfejsu, akcenty do wideo, warianty jednego motywu.

Wszystkie wyniki sprawdzono 01.10.2026 na danaco-nexus (CPU).

## 1. Polecenie, ścieżki, środowisko

| Element | Wartość |
|---|---|
| Polecenie | `python-dawdreamer` → `/danaco-nexus/danaco-programs/dzwiek/dawdreamer/srodowisko/bin/python` (tylko `dawdreamer`, `numpy`, `scipy`, `soundfile`) |
| To samo + analiza | `python-dzwiek` też ma `dawdreamer` 0.9.0 (oraz librosa, pyloudnorm, pedalboard) — wygodne, gdy w jednym skrypcie renderujesz i mierzysz |
| Surge XT | `/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/lib/vst3/Surge XT.vst3` (spacja w nazwie) |
| Patche Surge | `…/surge-xt/program/share/surge-xt/patches_factory/<kategoria>/*.fxp`: 3008 plików, m.in. Basses 59, Keys 16, Pads 65, Leads 131, Plucks 111, Brass 11, Percussion 9, FX 26 |
| Skrypty | `references/surge_patch.py` (wczytanie patcha), `references/jingiel.py` (gotowy dżingiel) |

**Surge XT przy starcie zakłada katalog użytkownika `~/.Surge XT`**; przy zamkniętym `~` wypisuje
`Surge Error [Unable to set up User Directory.]` (działa dalej). Uruchamiaj z własnym HOME:

```bash
mkdir -p "$TMPDIR/surge-home"
HOME="$TMPDIR/surge-home" python-dawdreamer skrypt.py
```

Koszty: wczytanie Surge XT 0,1–0,2 s, patch 0,3–0,45 s (z rozgrzewką), render 5 s dżingla z dwoma
instancjami Surge, kompresorem i pogłosem — ok. 1,5 s całego procesu.

## 2. Co działa, a czego nie używać (sprawdzone w 0.9.0)

| Procesor | Stan | Zamiast |
|---|---|---|
| `make_plugin_processor` (Surge XT VST3) | działa, pełne 2855 parametrów | — |
| `make_faust_processor` | działa (sinus `*0.3` → szczyt dokładnie 0,300; zita_rev1, freeverb, echo) | — |
| `make_compressor_processor(name, threshold, ratio, attack, release)` | działa | — |
| `make_filter_processor(name, mode, freq, q, gain)` | działa dla trybów `low`, `high`, `band`, `notch`, `low_shelf`, `high_shelf`; inne nazwy → ostrzeżenie i **cisza** | — |
| `make_add_processor(name, [wzmocnienia])` | sumuje (nie uśrednia) | — |
| `make_reverb_processor` | **zawsze cisza** (także z domyślnymi parametrami) | Faust `re.zita_rev1_stereo` (przepis 4) |
| `make_delay_processor` | **brak echa** (ogon po sygnale = 0) | Faust `ef.echo` |
| `make_oscillator_processor` | **kumuluje amplitudę**: blok 512 → szczyt 2,99 zamiast 1, blok 1 → 31,9 | Faust `os.osc` |
| `make_panner_processor('linear', -0,8)` | działa, ale **−0,8 ściszył lewy** kanał (RMS L 0,087, P 0,26) | sprawdzaj RMS kanałów albo skaluj kanały w numpy |
| `PluginProcessor.load_preset(.fxp Surge)` | zwraca `False`, brzmienie bez zmian | `surge_patch.wczytaj_patch` (przepis 2) |

Wniosek ogólny: **brak wyjątku nie znaczy, że procesor działa**. Po każdym nowym procesorze zmierz
szczyt i RMS wyniku (`np.abs(a).max()`), a przy efektach przestrzennych — energię po końcu sygnału.

Filtr w liczbach (szum biały, granica 1 kHz, stosunek energii 4–8 kHz do 0,1–0,5 kHz; bez filtra
+10,5 dB): `low` −19,6 dB, `high` +29,1, `band` +5,2, `notch` +11,1, `low_shelf` z `gain=0.25` +22,3,
`high_shelf` z `gain=0.25` −1,3. Parametr `gain` półek jest liniowy (0,25 ≈ −12 dB), nie w dB.

## 3. Przepisy

### Przepis 1. Szkielet: Surge XT, nuty, render, zapis

```python
import numpy as np, soundfile as sf, dawdreamer as daw
SR = 48000
e = daw.RenderEngine(SR, 256)
s = e.make_plugin_processor('surge', '/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/lib/vst3/Surge XT.vst3')
for n in (60, 64, 67):                       # akord C-dur
    s.add_midi_note(n, 100, 0.0, 1.0)         # nuta, siła 0–127, start [s], długość [s]
e.load_graph([(s, [])])
e.render(2.0)                                 # dłużej niż nuty: wybrzmienie
a = e.get_audio()                             # (2, próbki), float32
sf.write('akord.wav', (a / np.abs(a).max() * 0.7).T, SR, subtype='FLOAT')
```

Wynik: domyślny patch Surge, szczyt ok. 0,66, środek widma ok. 4,2 kHz. Zapisuj w float i z zapasem —
poziom dostawy ustawia mastering (przepis 7).

### Przepis 2. Fabryczny patch Surge XT

```python
import sys; sys.path.insert(0, '/danaco-nexus/danaco-programs/katalog/skille/python-dawdreamer/references')
from surge_patch import wczytaj_patch, PATCHE, SURGE
s = e.make_plugin_processor('surge', SURGE)
wczytaj_patch(s, PATCHE + 'Pads/Pad 1.fxp', e)     # e = RenderEngine: pusty render rozgrzewający
s.add_midi_note(60, 90, 0.0, 2.0)                    # nuty dodawaj PO wczytaniu patcha
```

Jak to działa: stan wtyczki VST3 to XML JUCE, którego pole `<IComponent>` (kodowanie JUCE) zawiera
surowy blok patcha Surge `sub3…`; plik `.fxp` ma ten sam blok po 60-bajtowym nagłówku `CcnK`.
Skrypt podmienia blok, poprawia nagłówek `VC2!` (długość XML bez bajtu zerowego) i woła `load_state`.

Sprawdzone na akordzie C-E-G (środek widma / RMS): domyślny 4228 Hz / 0,124; Keys/Dirt 1397 / 0,132;
Pads/Pad 1 1523 / 0,053; Basses/Rubber Bass 1203 / 0,176; Plucks/80s Gliss 3202 / 0,047;
Brass/Brassy 2658 / 0,109 — każdy patch daje inne brzmienie.

Pułapka: **pierwszy render po zmianie patcha jest ciszą** (Surge podmienia patch w trakcie
przetwarzania). `wczytaj_patch(…, silnik)` robi pusty render 0,25 s i czyści nuty — dlatego nuty
dodawaj po wczytaniu.

Dobór patcha do zadania: sygnał interfejsu, powiadomienie → Plucks, Keys (krótki atak, szybkie
wygaszenie); tło, „przestrzeń” → Pads; motyw dżingla → Keys, Leads, Brass; bas pod rytm → Basses.
Szukaj po nazwie: `ls "$PATCHE"/Plucks | head`.

### Przepis 3. Plik MIDI zamiast nut w kodzie

```python
s.load_midi('melodia.mid', clear_previous=True, beats=False, all_events=True)
print(s.n_midi_events)        # gama 5 nut: 15 zdarzeń (włącz/wyłącz + meta)
```

Sprawdzone: gama C-D-E-F-G z `pretty_midi` (python-dzwiek) zagrana przez Keys/Dirt — wysokości
w widmie 260, 295, 330, 350, 390 Hz (oczekiwane 262, 294, 330, 349, 392). `beats=False` = czasy
w sekundach według tempa zapisanego w pliku.

### Przepis 4. Efekty z Fausta (pogłos, echo, własny DSP)

```python
# Procesory Fausta twórz PRZED pierwszym e.render() — później make_faust_processor
# rzuca „ERROR : undefined symbol : process”.
pog = e.make_faust_processor('pog')
pog.set_dsp_string('import("stdfaust.lib"); process = _,_ <: (_,_), '
                   '(re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000) : *(0.25),*(0.25)) :> _,_;')
assert pog.compile()          # False/wyjątek = błąd składni Fausta
e.load_graph([(s, []), (pog, ['surge'])])
```

Zmierzone na tonie 0,5 s: zita (suchy 0,8 + mokry 0,2) — ogon po końcu tonu 0,027; freeverb —
ogon 1,10 (głośny, trzeba ściszyć mokry tor); `ef.echo(1, 0.25, 0.4)` — echa co 250 ms.
Parametry zita: opóźnienie wstępne [ms], podział niskich [Hz], tłumienie wysokich [Hz], czas
pogłosu niskich i średnich [s] (RT60), częstotliwość. Dla lektora/dżingla 1,5–2,5 s, udział mokrego
0,15–0,3; dłuższy i głośniejszy pogłos rozmywa rytm.

### Przepis 5. Gotowy dżingiel

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/python-dawdreamer/references
HOME="$TMPDIR/surge-home" python-dawdreamer $R/jingiel.py dzingiel.wav                       # Keys/Dirt + Pads/Pad 1
HOME="$TMPDIR/surge-home" python-dawdreamer $R/jingiel.py dz2.wav 'Plucks/80s Gliss.fxp' 'Brass/Brassy.fxp'
python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references/mastering.py dzingiel.wav dzingiel_m.wav -14 -1
```

Skrypt: melodia C-E-G-C (120 BPM) na pierwszym patchu, akord Cmaj7 na drugim, sumowanie 0,8/0,5,
kompresor −18 dB 3:1, pogłos zita z Fausta, render 5 s (z 2 s na ogon), zapis float z zapasem.
Drobne losowe odchyłki siły i startu (stałe ziarno) usuwają „maszynowość”.

Zmierzone: 1,7 s procesu; wynik −12,8 LUFS, true peak −3,1 dBTP; koniec pliku −64 dBFS (ogon się
zmieścił); po masteringu do −14 LUFS: Audiobox PQ 8,20, CU 7,87 (wariant Plucks/Brass bez
masteringu: PQ 7,80). Korelacja kanałów ≈ 0 — patch Pad 1 i pogłos są bardzo szerokie; jeśli
dżingiel ma grać w głośniku telefonu (mono), sprawdź sumę mono (`ffmpeg -ac 1`) odsłuchem
i głośnością, w razie potrzeby zwęź pogłos lub weź mniej szeroki patch.

Powtarzalność: dwa kolejne uruchomienia dają pliki różniące się bajtowo (wewnętrzny stan losowy
Surge), więc wariant zatwierdzony przez klienta zachowaj jako plik, nie tylko jako skrypt.

### Przepis 6. Seria wariantów (A/B dla klienta)

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/python-dawdreamer/references
i=0
while IFS='|' read -r melodia akordy; do
  HOME="$TMPDIR/surge-home" python-dawdreamer $R/jingiel.py "w$i.wav" "$melodia" "$akordy"; i=$((i+1))
done <<'EOF2'
Keys/Dirt.fxp|Pads/Pad 1.fxp
Plucks/80s Gliss.fxp|Brass/Brassy.fxp
EOF2
```

Potem: mastering wszystkich do tego samego celu, ocena `ocena_aes.py` (skill `python-dzwiek`)
i odsłuch przy wyrównanej głośności. Klientowi pokaż 2–3 najlepsze, nie 20.

### Przepis 7. Kontrola i dostawa

```python
a = e.get_audio()
print('szczyt', np.abs(a).max(), 'RMS', np.sqrt((a**2).mean()))     # 0 = cichy błąd procesora
print('ogon', np.abs(a[:, -int(0.3*SR):]).max())                      # > 0,01 = ogon ucięty, wydłuż render
```

Następnie `raport_audio.py` i `mastering.py` ze skilla `python-dzwiek` (cel −14 LUFS web,
−16 podcast, sufit −1 dBTP), format docelowy (`ffmpeg -c:a libopus -b:a 96k`, MP3 `-q:a 2`).

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cały wynik ciszą po dodaniu pogłosu | `make_reverb_processor` w 0.9.0 | Faust zita (przepis 4) |
| brak echa | `make_delay_processor` | Faust `ef.echo` |
| szczyt 3 albo 30 przy jednym oscylatorze | oscylator kumuluje | Faust `os.osc` |
| `Warning: Unrecognized filter mode` i cisza | zła nazwa trybu | `low`, `high`, `band`, `notch`, `low_shelf`, `high_shelf` |
| patch się nie zmienia, `load_preset` → False | `.fxp` Surge to nie VST2 | `wczytaj_patch` |
| pierwszy render po patchu cichy | patch podmieniany w trakcie | rozgrzewka (jest w `wczytaj_patch`) |
| `ERROR : undefined symbol : process` przy `make_faust_processor` | tworzenie Fausta po `render()` | twórz Fausta na początku |
| `Surge Error [Unable to set up User Directory.]` | zamknięty `~` | `HOME="$TMPDIR/surge-home"` |
| `TypeError` z sygnaturą w komunikacie | zła kolejność argumentów | komunikat podaje poprawną sygnaturę; `help(daw.RenderEngine.make_…)` |
| węzeł grafu nie dostaje sygnału | zależności po **nazwie** procesora, literówka | nazwy tekstowe jak przy tworzeniu |
| trzaski w pliku 16 bit | szczyt > 1 | zapis float albo normalizacja przed zapisem |

## 5. Łączenie z innymi programami

- MIDI z kodu: `pretty_midi`/`mido`/`music21` w `python-dzwiek` → przepis 3.
- Brzmienia akustyczne (fortepian, orkiestra) → `sfizz_render`; General MIDI → `fluidsynth`.
- Barwa i głośność gotowego pliku → `airwindows`, `ffmpeg-normalize`; pomiar i mastering →
  `python-dzwiek`.
- Dźwięk do filmu: `ffmpeg -i film.mp4 -i dzingiel_m.wav -map 0:v -map 1:a -c:v copy -shortest`.
- Ręczny dobór brzmienia przez człowieka: `carla` z oknem; patch zapisany w Surge (`.fxp`) wczytasz
  przepisem 2.

## 6. Licencje

DawDreamer GPL-3.0; Surge XT GPL-3.0 (patche fabryczne dystrybuowane z programem); kompilator Faust
GPL, biblioteki Fausta głównie LGPL/MIT/STK. Wyrenderowany dźwięk nie jest objęty GPL — można go
dostarczać klientom; nie rozpowszechniaj samych wtyczek poza serwerem bez zachowania licencji.
