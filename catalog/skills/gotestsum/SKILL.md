---
name: gotestsum
description: "Uruchamia testy Go (go test -json pod spodem) i pokazuje czytelny wynik (gotestsum 1.13.0): wiersz na pakiet albo na test, zebrane porażki i błędy kompilacji na końcu, formaty pkgname, testname, testdox, dots, github-actions; raport JUnit XML i zapis zdarzeń JSON, powtórki nieudanych testów z raportem (test niestabilny czy prawdziwy błąd), przerwanie po N porażkach, lista najwolniejszych testów. Używaj zamiast gołego go test zawsze, gdy wynik ma trafić do rozmowy lub CI, trzeba odróżnić test niestabilny (flaky) od błędu, potrzebny jest raport JUnit z testów Go albo pada pytanie, który test padł — także gdy użytkownik nie wymienia gotestsum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gotestsum; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1017
  program: gotestsum
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "1.13.0"
---

# gotestsum — czytelne testy Go

gotestsum uruchamia `go test -json`, odbiera strumień zdarzeń i wyświetla go zwięźle: zamiast
dziesiątek wierszy `=== RUN`/`--- PASS` widać wiersz na pakiet (z ikoną stanu; `--format-icons text`
zamienia ikony na słowa PASS, FAIL, SKIP), a na końcu wszystkie porażki
(`=== Failed`) i błędy kompilacji (`=== Errors`) w jednym miejscu oraz `DONE N tests, M failures`.
Narzut względem gołego `go test` jest pomijalny.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gotestsum` → `kod/go/narzedzia/gotestsum` |
| wersja | 1.13.0; Go z `kod/go/go/bin` (go1.26) |
| pamięć Go | `GOCACHE` i `GOMODCACHE` w `/danaco-nexus/danaco-cache` (wyniki testów też — stąd „(cached)”) |
| `-race` | wymaga cgo; `gcc` jest, `CGO_ENABLED=1` domyślnie |
| kody wyjścia | 0 wszystko przeszło (także po udanych powtórkach); 1 porażki lub błędy kompilacji; 3 przerwanie przez `--max-fails` |

## Składnia

```
gotestsum [flagi gotestsum] -- [flagi i pakiety go test]
gotestsum --format testname --junitfile junit.xml -- -race -count=1 ./...
```

Flagi gotestsum przed `--`, flagi `go test` (`-race`, `-cover`, `-run`, `-count`, `-short`) po `--`.
Najważniejsze flagi gotestsum: `--format`, `--junitfile`, `--jsonfile`, `--rerun-fails`,
`--packages`, `--rerun-fails-report`, `--max-fails`, `--hide-summary`. Pełny przegląd:
`references/options-and-formats.md`.

## Przepisy

`scripts/modul-probny.sh KATALOG` zakłada moduł z pakietami `kalk` (podtesty, wolny test),
`siec` (test zawsze padający i test niestabilny) i `pusty`. W przepisach `-count=1` wyłącza
odtwarzanie wyników z pamięci.

### Podstawowe uruchomienie

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --format-icons text -- -count=1 ./... > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
# oczekiwane: SKIP  pusty
# oczekiwane: FAIL  siec
# oczekiwane: === FAIL: siec TestZly (0.00s)
# oczekiwane: siec_test.go:10: oczekiwano 5, jest 4
# oczekiwane: DONE 7 tests, 2 failures
# oczekiwane: kod=1
```

Liczba testów obejmuje podtesty (`TestBrutto` + 3 przypadki).

### Test niestabilny czy prawdziwy błąd

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --rerun-fails=2 --packages=./... --rerun-fails-report=powtorki.txt -- -count=1 > wynik.txt 2>&1 || echo "kod=$?"
tail -1 wynik.txt; cat powtorki.txt
# oczekiwane: DONE 3 runs, 10 tests, 4 failures
# oczekiwane: siec.TestNiestabilny: 2 runs, 1 failures
# oczekiwane: siec.TestZly: 3 runs, 3 failures
# oczekiwane: kod=1
```

`TestNiestabilny` przeszedł w powtórce — szukaj zależności od kolejności, czasu, plików,
współbieżności. `TestZly` padł 3 z 3 razy — prawdziwy błąd. Pakiety przy `--rerun-fails` podaje się
w `--packages`, nie po `--`.

### Formaty dla ludzi: testname i testdox

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --format testname -- -count=1 ./kalk
gotestsum --format testdox --format-icons text -- -count=1 ./kalk
# oczekiwane: PASS kalk.TestBrutto/vat23 (0.00s)
# oczekiwane: PASS kalk.TestWolny (0.30s)
# oczekiwane: PASS Brutto zwolniony (0.00s)
```

`testdox` zamienia nazwy testów w zdania — dobry do pokazania wyniku osobie nietechnicznej.

### Raport JUnit dla CI

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --junitfile junit.xml --junitfile-project-name probagts --junitfile-testsuite-name short -- -count=1 ./... > /dev/null 2>&1 || true
grep -o '<testsuites[^>]*>' junit.xml
grep -o '<testsuite tests="5" failures="0"[^>]*name="kalk"' junit.xml | head -1
# oczekiwane: name="probagts" tests="7" failures="2" errors="0"
# oczekiwane: name="kalk"
```

### Najwolniejsze testy i -short

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --jsonfile przebieg.json -- -count=1 ./kalk > /dev/null
gotestsum tool slowest --jsonfile przebieg.json --threshold 100ms  # opcja-spoza-pomocy: --threshold — gotestsum tool slowest --help
gotestsum --format testname -- -count=1 -short ./kalk | grep SKIP | head -1
# oczekiwane: danaco.pl/probagts/kalk TestWolny 300ms
# oczekiwane: SKIP kalk.TestWolny
```

### Szybka kontrola: przerwij po pierwszej porażce

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
gotestsum --max-fails 1 -- -count=1 ./siec > wynik.txt 2>&1 || echo "kod=$?"
tail -1 wynik.txt
# oczekiwane: ERROR ending test run because max failures was reached
# oczekiwane: kod=3
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `ERROR when go test args are used with --rerun-fails …` | pakiety po `--` razem z `--rerun-fails` | `--packages=./...`, po `--` tylko flagi |
| nierozpoznana flaga (`-race`, `-count`) | flaga `go test` przed `--` | przenieś za `--` |
| `(cached)` i `0.000s` | wyniki testów z pamięci Go | `-count=1` |
| po powtórkach kod 0, a test był czerwony | test niestabilny przeszedł w powtórce | czytaj `--rerun-fails-report` i naprawiaj przyczynę |
| brak powtórek mimo `--rerun-fails` | ponad 10 porażek w pierwszym przebiegu | to awaria — napraw albo podnieś `--rerun-fails-max-failures` |
| `[setup failed]` z `does not contain main module` | uruchomione poza modułem | `cd` do katalogu z `go.mod` |
| skrypt agenta nie kończy się | `--watch` czeka bez końca | nie używaj trybu ciągłego w zadaniach wsadowych |
| `-skip 'nazwa'` nie pomija podtestu | wzorzec dopasowywany do każdego poziomu nazwy | `-skip 'TestX/nazwa'` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/modul-probny.sh](scripts/modul-probny.sh) | gdy chcesz sprawdzić działanie gotestsum na module z porażką, testem niestabilnym i wolnym testem |
| [references/options-and-formats.md](references/options-and-formats.md) | gdy potrzebujesz pełnej listy opcji, formatów, nazw w JUnit, akcji po testach albo zasad nazywania testów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gotestsum` · danaco-id-1017 · plik `SKILL.md`
