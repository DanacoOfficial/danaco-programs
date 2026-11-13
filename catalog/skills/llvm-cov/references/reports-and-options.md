---
skill: llvm-cov
danaco-id: danaco-id-1035
program: llvm-cov
plik: references/reports-and-options.md
temat: "Opcje llvm-cov report, show i export: gałęzie, regiony, filtry, HTML, lcov i JSON oraz tryb gcov"
---
# Raporty i opcje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy podstawowy raport nie wystarcza: potrzebne są gałęzie, pokrycie funkcji, filtrowanie
plików, wynik w formacie dla innych narzędzi albo raport dla klienta.

## Trzy polecenia

| Polecenie | Wynik | Najważniejsze opcje |
|---|---|---|
| `llvm-cov report BINARKA -instr-profile=P` | tabela: regiony, funkcje, wiersze, gałęzie | `-show-functions`, `-ignore-filename-regex`, `-show-region-summary=false` |
| `llvm-cov show BINARKA -instr-profile=P [plik.c]` | kod z licznikami wykonań | `-show-branches=count`, `-show-line-counts-or-regions`, `-name-regex`, `-format=html -output-dir=KAT` |
| `llvm-cov export BINARKA -instr-profile=P` | JSON (domyślnie) lub lcov | `-format=lcov`, `-summary-only` |

## Znaczenie liczb

- **Wiersze**: linie z kodem wykonywalnym. **Funkcje**: czy funkcja została wywołana choć raz.
- **Regiony**: bloki kodu między punktami rozgałęzień; mierzą dokładniej niż wiersze (warunek w jednym wierszu
  daje kilka regionów).
- **Gałęzie**: każdy warunek ma stronę `True` i `False`; `show -show-branches=count` pokazuje liczniki, np.
  `Branch (13:7): [True: 2, False: 0]`. Próg na wierszach nie wykrywa niewykonanej strony warunku.

W próbie z 10.10.2026 program o 17 wierszach i 3 funkcjach miał 82,35% wierszy, 100% funkcji, 66,67% regionów i 50% gałęzi.
Różnica między tymi liczbami to powód, by w CI patrzeć na wiersze i gałęzie.

## Filtrowanie

| Potrzeba | Opcja |
|---|---|
| pominąć nagłówki systemowe i biblioteki | `-ignore-filename-regex='/usr/|/danaco-nexus/danaco-programs/'` |
| tylko wybrane pliki | podaj ścieżki plików na końcu polecenia |
| tylko wybrane funkcje | `show -name=funkcja` albo `-name-regex='^dziel'` |
| tylko funkcje słabo pokryte | `show -line-coverage-lt=80` |
| inna ścieżka źródeł niż w mapowaniu | `-path-equivalence=STARA,NOWA` |

## Formaty

- **HTML**: `show -format=html -output-dir=raport` → `raport/index.html` z drzewem plików; dodaj `-project-title=NAZWA`.
- **lcov**: `export -format=lcov > pokrycie.lcov` — dla narzędzi CI i przeglądarek wyników; wiersze `SF:`, `FN:`, `DA:`, `BRDA:`.
- **JSON**: `export -summary-only | jq '.data[0].totals'` — liczby `lines`, `functions`, `regions`, `branches`
  z polem `percent`.

## Wiele programów testowych

```bash
llvm-profdata merge -sparse -o razem.profdata test1-*.profraw test2-*.profraw
llvm-cov report ./test1 -object ./test2 -instr-profile=razem.profdata
```

## Tryb gcov

`llvm-cov gcov plik.gcda` czyta dane z `clang --coverage` (próba: 80,00% z 15 wierszy). Dane z `gcc --coverage` (GCC 15)
daje `Invalid .gcno File!`; użyj wtedy `gcov plik.gcda` albo `gcovr`. W projekcie, który buduje GCC, najprościej
dodać drugi cel budowy `clang -fprofile-instr-generate -fcoverage-mapping` tylko do pomiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llvm-cov` · danaco-id-1035 · plik `references/reports-and-options.md`
