# Przykład 04: ta sama luka w czterech językach (go-mutesting, infection, pitest, cargo-mutants)

Każdy katalog zawiera funkcję i test, który przechodzi, ale nie sprawdza jednej reguły.
Sprawdzone 01.10.2026 na danaco-nexus.

## Go – `go/` (go-mutesting)
```bash
cp -a go $TMPDIR/g && cd $TMPDIR/g && go mod init calc && go-mutesting --exec-timeout=10 ./...
```
`The mutation score is 0.200000 (1 passed, 4 failed, 1 duplicated, 0 skipped, total is 5)` w 1,0 s.
**Skala odwrócona:** „passed” = mutant przetrwał; 0,2 = 20 % przetrwało (im NIŻEJ, tym lepiej).
Przetrwał mutant usuwający `a = -a` – test nie podaje liczby ujemnej.

## PHP – `php/` (infection 0.35.5 + PHPUnit 13)
```bash
cp -a php $TMPDIR/p && cd $TMPDIR/p && composer install -q
infection --threads=2 --min-msi=0 --with-uncovered --show-mutations=max --no-progress \
  --logger-summary-json=wyniki/infection.json
```
`5 mutations: 2 killed, 3 not covered` → MSI 40 %, Mutation Code Coverage 40 %, Covered Code MSI
100 %; JSON: `{"msi":40,"mutationCodeCoverage":40,"coveredCodeMsi":100,…}`; `--min-msi=80` → kod 1;
0,33 s. Wymaga `phpunit.xml` (bez niego: `Could not locate the files "phpunit.xml"…`) i
`infection.json5` (bez niego: interaktywny kreator → `Aborted.`). Bez `--with-uncovered` nieprzetestowana
`isPositive()` znika ze statystyk (MSI 100 %).

## Java – `java/` (pitest 1.30.0 + JUnit 5)
```bash
cp -a java $TMPDIR/j && cd $TMPDIR/j
curl -sSfL -o jpc.jar https://repo1.maven.org/maven2/org/junit/platform/junit-platform-console-standalone/1.11.4/junit-platform-console-standalone-1.11.4.jar
javac -cp jpc.jar -d classes Calculator.java CalculatorTest.java
PITEST_CP="classes:jpc.jar" pitest --reportDir pit-report --sourceDirs . --targetClasses Calculator \
  --targetTests CalculatorTest --outputFormats CSV --threads 2 --timestampedReports=false
```
`Generated 5 mutations Killed 2 (40%)`, `Line Coverage 2/3 (67%)`; CSV: 2 × KILLED (`add`),
3 × NO_COVERAGE (`isPositive`). `--targetClasses Calculator` (dokładna nazwa) działa w 1.30.0 –
wzorzec `Calculator*` łapie też `CalculatorTest` i mutuje sam test.

## Rust – `rust/` (cargo-mutants 27.1.0)
```bash
cp -a rust $TMPDIR/r && cd $TMPDIR/r && nice cargo mutants -j 2
```
`15 mutants tested in 3s: 2 missed, 13 caught`; przetrwały `replace < with ==` i `replace < with >`
w `if i < reszta` – test sprawdza tylko sumę rat, nie rozkład reszty. Wyniki: `mutants.out/missed.txt`.
