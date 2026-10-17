---
name: go-mutesting
description: "Testy mutacyjne kodu Go (go-mutesting, wydanie avito-tech): 15 mutatorów — arytmetyka, gałęzie if/else/case, porównania, pętle, zwiększanie i zmniejszanie stałych liczbowych, usuwanie instrukcji — każdy mutant to kopia pliku, na której uruchamia go test; wynik to mutation score (odsetek zabitych mutantów) i diff każdego mutanta, który przeżył, opcjonalnie raport HTML. Używaj zawsze, gdy pada: czy testy Go naprawdę łapią błędy, jakość testów projektu Go, które warunki i stałe nie są sprawdzane testem, wysoki coverage a błędy przechodzą, porównanie testów przed i po dopisaniu przypadków granicznych — także gdy użytkownik nie wymienia go-mutesting."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie go-mutesting; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1259
  program: go-mutesting
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "v0.0.0-20251226130216-48d0401f00fb"
---

# go-mutesting — testy mutacyjne kodu Go

Pokrycie mówi, że wiersz się wykonał; test mutacyjny sprawdza, czy test zauważa zmianę w tym wierszu.
go-mutesting tworzy kopie plików z drobną zmianą (mutantem), uruchamia na każdej `go test` i liczy,
ile mutantów testy zabiły. Mutant, który przeżył, to brakujące wymaganie w testach — diff pokazuje,
jakiego przypadku brakuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `go-mutesting` → nakładka `bin/go-mutesting` (dokłada Go z `kod/go/go/bin` do PATH) → `kod/go-mutesting/program/go-mutesting` |
| wersja | v0.0.0-20251226130216-48d0401f00fb (github.com/avito-tech/go-mutesting); brak opcji `--version` |
| pamięć Go | wspólna pamięć modułów bywa tylko do odczytu — ustaw `GOMODCACHE`, `GOCACHE` na katalog zapisywalny |
| kopie mutantów | `$TMPDIR/go-mutesting-*`, usuwane po przebiegu (`--do-not-remove-tmp-folder` zostawia) |
| kod wyjścia | 0 także przy niskim wyniku — próg sprawdzaj sam (przepis „Kontrola”) |
| czas | moduł z 19 mutantami 2–7 s |

## Jak czytać wynik

`The mutation score is 0.526316 (10 passed, 9 failed, 0 duplicated, 0 skipped, total is 19)`:
**passed = mutant zabity** (testy wykryły zmianę), **failed = mutant przeżył**. Wynik = zabite /
wszystkie, **wyżej = lepiej** (sprawdzone: dopisanie testu `Max` podniosło wynik z 10 do 11 zabitych).
Każdy przeżyły mutant jest wypisany jako diff (`-` oryginał, `+` mutacja) z wierszem `FAIL "…kalk.go.N"`.

## Wybór narzędzia

| Zadanie | Program |
|---|---|
| testy mutacyjne Go z mutacją stałych i usuwaniem instrukcji, diff każdego przeżytego mutanta | **go-mutesting** |
| testy mutacyjne Go z rozróżnieniem „przeżył” i „niepokryty”, wynik JSON, progi CI | `gremlins` |
| samo uruchomienie testów Go z raportem JUnit | `gotestsum` |
| pokrycie kodu Go | `go test -coverprofile` |
| inne języki | `mutmut` (Python), `stryker` (JS/TS), `cargo-mutants` (Rust), `infection` (PHP), `pitest` (Java) |

Na tym samym module (`scripts/modul-probny.sh`, 10.10.2026) go-mutesting dał 19 mutantów i 9
przeżytych, gremlins 0.6.0 — 12 mutantów, 2 przeżyte i 2 niepokryte. Mutacje stałych
(`/100` → `/99`, `>= 1000` → `>= 999`, `> 0` → `> 1`) wykrył tylko go-mutesting; gremlins za to
osobno oznacza kod bez testów i zapisuje wynik w JSON.

## Opcje (z `go-mutesting --help`)

| Opcja | Znaczenie |
|---|---|
| `CELE` | pakiety (`./...`), katalogi albo pliki |
| `--match=REGEX` | mutuj tylko funkcje o pasującej nazwie |
| `--disable=MUTATOR` | wyłącz mutator albo grupę (`numbers/*`) |
| `--list-mutators` | lista mutatorów |
| `--exec-timeout=S` | limit czasu testów na mutanta (domyślnie 10 s) |
| `--exec=POLECENIE` | własne polecenie zamiast wbudowanego `go test` |
| `--no-exec` | tylko wygeneruj mutanty |
| `--blacklist=PLIK` | sumy MD5 mutantów do pominięcia (mutanty równoważne) |
| `--html-output` | raport `go-mutesting-report.html` w katalogu bieżącym |
| `--do-not-remove-tmp-folder` | zostaw kopie mutantów do analizy |
| `--config=PLIK`, `--verbose`, `--debug` | konfiguracja i diagnostyka |

## Przepisy

`scripts/modul-probny.sh KATALOG` zakłada moduł Go z funkcjami `Dodatni`, `Brutto`, `Rabat`, `Max`
i słabymi testami (bez wartości granicznych, bez testu `Max`).

### Pełny przebieg

```bash przepis
# limit: 300
export GOMODCACHE="$PWD/gomod" GOCACHE="$PWD/gocache" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
nice -n 10 go-mutesting ./... > wynik.txt 2>&1; echo "kod=$?"
tail -1 wynik.txt
grep -c '^FAIL' wynik.txt
# oczekiwane: kod=0
# oczekiwane: The mutation score is 0.526316 (10 passed, 9 failed, 0 duplicated, 0 skipped, total is 19)
# oczekiwane: 9
```

### Co mówią przeżyte mutanty

```bash przepis
# limit: 300
export GOMODCACHE="$PWD/gomod" GOCACHE="$PWD/gocache" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
nice -n 10 go-mutesting ./... > wynik.txt 2>&1
grep -E '^\+[^+]' wynik.txt | sort
# oczekiwane: +	if kwota >= 999 {
# oczekiwane: +	if x >= 0 {
# oczekiwane: +	return netto + netto*stawka/99
# oczekiwane: +		_ = a
```

Każdy wiersz to brakujący test: `x >= 0` — brak `Dodatni(0)`; `kwota >= 999` — brak kwoty 999
na granicy rabatu; `/99` — dane testu (100, 23) dają ten sam wynik przy obu dzielnikach; `_ = a` —
`Max` nie ma testu.

### Testy graniczne podnoszą wynik

```bash przepis
# limit: 300
export GOMODCACHE="$PWD/gomod" GOCACHE="$PWD/gocache" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
printf '\nfunc TestGranice(t *testing.T) {\n\tif Dodatni(0) || Rabat(999) != 999 || Rabat(1000) != 900 || Brutto(1000, 23) != 1230 || Max(3, 2) != 3 {\n\t\tt.Fatal("granice")\n\t}\n}\n' >> kalk_test.go
nice -n 10 go-mutesting ./... > wynik.txt 2>&1
tail -1 wynik.txt
# oczekiwane: (17 passed, 2 failed
```

### Zawężenie: funkcja i mutatory

```bash przepis
# limit: 300
export GOMODCACHE="$PWD/gomod" GOCACHE="$PWD/gocache" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
go-mutesting --list-mutators > mutatory.txt; wc -l < mutatory.txt
nice -n 10 go-mutesting --disable='numbers/*' ./... 2>&1 | tail -1
# oczekiwane: 15
# oczekiwane: total is 11)
```

Bez `numbers/*` znikają mutacje stałych — szybciej, ale bez kontroli wartości granicznych.

### Kontrola z progiem i raport HTML

```bash przepis
# limit: 300
export GOMODCACHE="$PWD/gomod" GOCACHE="$PWD/gocache" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh "$SKILL_DIR/scripts/modul-probny.sh" m > /dev/null && cd m
nice -n 10 go-mutesting --html-output ./... > wynik.txt 2>&1
wynik=$(sed -n 's/^The mutation score is \([0-9.]*\).*/\1/p' wynik.txt)
python3 -c "import sys; sys.exit(0 if float('$wynik') >= 0.8 else 1)" || echo "ponizej-progu=$wynik"
ls go-mutesting-report.html
# oczekiwane: ponizej-progu=0.526316
# oczekiwane: go-mutesting-report.html
```

go-mutesting nie ma opcji progu — wynik wyciągnij z ostatniego wiersza i porównaj w skrypcie CI.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| błąd zapisu w pamięci modułów | wspólny `GOMODCACHE` tylko do odczytu | `GOMODCACHE`, `GOCACHE` na katalog projektu lub `$TMPDIR` |
| mutanty „failed” przez przekroczenie czasu | wolne testy integracyjne, limit 10 s | `--exec-timeout=60` albo `--match` na logikę biznesową |
| wynik źle odczytany w raporcie | „passed” to zabite mutanty | podawaj w raporcie: zabite / wszystkie, wyżej = lepiej |
| mutant nie do zabicia | mutant równoważny (np. `a > b` → `a >= b` w `Max`) | uprość kod albo dodaj sumę MD5 do `--blacklist` |
| kod 0 przy słabym wyniku | brak progu w programie | próg w skrypcie (przepis „Kontrola”) |
| długi przebieg | testy uruchamiane na każdy mutant | `--match`, `--disable`, mniejsze pakiety |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/modul-probny.sh](scripts/modul-probny.sh) | gdy chcesz sprawdzić działanie programu albo porównać narzędzia mutacyjne Go na tym samym module |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `go-mutesting` · danaco-id-1259 · plik `SKILL.md`
