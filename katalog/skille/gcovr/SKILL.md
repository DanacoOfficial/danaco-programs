---
name: gcovr
description: "Tworzy raporty pokrycia testami kodu C i C++ z danych gcov (gcovr 7.2): jednym poleceniem tabela linii, gałęzi i funkcji z numerami niepokrytych wierszy, HTML ze szczegółami plików, Cobertura XML, JSON, podsumowanie JSON, lcov, SonarQube, Coveralls; wykluczanie testów i kodu obcego, łączenie przebiegów z plików JSON, progi --fail-under-line i --fail-under-branch jako kontrola w CI; obsługa clanga przez llvm-cov gcov. Używaj zawsze, gdy pada: pokrycie testami C lub C++, które linie i gałęzie nie są testowane, raport Cobertura do GitLab lub Jenkins, próg pokrycia w CI dla projektu CMake — także gdy użytkownik nie wymienia gcovr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gcovr; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1014
  program: gcovr
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "7.2"
---

# gcovr — raporty pokrycia C i C++

Kompilator z `--coverage` zapisuje mapę programu (`.gcno`), a uruchomione testy — liczniki wykonań
(`.gcda`). gcovr czyta oba (przez `gcov`) i jednym poleceniem daje tabelę oraz raporty w wielu
formatach naraz. Sam niczego nie kompiluje ani nie uruchamia testów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gcovr` → `/usr/bin/gcovr` (pakiet systemowy) |
| wersja | 7.2; GCC i gcov 15.2.0, clang 21.1.8 |
| wejście | pliki `.gcno`/`.gcda` w katalogu budowy (`--object-directory`, gdy inny niż `-r`) |
| kody wyjścia | 0; 2 niespełniony próg linii (także razem z innymi), 4 sam próg gałęzi |

## Opcje (z `gcovr --help`)

| Opcja | Znaczenie |
|---|---|
| `-r, --root KATALOG` | korzeń źródeł; raport obejmuje pliki pod nim |
| `--object-directory KATALOG` | gdzie szukać `.gcda` (osobny katalog budowy, np. `build`) |
| `-e, --exclude WZORZEC` | wyklucz pliki (testy, kod obcy, wygenerowany) |
| `-f, --filter WZORZEC` | tylko pasujące pliki |
| `--txt-metric branch` | tabela gałęzi zamiast linii (stara `--branches` jest przestarzała) |
| `-s, --print-summary` | podsumowanie linii, funkcji i gałęzi pod tabelą |
| `--cobertura PLIK` (`--xml`) | Cobertura XML dla GitLab, Jenkins, `diff-cover` |
| `--html-details PLIK` | HTML ze stroną na każdy plik (`--html` — jedna strona) |
| `--json PLIK`, `--json-summary PLIK` | pełne dane do łączenia / podsumowanie dla skryptu |
| `--lcov PLIK`, `--sonarqube PLIK`, `--coveralls PLIK` | inne formaty |
| `-a, --add-tracefile PLIK.json` | łączy wyniki zapisane wcześniej w JSON |
| `--fail-under-line N`, `--fail-under-branch N`, `--fail-under-function N` | progi — kontrola w CI |
| `--gcov-executable 'llvm-cov gcov'` | dane z clanga |

Kilka formatów zapisuje jedno wywołanie (Cobertura dla CI, HTML dla ludzi, JSON dla skryptu).

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada `src/kwoty.c` (funkcja `brutto()` z warunkiem
`stawka < 0` w jednej linii i nieużywana funkcja), test `tests/test_kwoty.c`, kompiluje
z `--coverage -O0 -g` i uruchamia test.

### Tabela pokrycia linii bez kodu testów

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
gcovr -r . 2> /dev/null | grep -E 'kwoty|TOTAL'
gcovr -r . -e tests/ 2> /dev/null | grep -E 'TOTAL'
# oczekiwane: src/kwoty.c                                    7       5    71%   9-10
# oczekiwane: tests/test_kwoty.c                             6       6   100%
# oczekiwane: TOTAL                                          7       5    71%
```

Kod testów zawyża wynik (84% razem, 71% bez testów) — w raportach zawsze `-e tests/`.

### Pokrycie gałęzi odsłania ukrytą lukę

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
gcovr -r . -e tests/ --txt-metric branch 2> /dev/null | grep 'src/kwoty.c'
# oczekiwane: src/kwoty.c                                    4       3    75%   2
```

Wiersz 2 (`if (stawka < 0) return -1;`) jest „pokryty” liniowo, bo warunek się wykonał, ale gałąź
`return -1` nigdy. Dlatego kontrola musi obejmować gałęzie, nie tylko linie.

### Kontrola w CI z progami

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
gcovr -r . -e tests/ --fail-under-line 80 > /dev/null 2>&1 || echo "linie=$?"
gcovr -r . -e tests/ --fail-under-line 60 --fail-under-branch 80 > /dev/null 2>&1 || echo "galezie=$?"
gcovr -r . -e tests/ --fail-under-line 60 --fail-under-branch 70 > /dev/null 2>&1; echo "spelnione=$?"
# oczekiwane: linie=2
# oczekiwane: galezie=4
# oczekiwane: spelnione=0
```

W kontroli traktuj każdy kod różny od 0 jako porażkę.

### Kilka formatów naraz

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
mkdir -p html
gcovr -r . -e tests/ --cobertura cobertura.xml --html-details html/index.html --json-summary podsum.json -s 2> /dev/null | grep -E 'lines|branches'
python3 -c 'import json; d=json.load(open("podsum.json")); print(d["line_percent"], d["branch_percent"], d["function_percent"])'
ls cobertura.xml html/index.html
# oczekiwane: lines: 71.4% (5 out of 7)
# oczekiwane: branches: 75.0% (3 out of 4)
# oczekiwane: 71.4 75.0 50.0
# oczekiwane: html/index.html
```

`cobertura.xml` przyjmie też `diff-cover` (pokrycie tylko zmienionych wierszy).

### Łączenie przebiegów i dane z clanga

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
gcovr -r . -e tests/ --json r1.json 2> /dev/null
printf 'long brutto(long n, int s);\nint main(void) { return brutto(100, -5) == -1 ? 0 : 1; }\n' > tests/ujemna.c
rm -f ./*.gcda && gcc --coverage -O0 -g src/kwoty.c tests/ujemna.c -o ujemna && ./ujemna
gcovr -r . -e tests/ --json r2.json 2> /dev/null
gcovr -a r1.json -a r2.json --txt-metric branch 2> /dev/null | grep TOTAL
rm -f ./*.gcda ./*.gcno && clang --coverage -O0 -g src/kwoty.c tests/test_kwoty.c -o tc && ./tc > /dev/null
gcovr -r . -e tests/ --gcov-executable 'llvm-cov gcov' 2> /dev/null | grep TOTAL
# oczekiwane: TOTAL                                          4       4   100%
# oczekiwane: TOTAL                                          8       6    75%
```

Każdy przebieg (zestaw testów, maszyna CI) zapisz do JSON i połącz `-a`. Obiekty z clanga czyta
tylko `llvm-cov gcov` — gcov z GCC kończy się błędem „could not infer a working directory”.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| liczby nie pasują do kodu | optymalizacja scala linie | kompiluj z `--coverage -O0 -g`, w osobnej konfiguracji budowy (np. `-DPOKRYCIE=ON` w CMake) |
| 100% linii, a ścieżka błędu nietestowana | warunek i instrukcja w jednej linii | `--txt-metric branch` i `--fail-under-branch` |
| liczby rosną po każdym uruchomieniu | `.gcda` sumuje liczniki | usuń `*.gcda` przed czystym pomiarem |
| brak plików w raporcie | `.gcda` w innym katalogu niż `-r` | `--object-directory build` |
| „could not infer a working directory” | dane z clanga czytane gcov z GCC | `--gcov-executable 'llvm-cov gcov'` |
| ostrzeżenie o `--branches` | opcja przestarzała | `--txt-metric branch` |
| pliki nigdy niewykonane nie pojawiają się | brak `.gcda` dla nich | uruchom testy, które je ładują, albo użyj `lcov -c -i` (linia bazowa zerowa) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy chcesz sprawdzić działanie gcovr albo pokazać różnicę między pokryciem linii a gałęzi na gotowym projekcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gcovr` · danaco-id-1014 · plik `SKILL.md`
