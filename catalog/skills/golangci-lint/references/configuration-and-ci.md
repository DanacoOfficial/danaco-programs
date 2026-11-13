---
skill: golangci-lint
danaco-id: danaco-id-0723
program: golangci-lint
plik: references/configuration-and-ci.md
temat: "Konfiguracja .golangci.yml v2, wykluczenia, ustawienia linterów, wyjścia dla CI i miejsce w kontroli Go"
---

# Konfiguracja .golangci.yml v2 i CI

## Kiedy czytać ten plik

Gdy tworzysz albo przenosisz konfigurację projektu, wyciszasz fałszywe ustalenia, podłączasz wynik do CI
albo planujesz, co golangci-lint robi w kontroli obok innych narzędzi.

## Sekcje pliku

| Klucz | Znaczenie |
|---|---|
| `version: "2"` | obowiązkowy; plik bez niego jest traktowany jak v1 |
| `run.timeout`, `run.tests`, `run.build-tags` | czas całej analizy, czy analizować testy, tagi budowania |
| `linters.default` | `standard` (domyślny zestaw), `all`, `none`, `fast` |
| `linters.enable`, `linters.disable` | lista względem `default` |
| `linters.settings.<linter>` | ustawienia jednego lintera (np. `gosec.excludes: [G104]`, reguły `revive`) |
| `linters.exclusions.paths` | wyrażenia regularne ścieżek pomijanych w całości (kod generowany, `vendor/`) |
| `linters.exclusions.rules` | wyłączenie wybranych linterów na wybranych plikach (np. `errcheck` w `_test.go`) |
| `linters.exclusions.generated` | `lax` (domyślnie) pomija pliki z nagłówkiem `Code generated … DO NOT EDIT` |
| `formatters.enable`, `formatters.settings` | formatery dla `golangci-lint fmt` (np. `goimports.local-prefixes`) |
| `issues.max-issues-per-linter`, `issues.max-same-issues` | limity raportu (0 = bez limitu) |

Wzorzec do skopiowania: `assets/golangci.yml`. Po każdej zmianie: `golangci-lint config verify` i
`golangci-lint linters` (realnie aktywny zestaw).

## Strategia wprowadzania w istniejącym projekcie

1. `default: standard` i kilka linterów poprawności (`gosec`, `errorlint`, `bodyclose`).
2. Usunięcie istniejących ustaleń albo przyjęcie ich jako długu z `--new-from-rev=origin/main` w CI.
3. Dopiero potem lintery stylu (`revive`, `gocritic`), świadomie, z `settings`.

`default: all` na małym module dał ustalenia z ośmiu linterów naraz — większość to kwestia gustu, nie błędy.

## Wyciszenie pojedynczego ustalenia

```go
//nolint:errcheck // zamknięcie pliku tylko do odczytu, błąd bez znaczenia
f.Close()
```

Zawsze z nazwą lintera i uzasadnieniem; `nolintlint` wykrywa nieużywane i nieuzasadnione dyrektywy.

## Wyjścia dla CI

```bash
golangci-lint run ./... --output.text.path=stdout --output.checkstyle.path=raport.xml
golangci-lint run ./... --output.sarif.path=wynik.sarif        # skanowanie kodu GitHub
golangci-lint run ./... --output.junit-xml.path=junit.xml
```

Kilka wyjść w jednym przebiegu zasila i log, i system CI.

## Miejsce w kontroli Go

Od najszybszego kroku: `test -z "$(gofmt -l .)"` → `go vet ./...` → `go build ./...` → `go test -race ./...`
→ `golangci-lint run --new-from-rev=origin/main ./...` → `deadcode ./...`. Na haku przed wypchnięciem
(`lefthook`) wystarcza `--new-from-rev`; pełny `golangci-lint run ./...` w CI na gałęzi głównej.
Lint i testy to osobne wymiary: `danaco-quality-check` liczy testy i pokrycie, golangci-lint — analizę statyczną.

## Wydajność

- Pierwszy przebieg rozgrzewa pamięć (parsowanie i typy); kolejne są wielokrotnie szybsze.
- Zmiana wersji Go albo golangci-lint unieważnia pamięć.
- Czas rośnie z liczbą linterów; najcięższe (analiza przepływu, duplikaty) wyłącz, jeśli przeszkadzają.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `golangci-lint` · danaco-id-0723 · plik `references/configuration-and-ci.md`
