---
skill: gotestsum
danaco-id: danaco-id-1017
program: gotestsum
plik: references/options-and-formats.md
temat: "Pełny przegląd opcji gotestsum 1.13.0: formaty ekranu, raporty, sterowanie przebiegiem, podkomendy, dobre nazwy testów"
---

# gotestsum — opcje, formaty, raporty

Kiedy czytać ten plik: gdy potrzebujesz opcji spoza przepisów `SKILL.md` — innego formatu wyjścia,
nazw w raporcie JUnit dla konkretnego systemu CI, akcji po testach, odtworzenia raportu z zapisanego
JSON, trybu ciągłego — albo chcesz nazwać testy tak, żeby raport był czytelny dla ludzi.

## 1. Wyjście na ekran

| Flaga | Znaczenie |
|---|---|
| `-f, --format` | format (tabela niżej); domyślnie `pkgname`; też zmienna `GOTESTSUM_FORMAT` |
| `--format-icons` | `default` (symbole graficzne), `hivis`, `text` (słowa PASS, SKIP, FAIL — bezpieczne w logach i raportach), `codicons`/`octicons`/`emoticons` (wymagają czcionek Nerd Fonts) |
| `--format-hide-empty-pkg` | bez pakietów bez testów |
| `--hide-summary` | ukrywa sekcje podsumowania: `skipped,failed,errors,output` |
| `--no-color` | bez kolorów |
| `--debug` | logi diagnostyczne samego gotestsum |

| Format | Wygląd |
|---|---|
| `pkgname` | wiersz na pakiet: `PASS  kalk (302ms)`, `FAIL  siec (1ms)`, `SKIP  pusty` (z `--format-icons text`) |
| `pkgname-and-test-fails` | jak wyżej + pełny wydruk nieudanych testów przy pakiecie |
| `testname` | `PASS kalk.TestBrutto/vat23 (0.00s)`, `FAIL siec.TestZly (0.00s)` |
| `testdox` | `PASS Brutto vat 23 (0.00s)` — nazwa testu zamieniona na zdanie |
| `dots`, `dots-v2` | znak na test (v2: wiersz na pakiet) |
| `github-actions` | `testname` z grupowaniem logów GitHub Actions |
| `standard-quiet`, `standard-verbose` | jak `go test` / `go test -v`, z podsumowaniem gotestsum |

## 2. Pliki raportów

| Flaga | Znaczenie |
|---|---|
| `--junitfile PLIK` | JUnit XML (też `GOTESTSUM_JUNITFILE`) |
| `--junitfile-project-name NAZWA` | atrybut `name` w `<testsuites>` |
| `--junitfile-testsuite-name full\|relative\|short` | nazwa pakietu w `<testsuite>` (domyślnie pełna ścieżka modułu) |
| `--junitfile-testcase-classname full\|relative\|short` | pole `classname` w `<testcase>` |
| `--junitfile-hide-empty-pkg`, `--junitfile-hide-skipped-tests` | pomija puste pakiety / pominięte testy |
| `--jsonfile PLIK` | wszystkie zdarzenia `go test -json` |
| `--jsonfile-timing-events PLIK` | tylko pass/skip/fail — mniejszy plik do `tool slowest` |

Decyzję automatyczną opieraj na atrybutach `failures` i `errors` w `<testsuites>`, nie na tekście konsoli.

## 3. Sterowanie przebiegiem

| Flaga | Znaczenie |
|---|---|
| `--packages "LISTA"` | pakiety (spacją); wymagane przy `--rerun-fails` z flagami po `--` |
| `--rerun-fails[=N]` | powtarza nieudane testy do N razy (samo = 2) |
| `--rerun-fails-max-failures N` | brak powtórek, gdy w pierwszym przebiegu padło więcej niż N (domyślnie 10) |
| `--rerun-fails-report PLIK` | test → liczba przebiegów i porażek |
| `--rerun-fails-run-root-test` | przy porażce podtestu powtarza cały test nadrzędny |
| `--rerun-fails-abort-on-data-race` | bez powtórek po wykryciu wyścigu danych |
| `--max-fails N` | kończy przebieg po N porażkach |
| `--post-run-command "POLECENIE"` | po testach, ze zmiennymi `TESTS_TOTAL`, `TESTS_FAILED`, `TESTS_SKIPPED`, `TESTS_ERRORS` |
| `--raw-command` | po `--` polecenie, które samo wypisuje JSON (np. `cat surowe.json`) — raport bez ponownego uruchamiania |
| `--watch`, `--watch-chdir`, `--watch-clear` | tryb ciągły przy zmianach plików — tylko praca interaktywna, w skryptach czeka bez końca |

## 4. Podkomendy

| Podkomenda | Działanie |
|---|---|
| `gotestsum tool slowest --jsonfile P [--threshold 100ms]` | testy wolniejsze niż próg |
| `gotestsum tool slowest … --skip-stmt testing.Short` | **zmienia pliki `_test.go`**: wstawia `if testing.Short() { t.Skip(…) }`, także tam, gdzie takie sprawdzenie już jest — uruchamiaj na czystym drzewie git i przejrzyj `git diff` |

## 5. Testy pisane pod czytelny raport

- Podtesty z opisowymi nazwami (`t.Run("zwolniony", …)`) — w `testname` widać
  `kalk.TestBrutto/zwolniony`, w `testdox` „Brutto zwolniony”.
- Komunikat porażki z wartościami: `t.Errorf("Brutto(%d,%d)=%d, chce %d", …)`.
- `t.Fatal` przerywa test, `t.Error` zbiera wszystkie rozbieżności.
- Wolne testy: `if testing.Short() { t.Skip(…) }` i `-short` w pętli pracy.
- Pliki tymczasowe przez `t.TempDir()`, nie stałe ścieżki — inaczej testy niestabilne przy `-p`.
- Wzorce `-run` i `-skip` dopasowują każdy poziom nazwy osobno: `-skip 'zwolniony'` nie pominie
  podtestu, potrzebne `-skip 'TestBrutto/zwolniony'`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gotestsum` · danaco-id-1017 · plik `references/options-and-formats.md`
