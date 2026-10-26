---
skill: carla
danaco-id: danaco-id-0489
program: carla
plik: references/api-carla-backend.md
temat: "API carla_backend w Pythonie: opcje silnika, ładowanie wtyczek, parametry, programy i presety, zapis projektu, pułapki"
---

# Carla z Pythona: carla_backend

Kiedy czytać ten plik: gdy `scripts/carla-lancuch.py` nie wystarcza — trzeba wtyczki innego formatu
(LADSPA, SF2, SFZ), presetu, trybu patchbay, odczytu wartości w trakcie pracy albo własnej logiki.
API sprawdzone 10.10.2026 na Carla 2.5.10 i JACK `dummy` (`scripts/jack-dummy.sh`).

## Szkielet

```python
import sys
sys.path.insert(0, "/usr/share/carla")          # tylko systemowy /usr/bin/python3
from carla_backend import *                      # stałe ENGINE_OPTION_*, PLUGIN_*, BINARY_NATIVE
h = CarlaHostDLL("/usr/lib/carla/libcarla_standalone2.so", False)
h.set_engine_option(ENGINE_OPTION_PATH_BINARIES, 0, "/usr/lib/carla")
h.set_engine_option(ENGINE_OPTION_PLUGIN_PATH, PLUGIN_LV2, "/usr/lib/x86_64-linux-gnu/lv2:/usr/lib/lv2")
h.set_engine_option(ENGINE_OPTION_PROCESS_MODE, ENGINE_PROCESS_MODE_CONTINUOUS_RACK, "")
h.set_engine_option(ENGINE_OPTION_TRANSPORT_MODE, ENGINE_TRANSPORT_MODE_INTERNAL, "")
h.set_engine_option(ENGINE_OPTION_PREFER_UI_BRIDGES, 0, "")    # bez procesów okien wtyczek
assert h.engine_init("JACK", "nazwa-klienta"), h.get_last_error()
try:
    ...
finally:
    h.engine_close()
```

## Najważniejsze wywołania

| Wywołanie | Działanie |
|---|---|
| `add_plugin(BINARY_NATIVE, PLUGIN_LV2, "", nazwa, uri, 0, None, 0)` | wtyczka LV2 (dla LADSPA: plik `.so` i etykieta; SF2/SFZ: ścieżka pliku) |
| `get_current_plugin_count()` | ile wtyczek załadowano — pewniejsze niż wynik `add_plugin` |
| `get_plugin_info(n)` | nazwa, producent, kategoria |
| `get_parameter_count(n)`, `get_parameter_info(n, i)`, `get_parameter_ranges(n, i)` | parametry: nazwa, symbol, jednostka; `min`, `max`, `def` |
| `set_parameter_value(n, i, v)`, `get_current_parameter_value(n, i)` | ustawienie i odczyt |
| `get_program_count(n)`, `set_program(n, p)`, `get_midi_program_count(n)` | presety wtyczki |
| `set_active(n, False)` | wyłączenie ogniwa łańcucha bez usuwania |
| `remove_plugin(n)`, `replace_plugin(n)` | zmiany łańcucha |
| `save_project(ścieżka)`, `load_project(ścieżka)` | projekt `.carxp` (ścieżka bezwzględna) |
| `get_engine_driver_count()`, `get_engine_driver_name(i)` | dostępne sterowniki: JACK, JACK with ALSA-MIDI, ALSA, PulseAudio |

Tryb `ENGINE_PROCESS_MODE_CONTINUOUS_RACK` łączy wtyczki szeregowo w kolejności dodania;
`ENGINE_PROCESS_MODE_PATCHBAY` pozwala łączyć porty dowolnie (`patchbay_connect`).

## Pułapki API

- `engine_init("Dummy")` kończy się „Invalid process mode” — w tej kompilacji nie ma sterownika
  Dummy; jedyna droga bez karty to JACK z backendem `dummy`.
- Bez `ENGINE_OPTION_PLUGIN_PATH` wtyczki LV2 nie są znajdowane (`Failed to find the requested plugin`).
- `add_plugin` potrafi zwrócić True, a `get_last_error()` zawierać „Invalid or unsupported plugin type”
  pozostałe po wyszukiwaniu — sprawdzaj `get_current_plugin_count()` i liczbę parametrów.
- Indeks parametru zależy od wtyczki (Calf Compressor: 7 = Ratio, 6 = Threshold, 10 = Makeup Gain) —
  zawsze odczytaj listę przed ustawieniem.
- Silnik przetwarza w czasie rzeczywistym zegarem JACK; nie przyspieszysz go do pracy wsadowej.
- `engine_close()` w `finally` — inaczej klient JACK zostaje do zakończenia procesu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla` · danaco-id-0489 · plik `references/api-carla-backend.md`
