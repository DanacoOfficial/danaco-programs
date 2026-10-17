---
name: gopls
description: "Bada i refaktoryzuje kod Go bez edytora (gopls 0.23.0, serwer języka Go z pełnym CLI): definition z dokumentacją, references, implementation, call_hierarchy, rename -d/-w w całym module, check, symbols, workspace_symbol, imports, format, codeaction (wydzielenie funkcji, brakujący import), codelens oraz serwer MCP gopls mcp. Używaj zawsze, gdy trzeba ustalić, gdzie symbol Go jest zdefiniowany i kto go używa, przed zmianą sygnatury, przy zmianie nazwy w całym module, przy imporcie pakietu zewnętrznego zgodnym z go.mod, przy orientacji w nieznanym repozytorium Go i przy podłączaniu LSP lub MCP dla Go."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0724
  program: gopls
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.23.0"
---

# gopls — serwer języka Go z CLI

gopls rozumie typy, więc jego wyniki są dokładniejsze niż `rg`: pomija komentarze i napisy, rozróżnia metody
o tej samej nazwie i znajduje użycia w testach. Każde polecenie CLI to osobny proces (od 0,1 s na małym
module do kilku sekund na dużym), więc przy serii zapytań lepszy jest długo działający `gopls mcp`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gopls` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/gopls` |
| wersja | `gopls version` → `golang.org/x/tools/gopls v0.23.0`; wymaga `go` w PATH (go1.26.0) |
| pamięć | `$XDG_CACHE_HOME/gopls` konta (od kilku do kilkudziesięciu MB; można usunąć) |
| zależności | ze wspólnej pamięci modułów; brak modułu w `go.mod` → `could not import …` — najpierw `go mod tidy` |

## Kiedy gopls, a kiedy inny program

| Zadanie | Program |
|---|---|
| definicje, odwołania, implementacje, zmiana nazwy z typami | **gopls** |
| kontrola z kodem wyjścia | `go vet`, `go build` (`gopls check` zwraca 0 przy błędach) |
| samo formatowanie i importy biblioteki standardowej w potoku | `gofmt`, `goimports` |
| martwy kod całego programu | `deadcode` |
| wyszukiwanie tekstu, wzorce składni w wielu językach | `rg`, `ast-grep` |

## Pozycje

Pozycja to `plik:wiersz:kolumna` liczone **od 1**, kolumna w bajtach (tabulator = 1). Alternatywa:
`plik:#przesunięcie` w bajtach. Zakres: `plik:5:2-7:3`. Pozycja musi wskazywać identyfikator, inaczej
`no identifier found`. Najpewniej bierz ją z `gopls workspace_symbol NAZWA` (wynik `plik:8:6-15 Nazwa Function`
— obetnij `-15`).

## Przepisy

Skrypt `scripts/modul-probny.sh` zakłada moduł z funkcją `Powitanie` (main.go:8:6), testem i interfejsem
`Powitajacy` z dwiema implementacjami.

### Definicja z dokumentacją i wszystkie użycia

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
gopls definition main.go:13:14 | sed "s|$PWD/||"
gopls references main.go:8:6 | sed "s|$PWD/||" | sort
# oczekiwane: main.go:8:6-15: defined here as func Powitanie(imie string) string
# oczekiwane: Powitanie zwraca powitanie po polsku.
# oczekiwane: main.go:13:14-23
# oczekiwane: main_test.go:6:5-14
```

Przed zmianą sygnatury zawsze `references` — test w osobnym pliku też jest znajdowany.

### Zmiana nazwy w całym module

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
gopls rename -l main.go:8:6 Powitaj | sed "s|$PWD/||" | sort
gopls rename -w main.go:8:6 Powitaj
grep -h 'Powitaj\b' main.go main_test.go | sed 's/^\s*//'
go build ./... && go test -count=1 ./... | cut -c1-2
# oczekiwane: main.go
# oczekiwane: main_test.go
# oczekiwane: // Powitaj zwraca powitanie po polsku.
# oczekiwane: if Powitaj("Ola") == "" {
# oczekiwane: ok
```

Kolejność: `rename -l` (pliki) → `-d` (diff) → `-w` → `go build` i testy. Zmienia się też komentarz
dokumentacyjny, ale nie nazwa testu `TestPowitanie` — to osobny identyfikator. Pliki za tagami budowania są
niewidoczne bez `GOFLAGS=-tags=…` (szczegóły w `references/zaawansowane.md`).

### Implementacje interfejsu i spis symboli

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
gopls implementation interfejs.go:4:2 | sed "s|$PWD/||" | sort
gopls symbols main.go
# oczekiwane: interfejs.go:13:18-25
# oczekiwane: interfejs.go:9:15-22
# oczekiwane: Powitanie Function 8:6-8:15
```

Go nie ma słowa `implements`, więc `implementation` to jedyny pewny sposób policzenia typów do dostosowania
po zmianie metody interfejsu.

### check zwraca 0 przy błędach, imports dopisuje pakiet

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
printf 'package main\n\nimport (\n\t"os"\n)\n' > problem.go
gopls check problem.go | sed "s|$PWD/||"; echo "kod=${PIPESTATUS[0]}"
printf 'package main\n\nfunc Duze(s string) string {\n\treturn strings.ToUpper(s)\n}\n' > b.go
gopls imports -d b.go | grep '^+import'
# oczekiwane: problem.go:4:2-6: "os" imported and not used
# oczekiwane: kod=0
# oczekiwane: +import "strings"
```

`gopls check` służy do podglądu, nie do kontroli. `gopls imports` zna `go.mod`, więc przy pakietach
zewnętrznych wybiera właściwy moduł tam, gdzie `goimports` zgaduje ze wspólnej pamięci.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `column is beyond end of line`, `no identifier found` | zła kolumna (np. od 0) | liczenie od 1, `workspace_symbol` albo `plik:#bajt` |
| `not a function` przy `signature` | pozycja wewnątrz argumentu | nazwa funkcji albo nawias |
| `could not import X (no required module provides package …)` | brak zależności w `go.mod` | `go mod tidy` |
| `could not import` między własnymi modułami | brak `go.work` | `go work init ./lib ./app` |
| `references` i `rename` pomijają kod | pliki z `//go:build tag` | `GOFLAGS=-tags=tag gopls …` |
| linie z MCP przesunięte o 1 | MCP liczy od 0, CLI od 1 | przeliczaj przy łączeniu wyników |
| `dial unix /run/user/…/gopls-…-daemon` | `-remote=auto` bez demona | bez `-remote` albo `gopls mcp` |

## Pliki paczki

- `scripts/modul-probny.sh` — zakłada moduł próbny z funkcją, testem i interfejsem.
- `references/zaawansowane.md` — pełna lista poleceń, `codeaction` (wydzielenie funkcji, fillStruct),
  `codelens`, tagi budowania, `go.work`, serwer MCP z narzędziami `go_*`, wydajność; czytaj przy refaktoryzacji
  wykraczającej poza zmianę nazwy albo przy podłączaniu gopls do agenta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gopls` · danaco-id-0724 · plik `SKILL.md`
