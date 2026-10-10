---
name: carla
description: "Carla 2.5.10 na serwerze bez ekranu i karty dźwiękowej: host wtyczek audio LV2 (m.in. Calf, LSP, x42), LADSPA, DSSI, VST2/VST3 i SF2/SFZ — łańcuch wtyczek w silniku sterowanym z Pythona (carla_backend) na serwerze JACK z backendem dummy, odczyt i ustawianie parametrów, zapis projektu .carxp dla człowieka, sprawdzenie projektu w trybie --no-gui, okno na prywatnym Xvfb. Używaj zawsze, gdy trzeba przygotować łańcuch efektów jak w DAW, poznać parametry wtyczki LV2 z zakresami, przekazać człowiekowi projekt Carla albo uruchomić wtyczki w czasie rzeczywistym na JACK. Plik audio przez wtyczki offline obrabia lv2apply, proste efekty sox i ffmpeg, instrumenty z próbek sfizz_render i fluidsynth."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0489
  program: carla
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2.5.10"
---

# carla

Carla ładuje wtyczki audio i łączy je w łańcuch (tryb rack) albo dowolny graf (patchbay). Na tym
serwerze nie ma karty dźwiękowej, więc silnik Carli potrzebuje serwera JACK z backendem `dummy`
(zegar programowy), który uruchamiasz sam na czas zadania. Carla nie renderuje plików offline —
pliki przez wtyczki przepuszcza `lv2apply`; Carla służy do doboru wtyczek i parametrów, projektu
`.carxp` dla człowieka i pracy w czasie rzeczywistym.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `carla` → nakładka `bin/carla` (systemowy `/usr/bin/python3` z PyQt5 + `/usr/share/carla/carla`) |
| wersja | `carla --version` → `Using Carla version 2.5.10` |
| API Pythona | `/usr/share/carla/carla_backend.py`, biblioteka `/usr/lib/carla/libcarla_standalone2.so` — tylko systemowy Python |
| sterowniki silnika | JACK, JACK with ALSA-MIDI, ALSA, PulseAudio — sterownika Dummy w tej kompilacji nie ma |
| JACK | `/usr/bin/jackd` (backend `dummy`); brak `jack_capture`, `jack_rec`, `jack_lsp` |
| wtyczki LV2 | `/usr/lib/x86_64-linux-gnu/lv2`, `/usr/lib/lv2` (ok. 360: LSP, x42, Calf, Dragonfly) |
| warianty | `carla-single` (jedna wtyczka), `carla-rack`, `carla-patchbay`, `carla-control` (OSC) |

Kiedy co innego: plik audio przez wtyczki LV2 offline — `lv2apply` (dziesiątki razy szybciej niż
czas rzeczywisty); fade, normalizacja, korektor — `sox`, `ffmpeg`; jedna wtyczka na JACK —
`carla-single`, `jalv`; instrumenty z próbek — `sfizz_render`, `fluidsynth`; łańcuch VST3 w kodzie —
`python-dzwiek` (pedalboard), `python-dawdreamer`.

## Przepisy

### Wersja bez okna

```bash przepis
QT_QPA_PLATFORM=offscreen timeout 20 carla --version 2>&1 | grep -o 'Carla version [0-9.]*'
# oczekiwane: Carla version 2.5.10
```

Nakładka uruchamia Carlę systemowym Pythonem; Python z `PATH` nie ma PyQt5 i kończy się
`ModuleNotFoundError`.

### Łańcuch wtyczek, parametry i projekt .carxp

```bash przepis
# limit: 150
. "$SKILL_DIR/scripts/jack-dummy.sh"
timeout 90 /usr/bin/python3 "$SKILL_DIR/scripts/carla-lancuch.py" \
  --wtyczka http://calf.sourceforge.net/plugins/Compressor \
  --wtyczka http://calf.sourceforge.net/plugins/Deesser \
  --param 0:7=4 --lista --zapisz "$PWD/lancuch.carxp" 2> jack.err > lancuch.txt
jack_stop
grep -E '^\[|ustawiono|Ratio \(ratio\)|zapisano' lancuch.txt
grep -c '<Plugin>' lancuch.carxp
# oczekiwane: [0] wtyczka0: 16 parametrów
# oczekiwane: [1] wtyczka1: 17 parametrów
# oczekiwane: ustawiono [0] Ratio = 4
# oczekiwane: 7 Ratio (ratio): 1..20, domyślnie 2
# oczekiwane: 2
```

`jack-dummy.sh` uruchamia nazwany JACK `dummy` i ustawia `JACK_DEFAULT_SERVER`, a `carla-lancuch.py`
ładuje wtyczki w kolejności łańcucha (rack), wypisuje parametry z symbolami i zakresami, ustawia
wartości (`N:INDEKS=WARTOŚĆ`) i zapisuje projekt. Komunikaty `Cannot lock down … memory` i `Cannot use
real-time scheduling` na stderr są oczekiwane — konto nie ma uprawnień czasu rzeczywistego.

### Projekt do przekazania: co zapisano

```bash przepis
# limit: 150
. "$SKILL_DIR/scripts/jack-dummy.sh" > /dev/null
timeout 90 /usr/bin/python3 "$SKILL_DIR/scripts/carla-lancuch.py" \
  --wtyczka http://calf.sourceforge.net/plugins/Compressor --param 0:7=4 \
  --zapisz "$PWD/k.carxp" > /dev/null 2>&1
jack_stop
grep -o '<URI>[^<]*</URI>' k.carxp
grep -A1 '<Symbol>ratio</Symbol>' k.carxp | grep -o '<Value>4</Value>'
grep -o "<CARLA-PROJECT VERSION='[0-9.]*'>" k.carxp
# oczekiwane: <URI>http://calf.sourceforge.net/plugins/Compressor</URI>
# oczekiwane: <Value>4</Value>
# oczekiwane: <CARLA-PROJECT VERSION='2.5'>
```

Projekt to XML z wtyczkami (URI) i wartościami parametrów po symbolach. Odbiorca musi mieć te same
wtyczki — dołącz listę URI. Wartości zmieniaj przez API (skrypt), nie ręcznie w XML.

### Projekt bez okna (--no-gui) i brak JACK

```bash przepis
# limit: 150
. "$SKILL_DIR/scripts/jack-dummy.sh" > /dev/null
timeout 90 /usr/bin/python3 "$SKILL_DIR/scripts/carla-lancuch.py" \
  --wtyczka http://calf.sourceforge.net/plugins/Compressor --zapisz "$PWD/p.carxp" > /dev/null 2>&1
timeout 8 carla --no-gui p.carxp > ng.log 2>&1 || echo "no-gui: kod=$?"
grep -o 'Carla ready!' ng.log
jack_stop
JACK_DEFAULT_SERVER=nie-ma-takiego timeout 60 /usr/bin/python3 "$SKILL_DIR/scripts/carla-lancuch.py" \
  --wtyczka http://calf.sourceforge.net/plugins/Compressor > bez.txt 2>&1 || grep -o 'Failed to create new JACK client' bez.txt
# oczekiwane: no-gui: kod=124
# oczekiwane: Carla ready!
# oczekiwane: Failed to create new JACK client
```

`--no-gui` ładuje projekt i działa jako klient JACK do zatrzymania (kod 124 z `timeout` oznacza, że
działała do końca czasu) — tak sprawdzisz, że wszystkie wtyczki projektu są dostępne. Nagrać dźwięku
z JACK nie ma czym (brak `jack_capture`). Bez serwera JACK silnik nie startuje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: PyQt5` albo `carla_backend` | Python z `PATH` | nakładka `carla`, w skryptach `/usr/bin/python3` |
| `Failed to create new JACK client` | brak serwera JACK | `. scripts/jack-dummy.sh` |
| `engine_init('Dummy')`: Invalid process mode | brak sterownika Dummy w tej kompilacji | JACK z backendem `dummy` |
| `Failed to find the requested plugin` | brak ścieżki LV2 w opcjach silnika | `ENGINE_OPTION_PLUGIN_PATH` (ustawia skrypt) |
| `Cannot use real-time scheduling` | konto bez RT | nieszkodliwe |
| okno się nie otwiera | brak `DISPLAY` | prywatny Xvfb (`references/projekt-okno-i-tryby.md`) |
| wtyczka VST z Windows nie działa | brak mostu Wine | odpowiednik LV2 |
| JACK innego agenta zatrzymany | wspólna nazwa serwera, `pkill jackd` | nazwa z PID (skrypt), zatrzymanie po PID |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/jack-dummy.sh` | serwer JACK bez karty dźwiękowej na czas zadania (wczytaj `.`), `jack_stop` |
| `scripts/carla-lancuch.py` | łańcuch wtyczek LV2: lista parametrów, ustawienie wartości, zapis `.carxp` |
| `references/api-carla-backend.md` | gdy piszesz własny kod na `carla_backend`: opcje silnika, wtyczki, parametry, presety, pułapki API |
| `references/wtyczki-lv2-i-offline.md` | dobór wtyczki (mapa rodzin LV2), parametry z `lv2info`, obróbka plików `lv2apply`, presety, łańcuch dla lektora, pomiar przed i po |
| `references/projekt-okno-i-tryby.md` | budowa `.carxp`, tryb `--no-gui`, `carla-single` i `jalv`, okno dla człowieka na Xvfb |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla` · danaco-id-0489 · plik `SKILL.md`
