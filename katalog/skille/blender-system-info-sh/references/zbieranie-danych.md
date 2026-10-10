---
skill: blender-system-info-sh
danaco-id: danaco-id-0009
program: blender-system-info.sh
plik: references/zbieranie-danych.md
temat: "Zbieranie danych o Blenderze, systemie i silnikach: opcje wiersza poleceń, polecenia, sprawdzone fakty"
---

# Zbieranie danych o środowisku Blendera

**Kiedy czytać ten plik.** Gdy do raportu o błędzie albo do porównania środowisk potrzebujesz
konkretnych danych: wersji programu, listy silników, urządzenia Cycles, ścieżek i czasów.
Plik zbiera polecenia, które te dane dają, i fakty sprawdzone na serwerze danaco-nexus
(28.09–02.10.2026).

## Polecenia z paczki Blendera

| Polecenie | Do czego |
|---|---|
| `blender` | program właściwy (`/danaco-nexus/danaco-programs/3d/blender/program/blender`) |
| `blender --version` | sama wersja Blendera |
| `BROWSER=echo blender-system-info.sh` | adres formularza zgłoszenia z wersją Blendera i opisem systemu |
| `blender-launcher` | start z własnym `lib` paczki i nowszą systemową TBB, przy konflikcie bibliotek |
| `blender-thumbnailer plik.blend mini.png` | miniatura (około 128 px) zapisana w pliku, bez renderu |

Python Blendera leży w `/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13`. To własny
interpreter z własnymi pakietami; dane z innych bibliotek przekazuj plikiem.

## Opcje wiersza poleceń przy zbieraniu danych

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | tryb bez okna; plik opcjonalny |
| `--factory-startup` | ustawienia fabryczne; wynik nie zależy od konfiguracji konta |
| `-noaudio` | bez inicjalizacji dźwięku |
| `-P skrypt.py`, `--python-expr "…"` | Python po wczytaniu sceny |
| `--` | koniec opcji Blendera; argumenty skryptu po nim |
| `--python-exit-code 1` | błąd skryptu kończy proces kodem różnym od zera |
| `-t N` | liczba wątków |

## Dane z Pythona

Skrypt `$SKILL_DIR/scripts/dane-srodowiska.py` wypisuje:

| Pole | Znaczenie |
|---|---|
| `wersja` | pełna nazwa wersji Blendera |
| `wersja-liczbowa` | numer wersji złożony z liczb |
| `python` | wersja Pythona Blendera |
| `system`, `architektura`, `jadro` | system operacyjny, architektura procesora, wersja jądra |
| `silniki` | lista silników renderu dostępnych w programie |
| `silnik-sceny` | silnik ustawiony w scenie domyślnej |
| `urzadzenie-cycles` | urządzenie Cycles w scenie domyślnej |
| `watki-procesora` | liczba wątków procesora widoczna dla procesu |
| `tryb-bez-okna` | czy proces działa w trybie `-b` |
| `jednostki-sceny`, `skala-jednostek` | układ jednostek i skala sceny domyślnej |
| `rozdzielczosc-sceny`, `zakres-klatek`, `format-obrazu` | ustawienia renderu sceny domyślnej |
| `sciezka-programu` | ścieżka uruchomionego programu Blendera |

Uruchomienie:

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/dane-srodowiska.py"
```

## Fakty o środowisku (sprawdzone na serwerze)

- Silniki: `CYCLES`, `BLENDER_EEVEE`, `BLENDER_WORKBENCH`. Nazwy `BLENDER_EEVEE_NEXT` w
  5.2.1 nie ma; w Pythonie to `TypeError`, a w opcji `-E` render po cichu idzie silnikiem
  domyślnym.
- EEVEE działa przez llvmpipe (programowy OpenGL) i wypisuje `EGL Error 0x3009`; to
  nieszkodliwe. Na prostych scenach nie jest szybszy od Cycles na CPU.
- Cycles bez wskazania urządzenia szuka GPU; na serwerze używa się CPU
  (`-- --cycles-device CPU` albo `scena.cycles.device = "CPU"`) z odszumianiem.
- Bez opcji `-t` Cycles używa wszystkich wątków serwera (32). Na serwerze współdzielonym
  stosuje się `-t 8`, `nice` i `timeout`.
- Katalog domowy konta jest zamknięty do zapisu; konfigurację i pamięć podręczną Blendera
  trzeba przenieść na pamięć konta (`XDG_CACHE_HOME`, `BLENDER_USER_RESOURCES`).
- Ścieżki wyjścia z `//` są względne wobec pliku `.blend`; bez niego używaj ścieżek
  bezwzględnych.
- Operatory 5.x: `wm.stl_export`, `wm.obj_export`, `export_scene.gltf`, `import_scene.gltf`,
  `wm.stl_import`, `wm.obj_import`, `wm.ply_import`, `import_scene.fbx`.
- Akcje animacji są warstwowe: `Action.fcurves` nie istnieje, krzywe leżą w `layers`, `strips`,
  `channelbags`, `fcurves`.
- Nazwy looków AgX mają przedrostek `"AgX - "`.

## Czasy referencyjne (32 wątki, 28.09.2026)

Porównaj swoje czasy z poniższymi; duże odchylenie jest daną do raportu.

| Zadanie | Czas |
|---|---|
| sześcian w Cycles, 8 próbek, 320×240 | 0,6 s |
| kula ze światłem i kamerą, 480×360, 16 próbek | 2,0 s |
| 5 klatek animacji, 320×240, 8 próbek | 2,5 s |
| eksport STL sceny z małpą | 0,78 ms |
| podgląd packshotu 800×800, 32 próbki (8 wątków) | 6,9 s |
| finał packshotu 1600×1600, 128 próbek (8 wątków) | 95 s, 2,7 GB RAM |

Czasy na serwerze współdzielonym rosną nawet 3–4 razy, gdy serwer jest obciążony; do raportu
dołącz informację o obciążeniu.

## Sprawdzenie dostępności pomocnika

```bash
test -x /danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13 && echo python-blendera-jest
test -f /danaco-nexus/danaco-programs/3d/blender/program/5.2/scripts/modules/_bpy_internal/system_info/url_prefill_startup.py && echo modul-jest
```

Brak któregokolwiek pliku oznacza, że `blender-system-info.sh` nie zadziała; to dana do
zgłoszenia katalogu programów, nie Blendera.

## Zapis danych do raportu

1. Zapisz wyjście `BROWSER=echo blender-system-info.sh` do pliku w `$TMPDIR` (adres formularza i dane).
2. Dopisz wyjście `dane-srodowiska.py`.
3. Dopisz wiersz poleceń, którym ujawnił się błąd, razem z opcjami.
4. Dopisz czas wykonania i, jeśli to długi render, obciążenie serwera.
5. Po wysłaniu zgłoszenia usuń pliki robocze z `$TMPDIR` poleceniem `rm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `references/zbieranie-danych.md`
