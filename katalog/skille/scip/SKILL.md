---
name: scip
description: "Czyta, sprawdza i przetwarza gotowe indeksy kodu SCIP (definicje, odwołania, implementacje, dokumentacja symboli) zbudowane przez scip-go, scip-python, scip-typescript, scip-java albo scip-clang: statystyki (stats), zrzut JSON (print --json), adnotowany podgląd kodu (snapshot), kontrola spójności (lint), konwersja do SQLite (expt-convert), wyszukiwanie definicji i odwołań symbolu skryptem paczki. Używaj zawsze, gdy masz plik index.scip i pada „gdzie zdefiniowano i kto używa tej funkcji”, „ile symboli ma indeks”, „czy indeks rozumie ten plik”, „zamień indeks na JSON albo bazę”, także przed refaktoryzacją dużego repozytorium. Budowa indeksu to indeksery języków, szybkie szukanie tekstu rg i zoekt, nawigacja na żywo serwery języka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0869
  program: scip
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# scip

SCIP to binarny format (Protocol Buffers) opisujący dla każdego pliku źródłowego wystąpienia
symboli z rolą (definicja, odwołanie), ich dokumentację i relacje (implementuje, nadpisuje).
Polecenie `scip` działa na gotowym pliku `.scip` niezależnie od języka i indeksera.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `scip version v0.10.0` |
| podpolecenia | `stats`, `print`, `snapshot`, `lint`, `test`, `expt-convert` |
| brak | konwersji do LSIF i scalania indeksów (opisywanych w starszych poradnikach) |
| indeksery | `scip-go`, `scip-python`, `scip-typescript`, `scip-java`, `scip-clang` |

Kiedy co innego: budowa indeksu — indekser języka; szukanie tekstu i wzorców — `rg`, `ast-grep`,
między wieloma repozytoriami `zoekt`; definicje i odwołania na żywo w edytorze — serwery języka
(`gopls`, `basedpyright`, `typescript-language-server`, `clangd`, `jdtls`).

## Składnia — najczęstszy błąd

`stats` i `snapshot` biorą plik przez `--from`; argument pozycyjny jest pomijany i czytany jest
`./index.scip`. `print` i `lint` przyjmują plik pozycyjnie.

## Przepisy

Indeks próbny buduje `scripts/modul-go-probny.sh` (moduł Go z interfejsem, typem i funkcją).

### Statystyki i adnotowany podgląd

```bash przepis
bash "$SKILL_DIR/scripts/modul-go-probny.sh" >/dev/null
scip stats --from index.scip --project-root . 2>/dev/null | grep -E '"documents"|"definitions"|"linesOfCode"'
scip snapshot --from index.scip --to podglad --strict=false >/dev/null 2>&1
grep -m1 'definition .*Dodaj()' podglad/main.go
grep -m1 'implementation' podglad/main.go
# oczekiwane: "documents": 1
# oczekiwane: "definitions": 11
# oczekiwane: definition scip-go gomod przyklad . przyklad/Dodaj().
# oczekiwane: relationship scip-go gomod przyklad . przyklad/Ksztalt# implementation
```

`snapshot` przeplata kod źródłowy adnotacjami `^^^ definition` i `reference` — najszybszy dowód,
że indekser zrozumiał plik (brak adnotacji przy wywołaniu = nieznany typ odbiorcy). Bez
`--strict=false` przerywa przy najmniejszej niezgodności indeksu z plikiem na dysku. `stats` bez
`--project-root` pisze „Couldn't count lines of code” — ostrzeżenie, statystyki są poprawne.

### Definicje i odwołania symbolu

```bash przepis
bash "$SKILL_DIR/scripts/modul-go-probny.sh" >/dev/null
scip print --json index.scip > index.json
python3 "$SKILL_DIR/scripts/scip-szukaj.py" index.json 'Dodaj().'
python3 "$SKILL_DIR/scripts/scip-szukaj.py" index.json 'Ksztalt#' | head -2
# oczekiwane: scip-go gomod przyklad . przyklad/Dodaj().
# oczekiwane: definicje: 1 ['main.go:11']
# oczekiwane: main.go:14
# oczekiwane: przyklad/Ksztalt#
```

Symbol SCIP ma postać `schemat menedżer pakiet wersja ścieżka/Nazwa` z końcówką rodzaju:
`Klasa#`, `Klasa#metoda().`, `funkcja().`, `funkcja().(parametr)`, `pakiet/zmienna.`. Rola
`symbol_roles & 1` to definicja. Pracuj na `print --json` — tekstowy wydruk `print` bez `--json`
zmienia się między wersjami.

### Spójność i baza SQLite

```bash przepis
bash "$SKILL_DIR/scripts/modul-go-probny.sh" >/dev/null
scip lint index.scip 2>&1 | grep -c 'no matching SymbolInformation' || true
scip expt-convert --output indeks.db index.scip
python3 -c "import sqlite3; print(sorted(r[0] for r in sqlite3.connect('indeks.db').execute(\"select name from sqlite_master where type='table'\")))"
# oczekiwane: Successfully converted SCIP index to SQLite database at indeks.db
# oczekiwane: 'documents'
# oczekiwane: 'global_symbols'
# oczekiwane: 'mentions'
```

`lint` zgłasza odwołania do symboli zewnętrznych (np. `fmt.Println` z biblioteki standardowej)
bez opisu w indeksie — to normalne dla indeksu jednego modułu, nie usterka. `expt-convert` jest
eksperymentalne; wystąpienia trzyma jako bloby, więc do zapytań o miejsca wygodniejszy jest JSON.

## Jak czytać wynik

- W językach typowanych statycznie (Go, Java, TypeScript ze ścisłymi typami, C/C++ z bazą
  kompilacji) lista odwołań z indeksu jest praktycznie pełna — można na niej oprzeć zmianę API.
- W Pythonie i JavaScripcie bez adnotacji typów indeks pokazuje tylko odwołania rozwiązane
  typami: traktuj go jako dolną granicę i uzupełnij `ast-grep` albo `rg`.
- Indeks to migawka — po zmianach w kodzie zbuduj go od nowa.
- Odwołania spoza zindeksowanego kodu (inne repozytoria) nie istnieją dla indeksu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no such file or directory: index.scip` mimo podanej ścieżki | ścieżka pozycyjnie w `stats`/`snapshot` | `--from PLIK` |
| `use --strict=false to ignore this error` | indeks niezgodny z plikiem na dysku | `--strict=false` przy podglądzie, przebudowa indeksu |
| `Couldn't count lines of code` | brak źródeł w bieżącym katalogu | `--project-root KATALOG` albo zignoruj |
| brak polecenia konwersji do LSIF | wersja 0.10 go nie ma | `print --json` albo `expt-convert` |

## Pliki paczki

- `scripts/modul-go-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz małego indeksu do
  prób (moduł Go z interfejsem i implementacją).
- `scripts/scip-szukaj.py` — uruchom na wyniku `scip print --json`, gdy pytanie brzmi „gdzie
  zdefiniowano i gdzie używany jest symbol”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip` · danaco-id-0869 · plik `SKILL.md`
