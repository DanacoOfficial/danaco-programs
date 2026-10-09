---
name: carla
description: "Carla 2.5.10 na serwerze bez ekranu i bez karty dźwiękowej — host wtyczek audio LV2 (360 zainstalowanych, m.in. Calf), LADSPA, DSSI, VST2/VST3 i SF2/SFZ: przegląd i dobór wtyczek (lv2ls, lv2info), sterowanie Carlą z Pythona przez carla_backend na serwerze JACK „dummy” (ładowanie wtyczek, odczyt i ustawianie parametrów, zapis projektu .carxp dla człowieka), przetwarzanie plików łańcuchem wtyczek offline (lv2apply), carla --no-gui z projektem oraz okno na prywatnym Xvfb. Użyj, gdy pada „przepuść nagranie przez wtyczkę LV2”, „łańcuch efektów jak w DAW”, „jakie parametry ma ta wtyczka”, „przygotuj projekt Carla”, „kompresor/korektor/exciter Calf na pliku”, „host VST na Linuksie”. Proste efekty (fade, normalizacja, korektor) szybciej: sox/ffmpeg; instrumenty z próbek: sfizz_render, fluidsynth."
license: Carla — GPL-2.0-or-later; wtyczki Calf — LGPL-2.1; każda wtyczka ma własną licencję (sprawdź przed dystrybucją presetów i renderów komercyjnych).
---

# Carla — host wtyczek audio bez okna

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Carla to host wtyczek audio: ładuje efekty i instrumenty (LV2, LADSPA, DSSI, VST2, VST3, SF2, SFZ) i łączy
je w łańcuch (tryb „rack”) albo dowolny graf (tryb „patchbay”). Ma okno, ale także silnik sterowany
z Pythona (`carla_backend`), tryb bez okna (`--no-gui`) i wersje dla pojedynczej wtyczki (`carla-single`).

Na tym serwerze trzy fakty zmieniają sposób pracy:

1. **Brak karty dźwiękowej i serwera JACK.** Silnik Carli wymaga sterownika dźwięku; jedyna droga bez
   sprzętu to **JACK z backendem `dummy`** (zegar programowy, bez urządzenia) — uruchamiasz go sam,
   na czas zadania (przepis 3).
2. **Carla jest pakietem systemowym** (`/usr/bin/carla`, biblioteki `/usr/lib/carla`, kod Pythona
   `/usr/share/carla`). Nakładka `/danaco-nexus/danaco-programs/bin/carla` uruchamia ją systemowym Pythonem
   (`/usr/bin/python3` ma PyQt5); Python z `PATH` to interpreter z uv bez PyQt5 — bez nakładki
   `ModuleNotFoundError`.
3. **Carla nie renderuje plików offline.** Do przetworzenia pliku łańcuchem wtyczek służy `lv2apply`
   (przepis 5) — Carla przydaje się do odkrywania wtyczek i parametrów, przygotowania projektu
   `.carxp` dla człowieka i pracy z instrumentami w czasie rzeczywistym na JACK.

Kiedy sięgać:
- dobór wtyczki LV2 do zadania i odczyt jej parametrów (zakresy, wartości domyślne);
- przygotowanie projektu `.carxp` z łańcuchem i ustawieniami, który człowiek otworzy w Carli u siebie;
- uruchomienie łańcucha efektów albo instrumentu na JACK `dummy` (testy, automatyzacja);
- okno Carli dla człowieka na zdalnym pulpicie.

Kiedy NIE — i czym:

| Zadanie | Program | Dlaczego |
|---|---|---|
| Plik audio przez jedną lub kilka wtyczek LV2 | `lv2apply` (skill `lv2apply`) | offline, bez JACK, w ułamku sekundy |
| Fade, przycięcie, normalizacja, korektor, kompresor | `sox`, `ffmpeg` (skill `audacity` — przepisy) | prostsze, bez wtyczek |
| Instrument z próbek SFZ | `sfizz_render` (skill `sfizz`) | render MIDI → WAV offline |
| Instrument SoundFont (SF2) | `fluidsynth` (skill `fluidsynth`) | render offline |
| Syntezator ZynAddSubFX | `zynaddsubfx` (skill `zynaddsubfx`) | |
| Efekty Airwindows | `airwindows` (skill `airwindows`) | 524 efekty na plikach |
| Produkcja w Pythonie (VST3, pętle, analiza) | `python-dzwiek` (pedalboard), `python-dawdreamer` | render offline z kodu |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/carla` (systemowy Python + `/usr/share/carla/carla`) |
| Warianty | `carla-single` (dowiązanie do `/usr/bin/carla-single`), `/usr/bin/carla-rack`, `carla-patchbay`, `carla-settings`, `carla-control` |
| Biblioteki | `/usr/lib/carla/` — `libcarla_standalone2.so` (API), mosty `carla-bridge-*`, `carla-discovery-native` |
| Kod Pythona (API) | `/usr/share/carla/carla_backend.py` (klasa `CarlaHostDLL`), `carla_utils.py` |
| Wtyczki LV2 | `/usr/lib/x86_64-linux-gnu/lv2/` (np. `calf.lv2`), `/usr/lib/lv2` — 360 wtyczek (`lv2ls | wc -l`) |
| Narzędzia LV2 | `lv2ls`, `lv2info`, `jalv` (host jednej wtyczki), `lv2apply` (offline) |
| JACK | `/usr/bin/jackd` (bez `jack_rec`, `jack_capture`, `jack_lsp`) |

Wersja: `carla --version` → „Using Carla version 2.5.10” (+ wersje Pythona i PyQt).

## 3. Pliki tymczasowe i cache

- Projekty `.carxp`, pliki audio i skrypty — w katalogu projektu albo w `$TMPDIR`.
- Ustawienia Carli: `~/.config/falkTX/` (dom ma zapisywalne `~/.config`). Przy problemach z oknem —
  start z czystymi ustawieniami: przenieś ten katalog do kosza `rm -r ~/.config/falkTX`.
- Serwer JACK `dummy` uruchamiaj z własną nazwą (`jackd -n <nazwa>`), żeby nie zderzyć się z innym
  procesem; po pracy `kill`.

## 4. Przegląd poleceń

```bash
carla --version                         # Using Carla version 2.5.10
carla --help                            # -n/--no-gui, --gdb, --cnprefix
QT_QPA_PLATFORM=offscreen carla --version
lv2ls | wc -l                           # 360 wtyczek LV2
lv2ls | grep -i calf                    # Calf: Compressor, Equalizer5/8/12/30Band, Deesser, Exciter, Reverb…
lv2info http://calf.sourceforge.net/plugins/Compressor | less   # porty, zakresy, presety, bundle
```

`lv2info` podaje dla każdego portu: symbol (używany w `lv2apply -c`), nazwę, zakres, wartość domyślną,
jednostkę. Ten sam opis z poziomu Carli daje przepis 4.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Dobór wtyczki

```bash
lv2ls | sed 's#.*/##' | sort | uniq -c | sort -rn | head      # rodziny po nazwie
lv2ls | grep -iE 'compress|limit|eq|deess|reverb|exciter|gate'
lv2info http://calf.sourceforge.net/plugins/Deesser | grep -E 'Symbol|Name|Minimum|Maximum|Default' | head -40
```

Typowe zastosowania Calf: `Compressor`, `Limiter`, `Gate` (dynamika), `Equalizer5Band…30Band` (korektor),
`Deesser` (sybilanty w mowie), `Exciter`, `BassEnhancer` (barwa), `Reverb`, `VintageDelay` (przestrzeń),
`Analyzer` (podgląd). Do prostych zadań bez wtyczek wystarczy `sox`.

### Przepis 2. Plik przez łańcuch wtyczek offline (`lv2apply`)

```bash
sox -n -r 48000 -c 2 we.wav synth 3 sine 220 vol 0.9                     # sygnał testowy
lv2apply -i we.wav -o wy1.wav -c threshold 0.05 -c ratio 6 http://calf.sourceforge.net/plugins/Compressor
lv2apply -i wy1.wav -o wy2.wav http://calf.sourceforge.net/plugins/Exciter
sox we.wav -n stat 2>&1 | grep 'RMS     amplitude'                        # 0.636
sox wy1.wav -n stat 2>&1 | grep 'RMS     amplitude'                       # 0.062 — kompresor zadziałał
```

Zmierzone: 3 s stereo przez kompresor — 0,06 s. Każde ogniwo łańcucha to osobne wywołanie
`lv2apply` z plikiem pośrednim. Parametry (`-c symbol wartość`) bierz z `lv2info` (pole Symbol), nie
z nazw wyświetlanych. Pułapka sprawdzona: `lv2apply` z `Calf Exciter` wypisał przy wyjściu
`corrupted size vs. prev_size` (błąd sterty przy zamykaniu wtyczki), choć plik wynikowy powstał —
po każdym wywołaniu sprawdzaj kod wyjścia i zawartość (`sox --i`, `stat`); przy kłopotliwej wtyczce
szukaj odpowiednika (inna rodzina LV2, Airwindows, `sox`).

### Przepis 3. Serwer JACK `dummy` (bez karty dźwiękowej)

```bash
export JACK_NO_AUDIO_RESERVATION=1
jackd -n carlatest -d dummy -r 48000 -p 1024 > jackd.log 2>&1 & JP=$!
sleep 2
export JACK_DEFAULT_SERVER=carlatest     # klienci (Carla, jalv, carla-single) połączą się z tym serwerem
# … praca …
kill $JP
```

Komunikaty `Cannot lock down … byte memory area` i `Cannot use real-time scheduling` są oczekiwane
(konto nie ma uprawnień czasu rzeczywistego) — serwer i tak działa. `-r` ustala częstotliwość próbkowania
całej sesji, `-p` rozmiar bufora (opóźnienie).

### Przepis 4. Carla z Pythona: wtyczka, parametry, projekt `.carxp`

Skrypt `host.py` (uruchamiany **systemowym** `/usr/bin/python3`, przy działającym JACK z przepisu 3):

```python
import sys
sys.path.insert(0, '/usr/share/carla')
from carla_backend import (CarlaHostDLL, ENGINE_OPTION_PATH_BINARIES, ENGINE_OPTION_PLUGIN_PATH,
    ENGINE_OPTION_PROCESS_MODE, ENGINE_PROCESS_MODE_CONTINUOUS_RACK,
    ENGINE_OPTION_TRANSPORT_MODE, ENGINE_TRANSPORT_MODE_INTERNAL, PLUGIN_LV2, BINARY_NATIVE)
h = CarlaHostDLL('/usr/lib/carla/libcarla_standalone2.so', False)
h.set_engine_option(ENGINE_OPTION_PATH_BINARIES, 0, '/usr/lib/carla')
h.set_engine_option(ENGINE_OPTION_PLUGIN_PATH, PLUGIN_LV2, '/usr/lib/x86_64-linux-gnu/lv2:/usr/lib/lv2')
h.set_engine_option(ENGINE_OPTION_PROCESS_MODE, ENGINE_PROCESS_MODE_CONTINUOUS_RACK, '')
h.set_engine_option(ENGINE_OPTION_TRANSPORT_MODE, ENGINE_TRANSPORT_MODE_INTERNAL, '')
assert h.engine_init('JACK', 'host-danaco'), h.get_last_error()
assert h.add_plugin(BINARY_NATIVE, PLUGIN_LV2, '', 'kompresor',
                    'http://calf.sourceforge.net/plugins/Compressor', 0, None, 0)
for i in range(h.get_parameter_count(0)):
    p, r = h.get_parameter_info(0, i), h.get_parameter_ranges(0, i)
    print(i, p['name'], p['unit'], r['def'], r['min'], r['max'])
h.set_parameter_value(0, 7, 4.0)          # Ratio 4:1
h.save_project('/sciezka/projekt/lancuch.carxp')
h.engine_close()
```

Wynik sprawdzony: `engine_init` → True; wtyczka załadowana; 16 parametrów (0 Bypass, 1 Input 0,016–64,
… 6 Threshold 0,001–1 domyślnie 0,125, 7 Ratio 1–20 domyślnie 2); po `set_parameter_value` wartość 4,0;
`save_project` zapisał `lancuch.carxp` (2,1 KB XML: `<CARLA-PROJECT VERSION='2.5'>`, `<Plugin>` z typem,
URI i wartościami parametrów). Kolejne wtyczki dodajesz kolejnymi `add_plugin` (indeksy 1, 2, …) — w trybie
rack łączą się szeregowo w kolejności dodania.

Pułapki:
- Sterownik `Dummy` nie istnieje w tej kompilacji (`get_engine_driver_name`: JACK, JACK with ALSA-MIDI,
  ALSA, PulseAudio) — `engine_init('Dummy')` kończy się „Invalid process mode”; użyj JACK `dummy`.
- Bez `ENGINE_OPTION_PLUGIN_PATH` wtyczki LV2 nie zostaną znalezione (`Failed to find the requested plugin`).
- `add_plugin` może zwrócić True z `get_last_error()` „Invalid or unsupported plugin type” — to
  komunikat pozostały po wyszukiwaniu; sprawdzaj `get_parameter_count`.
- Komunikat `Will use UI-Bridge for 'kompresor', binary: …carla-bridge-lv2-gtk2` dotyczy okna wtyczki —
  bez ekranu się nie otworzy, przetwarzanie działa.

### Przepis 5. Projekt bez okna (`--no-gui`)

```bash
export JACK_DEFAULT_SERVER=carlatest          # JACK z przepisu 3
carla --no-gui lancuch.carxp &                # ładuje wtyczki i ustawienia z projektu
```

Carla działa wtedy jako klient JACK z portami wejścia/wyjścia; bez narzędzi nagrywających JACK
(`jack_capture`, `jack_rec` — brak na serwerze) dźwięku z niej nie zapiszesz. Tryb przydaje się do
sprawdzenia, czy projekt się ładuje (wszystkie wtyczki dostępne), oraz do sterowania przez
`carla-control` (OSC).

### Przepis 6. Jedna wtyczka jako klient JACK (`carla-single`, `jalv`)

```bash
export JACK_DEFAULT_SERVER=carlatest
carla-single lv2 http://calf.sourceforge.net/plugins/Reverb &     # jedna wtyczka, bez rack
jalv -s http://calf.sourceforge.net/plugins/Reverb &               # lżejszy host z konsolą parametrów
```

Do pracy wsadowej na plikach — nie (przepis 2).

### Przepis 7. Okno dla człowieka

```bash
Xvfb :78 -screen 0 1600x1000x24 -nolisten tcp & XP=$!
DISPLAY=:78 carla lancuch.carxp & CP=$!
sleep 5; DISPLAY=:78 import -window root carla.png      # zrzut okna
kill $CP $XP
```

Pracę człowieka w oknie organizuje skill `pulpit-zdalny-x11` (własny Xvfb + VNC przez tunel).
Wspólny ekran `:99` nie jest dla agenta (konto agent nie ma dostępu do `ekran.xauth`).

### Przepis 8. Projekt `.carxp` do przekazania — co zawiera

Plik XML: `<EngineSettings>` (ForceStereo, PreferUiBridges, MaxParameters…), dla każdej wtyczki
`<Plugin>` z `<Info>` (Type, Name, URI/Binary/Label) i `<Data>` (Active, ControlChannel, `<Parameter>`
z indeksem, nazwą, symbolem i wartością). Można go wersjonować w git i porównywać `diff`; wartości
parametrów zmieniasz w API (przepis 4), nie ręcznie w XML (łatwo o niezgodność zakresów).
Odbiorca musi mieć te same wtyczki (te same URI LV2) — w notatce do projektu wypisz listę URI.

### Przepis 9. Łańcuch dla lektora (mowa) z Calf — praktyka

Kolejność: `Gate` (szum w pauzach) → `Equalizer5Band` (filtr górnoprzepustowy ok. 80 Hz, delikatne
podbicie 3 kHz) → `Deesser` (6–8 kHz) → `Compressor` (ratio 3–4, threshold zależny od poziomu) →
normalizacja głośności `ffmpeg loudnorm` (−16 LUFS) → `Limiter`/szczyt −1 dBTP. Offline: kolejne
`lv2apply` (przepis 2) z parametrami z `lv2info`; po każdym kroku `sox stat` i odsłuch fragmentu (MP3).
Dla porównania: ten sam efekt bez wtyczek daje łańcuch `ffmpeg` (skill `audacity`, przepisy 4–7).

### Przepis 10. Mapa wtyczek LV2 na serwerze (01.10.2026, `lv2ls`)

| Rodzina | Liczba | Co warto znać |
|---|---:|---|
| LSP (`http://lsp-plug.in/plugins/lv2/…`) | 194 | pełny zestaw studyjny: `compressor`, `limiter`, `gate`, `expander`, `dyna_processor`, wersje wielopasmowe `mb_*`, `para_equalizer`, `graph_equalizer`, `autogain`, `loud_comp`, `clipper`, `crossover`, `impulse_reverb`, `room_builder`, `spectrum_analyzer`, `ab_tester`, `matcher`, `referencer`, `latency_meter`, `sampler`; warianty `_mono`, `_stereo`, `_lr`, `_ms`, wersje `sc_*` z wejściem bocznym (sidechain) |
| x42 / gareus.org | 113 | mierniki (`meters`: EBU R128, True Peak, korelacja — 36), filtry MIDI (33), `zeroconvolv` (splot z odpowiedzią impulsową), `fil4` (korektor parametryczny), `dpl` (limiter szczytów), `fat1` (korekcja wysokości), `tuna` (stroik), `nodelay`, `phaserotate` |
| Calf | 49 | `Compressor`, `Limiter`, `Gate`, `Deesser`, `Equalizer5/8/12/30Band`, `Exciter`, `BassEnhancer`, `Reverb`, `VintageDelay`, `TapeSimulator`, `Analyzer` |
| Dragonfly | 3 | pogłosy `room`, `plate`, `early` |

Do pracy na plikach offline najprostsze są LSP (przewidywalne parametry) i Calf; mierniki x42 nie
zmieniają dźwięku (do pomiarów w czasie rzeczywistym — offline mierz `ffmpeg loudnorm`).

### Przepis 11. Preset wtyczki zastosowany offline

`lv2info <URI>` wypisuje presety wtyczki (Calf Reverb: DiscoVerb, Large Empty Hall, Room, Large
Occupied Hall…) i plik, w którym leżą (`presets-Reverb.ttl`). `lv2apply` nie ma opcji presetu, ale
wartości presetu da się zamienić na `-c` zapytaniem SPARQL (skill `rdflib`):

```bash
cp /usr/lib/x86_64-linux-gnu/lv2/calf.lv2/presets-Reverb.ttl .
ARGS=$(sparqlquery -f csv -q 'PREFIX lv2: <http://lv2plug.in/ns/lv2core#>
  PREFIX lv2p: <http://lv2plug.in/ns/ext/presets#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
  SELECT ?s ?v WHERE { ?p rdfs:label "Room" ; lv2:port ?x . ?x lv2:symbol ?s ; lv2p:value ?v }' \
  presets-Reverb.ttl 2>/dev/null | tail -n +2 | tr -d '\r' | awk -F, 'NF==2{printf "-c %s %s ", $1, $2}')
lv2apply -i we.wav -o room.wav $ARGS http://calf.sourceforge.net/plugins/Reverb
```

Sprawdzone: preset „Room” (decay_time 0,446, room_size 4, predelay 25, bass_cut 257,65 …) zastosowany,
kod 0, RMS sygnału 0,636 → 0,508. Pułapka: pusty ostatni wiersz CSV daje osierocone `-c` i błąd
`Missing argument for -c` — stąd filtr `NF==2`. W Carli (przepis 4) preset wczytasz przez
`h.get_program_count`/`h.set_program`, a w `jalv` podając URI presetu zamiast URI wtyczki.

### Przepis 12. Wsad: katalog plików przez wtyczkę, z kontrolą błędów

```bash
mkdir -p wy
for f in we/*.wav; do
  lv2apply -i "$f" -o "wy/$(basename "$f")" -c threshold 0.1 -c ratio 4 \
    http://calf.sourceforge.net/plugins/Compressor || echo "BŁĄD: $f" >> bledy.txt
done
```

Zmierzone: 3 pliki po 2 s stereo — 0,14 s łącznie. `lv2apply` czyta WAV/FLAC/AIFF (libsndfile) — MP3
najpierw zamień `ffmpeg -i x.mp3 x.wav`. Liczba kanałów pliku musi pasować do portów wtyczki: wtyczki
`_mono` na plikach stereo zgłoszą błąd — wybierz wariant `_stereo` albo rozdziel kanały (`sox x.wav l.wav remix 1`).

### Przepis 13. Porównanie przed/po — pomiar, nie wrażenie

```bash
for f in we.wav wy1.wav; do printf '%s: ' $f
  ffmpeg -hide_banner -i $f -af loudnorm=print_format=json -f null - 2>&1 | grep '"input_i"'; done
# we.wav:  "input_i" : "-1.85"     (sinus testowy bardzo głośny)
# wy1.wav: "input_i" : "-22.14"    (kompresor z niskim progiem bez wzmocnienia wyjścia ściszył o ~20 LU)
```

Wniosek z pomiaru: po kompresji zawsze wyrównaj głośność (parametr wyjściowy wtyczki, `makeup`, albo
`ffmpeg loudnorm` na końcu łańcucha), inaczej porównanie „na ucho” faworyzuje głośniejszą wersję.
Widmo przed/po: `sox plik.wav -n spectrogram -o widmo.png` i zestawienie obrazów `magick a.png b.png +append`.

## 6. Integracja z innymi programami serwera

- `lv2apply`, `lv2ls`, `lv2info`, `jalv` — praca z LV2 bez Carli; skill `lv2apply`.
- `sox`, `ffmpeg`, `ffmpeg-normalize` — pomiar, głośność, konwersja przed i po wtyczkach.
- `sfizz_render`, `fluidsynth`, `zynaddsubfx` — instrumenty (render MIDI offline).
- `python-dzwiek` (pedalboard: VST3/LV2? — VST3 i własne efekty w Pythonie), `python-dawdreamer` — render
  łańcuchów z kodu, gdy potrzebna automatyzacja parametrów w czasie.
- `airwindows` — alternatywne efekty offline.
- `audiowaveform` — obraz fali przed/po.

## 7. Wydajność

- `lv2apply`: dziesiątki razy szybciej niż czas rzeczywisty (3 s nagrania w 0,06 s).
- JACK `dummy` + Carla przetwarzają w czasie rzeczywistym (zegar programowy) — nie przyspieszysz
  przetwarzania, dlatego do plików używa się trybów offline.
- Mosty UI (`carla-bridge-lv2-gtk2`) startują procesy okien — bez ekranu są bezużyteczne i tylko
  zajmują pamięć; w API ustaw `ENGINE_OPTION_PREFER_UI_BRIDGES` na 0, gdy ładujesz wiele wtyczek.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: PyQt5` | uruchomienie Carli Pythonem z PATH | nakładka `carla` albo `/usr/bin/python3` |
| `engine_init`: Invalid process mode / brak sterownika | brak JACK, sterownik Dummy nieobecny | JACK `dummy` (przepis 3) + opcje z przepisu 4 |
| `Failed to find the requested plugin` | brak ścieżki LV2 w silniku | `ENGINE_OPTION_PLUGIN_PATH` |
| `Cannot use real-time scheduling` | konto bez RT | ignoruj (JACK działa) |
| `--no-gui` nic nie zapisuje | brak narzędzia nagrywającego JACK | pliki: `lv2apply` offline |
| `corrupted size vs. prev_size` po `lv2apply` | błąd wtyczki przy zamykaniu | sprawdź plik wynikowy; inna wtyczka |
| Okno się nie otwiera | brak `DISPLAY` | prywatny Xvfb (przepis 7) |
| VST2/VST3 z Windows nie działa | brak mostu Wine dla wtyczek | szukaj wersji LV2/Linux |
| „LRDF Support not available” | brak opisów RDF LADSPA | nieszkodliwe |
| `lv2apply` odrzuca plik stereo | wtyczka w wariancie `_mono` | wariant `_stereo` albo rozdzielenie kanałów `sox … remix 1` |
| `lv2apply` nie czyta MP3/M4A | libsndfile bez tych formatów | `ffmpeg -i x.mp3 x.wav` przed łańcuchem |
| Po kompresji wynik dużo cichszy | brak wzmocnienia wyjściowego (makeup) | parametr makeup wtyczki albo `loudnorm` na końcu (przepis 13) |
| `Missing argument for -c` | puste `-c` z automatycznie budowanych argumentów | filtruj puste wiersze (przepis 11) |

## 9. Checklista

- [ ] Czy zadanie da się zrobić `sox`/`ffmpeg`/`lv2apply` offline? Jeśli tak — bez Carli.
- [ ] Wtyczka dobrana przez `lv2ls`/`lv2info`, parametry po symbolach.
- [ ] JACK `dummy` uruchomiony z własną nazwą i zatrzymany po pracy.
- [ ] Wynik zmierzony (`sox stat`, `loudnorm print_format=json`) i odsłuchany (MP3).
- [ ] Projekt `.carxp` z listą URI wtyczek dla odbiorcy.
- [ ] Format i liczba kanałów pliku zgodne z wariantem wtyczki (`_mono`/`_stereo`), MP3 zamienione na WAV.
- [ ] Po łańcuchu dynamiki wyrównana głośność i porównanie przed/po pomiarem LUFS.

## 10. Ścieżka nauki

Zasada nadrzędna: plik → offline (`lv2apply`, `sox`, `ffmpeg`); czas rzeczywisty i okno → Carla.

1. Przepis 1–2 (dobór wtyczki, `lv2apply` offline) — 90% zadań.
2. Przepis 3–4 (JACK dummy, API Carli) — parametry i projekt.
3. Przepis 9 — łańcuch dla mowy.
4. Przepisy 5–7 — tryby czasu rzeczywistego i okno dla człowieka.

## 11. Licencja

Carla — GPL-2.0-or-later. Wtyczki mają własne licencje (Calf — LGPL-2.1, inne GPL/MIT/zastrzeżone);
dźwięk przetworzony wtyczkami nie jest objęty licencją wtyczki, ale presety i projekty z cudzymi
wtyczkami dystrybuuj z ich listą.
