---
skill: goimports
danaco-id: danaco-id-0722
program: goimports
plik: references/przypadki-szczegolne.md
temat: "Przypadki szczególne goimports: importy specjalne, cgo, tagi budowania, stdin, diagnoza, CI"
---

# Przypadki szczególne goimports

## Kiedy czytać ten plik

Gdy goimports zrobił coś nieoczekiwanego (usunął albo zostawił import, nie dodał pakietu), gdy plik ma
cgo albo tag budowania, gdy kod przychodzi ze stdin edytora albo agenta, oraz gdy budujesz hak lub kontrolę w CI.
Zachowania sprawdzone na goimports z golang.org/x/tools 0.50.0.

## Co zostaje, a co znika z bloku importów

- Usuwane: nieużywane importy zwykłe i z aliasem (`str "strings"`).
- Zostają: importy puste `_ "embed"`, `_ "github.com/lib/pq"` (kod inicjalizujący pakietu), import z kropką
  `. "fmt"`, jeśli coś z niego jest użyte, oraz komentarze przy liniach importu.

## cgo i tagi budowania

- `import "C"` z komentarzem-preambułą stoi osobno; goimports dopisuje nowe importy jako osobną deklarację
  pod nim i nie rusza preambuły. Nie łącz tych importów ręcznie w jeden blok.
- Plik z `//go:build linux` dostaje import pod klauzulą `package`; linia `//go:build` zostaje nad nią.
  Ręczne wstawienie importu nad `//go:build` psuje ograniczenie budowania.

## Stdin i `-srcdir`

```bash
echo 'package main; func F() { fmt.Println() }' | goimports
echo 'package main; func F() string { return pakiet.X }' | goimports -srcdir "$PWD/uzycie.go"
```

Bez `-srcdir` kod ze stdin nie widzi modułu, więc pakietów własnego modułu nie znajdzie.

## Diagnoza: dlaczego import się nie dodał

```bash
goimports -v -d plik.go 2>&1 | grep -E 'scanning|has not been downloaded|skipping'
```

`module X has not been downloaded and will be ignored` znaczy, że zależności nie ma w pamięci modułów.
Brak zmiany przy znanym pakiecie zwykle oznacza, że nazwa pakietu różni się od ostatniego członu ścieżki
(`gopkg.in/yaml.v3` to pakiet `yaml`). Wtedy `gopls imports -w plik.go` albo import ręcznie i `go mod tidy`.

## Vendor i pliki generowane

`goimports -l .` wchodzi do `vendor/` i do plików z nagłówkiem `// Code generated … DO NOT EDIT.`.
Cudzego kodu nie formatuj — `go mod vendor` i tak nadpisze zmiany. Lista własnych plików:

```bash
find . -name '*.go' -not -path './vendor/*' -print0 | xargs -0 -r grep -L '^// Code generated .* DO NOT EDIT\.$'
```

## Tylko zmienione pliki, z przeglądem

```bash
zmienione=$(git diff --name-only --diff-filter=ACMR -- '*.go')
goimports -d $zmienione | less
goimports -w -local "$(go list -m)" $zmienione && go build ./...
```

Diff z `-d` ma nagłówki `plik.go.orig`/`plik.go`, więc `patch -p0` stosuje go bez zmian.

## Surowsza kontrola: golangci-lint fmt

```yaml
version: "2"
formatters:
  enable: [gofumpt, goimports]
  settings:
    goimports:
      local-prefixes: [danaco.pl]
```

`golangci-lint fmt --diff` kończy się kodem 1, gdy są zmiany, więc nadaje się wprost do kontroli. Osobnych
binarek `gofumpt`, `gci` ani `golines` na serwerze nie ma — są tylko jako formatery golangci-lint.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goimports` · danaco-id-0722 · plik `references/przypadki-szczegolne.md`
