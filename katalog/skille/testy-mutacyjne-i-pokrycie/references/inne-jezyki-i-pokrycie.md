# Go, PHP, Java, Rust, powłoka – narzędzia, polecenia, pułapki

Sprawdzone 01.10.2026 na danaco-nexus; przykłady w `examples/04-go-php-java-rust/` i `examples/03-kcov-skrypt/`.

| Język | Mutacje | Wersja | Pokrycie |
|---|---|---|---|
| Go | `go-mutesting` (nakładka dokłada Go 1.26 do PATH) | brak `--version` | `go test -coverprofile=c.out -covermode=atomic ./... && go tool cover -func=c.out` |
| PHP | `infection` (PCOV włączany na czas wywołania) | 0.35.5 | `XDEBUG_MODE`/PCOV + `phpunit --coverage-text` |
| Java/Kotlin | `pitest` (samodzielny CLI, `PITEST_CP`) | 1.30.0 + junit5-plugin 1.2.3 | JaCoCo (Maven/Gradle) |
| Rust | `cargo mutants` | 27.1.0 | `cargo llvm-cov` (skill `cargo-narzedzia-jakosci`) |
| Powłoka, binarki z `-g` | – | – | `kcov` 43 (`scripts/pokrycie-bash.sh`) |
| C/C++ | – | – | skill `pokrycie-testami-c-cpp` (gcov/llvm-cov) |

## go-mutesting
```bash
go-mutesting --exec-timeout=10 ./...          # 5 mutantów w 1,0 s
go-mutesting --list-mutators                  # 16: arithmetic/*, branch/*, expression/*, loop/*, numbers/*, statement/remove
go-mutesting --disable='numbers/*' ./...
```
`The mutation score is 0.200000 (1 passed, 4 failed, …)` – **passed = mutant przeżył**, wynik niższy
= lepszy. Przy porównaniu z innymi narzędziami przelicz: `1 − score`.

## infection (PHP)
Wymaga: `phpunit.xml` (inaczej `Could not locate the files "phpunit.xml"…`), `infection.json5`
z `{"source":{"directories":["src"]}}` (inaczej interaktywny kreator → `Aborted.`).
```bash
infection --threads=2 --with-uncovered --min-msi=80 --min-covered-msi=90 --show-mutations=max \
  --no-progress --logger-summary-json=wyniki/infection.json --logger-html=wyniki/infection.html
infection --git-diff-lines --git-diff-base=origin/main      # tryb PR
```
- `--with-uncovered` obowiązkowo w raporcie – bez niego nieprzetestowany kod znika (MSI 100 % zamiast 40 %).
- `-s=max` to błąd składni (`String "=max" provided`) – `--show-mutations=max` albo `-s max`.
- Wynik: `msi` (całość), `mutationCodeCoverage`, `coveredCodeMsi` – podawaj co najmniej dwa.

## pitest (Java)
```bash
PITEST_CP="classes:jpc.jar" pitest --reportDir pit-report --sourceDirs src/main/java \
  --targetClasses 'pl.klient.faktury.*' --targetTests 'pl.klient.faktury.*Test' \
  --outputFormats HTML,CSV --threads 2 --timestampedReports=false --mutationThreshold 80
```
- JUnit nie jest w pitest: `junit-platform-console-standalone` z Maven Central do `PITEST_CP`.
- `--targetClasses` to wzorzec: `Calculator*` łapie też `CalculatorTest` (mutuje test!); dokładna nazwa
  `Calculator` działa (1.30.0, sprawdzone 01.10.2026 – 5 mutacji tylko w `Calculator`). W projektach
  z pakietami celuj w pakiet produkcyjny.
- CSV: `plik,klasa,mutator,metoda,linia,STATUS,test` – `grep -E 'SURVIVED|NO_COVERAGE'` = lista zadań.
- `--mutationThreshold N` = bramka (kod ≠ 0 poniżej). W Maven/Gradle wygodniej wtyczka `pitest-maven`.

## cargo-mutants (Rust)
```bash
nice cargo mutants -j 2                      # 15 mutantów w 3 s; wyniki w mutants.out/
cat mutants.out/missed.txt                   # przetrwałe: src/lib.rs:5:32: replace < with == in rozloz
cargo mutants --in-diff zmiany.diff          # tylko zmienione linie
cargo mutants --list                         # bez uruchamiania
```
Kompilacja jest kosztem dominującym na dużych crate'ach – `-j` ≤ 4 na Nexusie, `--timeout`.

## kcov (powłoka, binarki)
```bash
scripts/pokrycie-bash.sh ./skrypt.sh -- dodaj -- odejmij 5 2 -- xyz     # 90,91 % (10/11)
```
Ręcznie: `kcov --include-path=$PWD/skrypt.sh WYJ/1 ./skrypt.sh args`, potem
`kcov --merge WYJ/scalone WYJ/1 WYJ/2`. **Pułapka kcov 43:** scalony `coverage.json` dolicza pliki
raportów (10/481 linii = 2,08 %) – czytaj wpis pliku (`files[].file`), nie pole całości. Raport HTML:
`WYJ/scalone/index.html`; Cobertura XML: `kcov-merged/cobertura.xml` (do CI i do listy niepokrytych linii).
Binarki: kompiluj z `-g`, `kcov --include-path=src/ WYJ ./program`.

## Wspólne zasady pomiaru pokrycia
- Gałęzie ważniejsze niż linie (`--cov-branch`, `covermode=atomic`, `coverage.branches`).
- Pokrycie to próg wejścia, nie cel: 100 % linii przy 70 % mutacji (przykład 02) jest częste.
- Licz pokrycie dla kodu produkcyjnego (wyklucz testy, generowany kod, migracje).
