---
name: scip-clang
description: "Buduje indeks SCIP kodu C i C++ kompilatorem Clang/LLVM z bazy poleceń kompilacji compile_commands.json: definicje, odwołania, dokumentacja i deklaracje z nagłówków między jednostkami kompilacji, zapisane w index.scip do odczytu poleceniem scip albo przez Sourcegraph; indeksowanie równoległe (-j), diagnostyka kompilatora. Używaj zawsze, gdy pada „zbuduj indeks kodu C albo C++”, „gdzie jest używana ta funkcja w całym projekcie C++”, „mapa odwołań dużego repozytorium C”, także przed refaktoryzacją i przy zasilaniu narzędzi analizy. Bazę kompilacji daje cmake albo bear, nawigację na żywo clangd, odczyt indeksu scip."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip-clang), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0870
  program: scip-clang
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.4.0"
---

# scip-clang

Dla każdego wpisu bazy kompilacji uruchamia front-end Clanga z tymi samymi opcjami co kompilator
projektu, zapisuje częściowe indeksy jednostek kompilacji i scala je w jeden `index.scip`, w którym
nagłówki są osobnymi dokumentami. Bez poprawnej bazy kompilacji nie ma czego indeksować.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `scip-clang 0.4.0`, oparty na Clang/LLVM (commit podany w `--version`) |
| wejście | `--compdb-path=compile_commands.json` (domyślnie w bieżącym katalogu) |
| wyjście | `--index-output-path=PLIK` (domyślnie `index.scip`) |
| wątki | domyślnie wszystkie rdzenie — na współdzielonym serwerze `-j 4` |

Kiedy co innego: nawigacja na żywo — `clangd`; baza kompilacji z CMake —
`cmake -S . -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`, z Make — `bear -- make`; odczyt
indeksu — `scip`; tekst — `rg`.

## Przepisy

Projekt próbny i dwie bazy kompilacji tworzy `scripts/projekt-c-probny.sh`.

### Indeks z bazy kompilacji

```bash przepis
bash "$SKILL_DIR/scripts/projekt-c-probny.sh" >/dev/null
scip-clang --compdb-path=dobra.json --index-output-path=index.scip -j 2 2>&1 | grep -o 'Finished indexing 2 translation units.*errored TUs: 0)'
scip print --json index.scip | python3 -c "import json,sys; print(sorted(d['relative_path'] for d in json.load(sys.stdin)['documents']))"
scip snapshot --from index.scip --to ../podglad --strict=false >/dev/null 2>&1
grep -m1 -o 'reference cxx . . \$ brutto([0-9a-f]*)\.' ../podglad/main.c
# oczekiwane: num errored TUs: 0)
# oczekiwane: ['ceny.c', 'ceny.h', 'main.c']
# oczekiwane: reference cxx . . $ brutto(
```

Symbol funkcji C ma doklejony skrót typu (`brutto(447c…)`), więc przeciążenia C++ są
rozróżnione. Nagłówek `ceny.h` jest osobnym dokumentem z deklaracją.

### Błąd kompilacji nie jest liczony jako błędna jednostka

```bash przepis
bash "$SKILL_DIR/scripts/projekt-c-probny.sh" >/dev/null
scip-clang --compdb-path=z-bledem.json --index-output-path=z.scip -j 2 > podsumowanie.log 2>&1
grep -o 'num errored TUs: 0' podsumowanie.log
scip-clang --compdb-path=z-bledem.json --index-output-path=z.scip -j 2 --show-compiler-diagnostics > diagnostyka.log 2>&1
grep -m1 -o "fatal error: 'brak.h' file not found" diagnostyka.log
# oczekiwane: num errored TUs: 0
# oczekiwane: fatal error: 'brak.h' file not found
```

Jednostka z brakującym nagłówkiem zostaje „zindeksowana” częściowo, a podsumowanie i tak podaje
`num errored TUs: 0`. Przed uznaniem indeksu za pełny uruchom raz z
`--show-compiler-diagnostics` (wyjście zapisuj do pliku — przerwany potok, np. `| grep -m1`,
potrafi zawiesić proces nadrzędny scip-clang) i usuń błędy (zwykle brakujące `-I` albo wygenerowane nagłówki,
których jeszcze nie zbudowano).

### Wyjście w innym miejscu i ograniczenie wątków

```bash przepis
bash "$SKILL_DIR/scripts/projekt-c-probny.sh" >/dev/null
mkdir -p wyniki
scip-clang --compdb-path=dobra.json --index-output-path=wyniki/c.scip -j 1 --no-progress-report > log 2>&1
scip stats --from wyniki/c.scip 2>/dev/null | grep '"documents"'
# oczekiwane: "documents": 3
```

## Baza poleceń kompilacji

| Budowanie | Jak uzyskać `compile_commands.json` |
|---|---|
| CMake | `cmake -S . -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`, potem `--compdb-path=build/compile_commands.json` |
| Make, autotools | `bear -- make` (przechwytuje wywołania kompilatora) |
| Meson | `build/compile_commands.json` powstaje sam |
| ręcznie | tablica obiektów `directory`, `file`, `arguments` (jak w skrypcie paczki) |

Ścieżki w `directory` muszą być bezwzględne i istnieć na serwerze — baza przeniesiona z innej
maszyny wymaga podmiany ścieżek.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak indeksu, błąd otwarcia bazy | brak `compile_commands.json` | CMake z eksportem albo `bear -- make` |
| `num errored TUs: 0`, a odwołań brakuje | błędy kompilacji nie są liczone | `--show-compiler-diagnostics`, popraw `-I` i wygeneruj nagłówki |
| obciążenie wszystkich rdzeni | domyślne `-j` | `-j 4` |
| pliki spoza projektu w indeksie | nagłówki systemowe i zależności | to normalne; filtruj po ścieżce przy zapytaniach |

## Pliki paczki

- `scripts/projekt-c-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz projektu C do prób
  oraz baz kompilacji: poprawnej (`dobra.json`) i z brakującym nagłówkiem (`z-bledem.json`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip-clang` · danaco-id-0870 · plik `SKILL.md`
