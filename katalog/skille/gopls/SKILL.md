---
name: gopls
description: "gopls 0.23.0 na serwerze Danaco: serwer języka Go (LSP) z pełnym CLI, czyli definition z dokumentacją, references, implementation, call_hierarchy, rename -d/-w w całym module, check, symbols, workspace_symbol, imports, format, codeaction (wydzielenie funkcji, brakujący import), codelens (uruchomienie testu), oraz serwer MCP (gopls mcp) z 8 narzędziami go_*. Zawiera pułapki: check zwraca 0 przy błędach, MCP liczy linie od 0. Sięgaj, gdy pada: gdzie jest zdefiniowane, kto wywołuje, zmień nazwę w Go, refaktoryzacja Go, gopls, LSP Go."
---

# gopls 0.23.0 — serwer języka Go z pełnym CLI i serwerem MCP

`gopls` to oficjalny serwer języka Go (LSP), z którego korzystają edytory. Te same funkcje ma też jako
zwykłe polecenia wiersza poleceń: `definition`, `references`, `implementation`, `call_hierarchy`,
`rename` (w całym module), `check`, `symbols`, `workspace_symbol`, `format`, `imports` oraz akcje
refaktoryzacji (`codeaction`). Agent może więc badać kod Go bez edytora. Dostępny jest również jako
serwer MCP (`gopls mcp`).

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`): na module
testowym `$TMPDIR/rozb/gopls/mod` (pliki `main.go`, `main_test.go`, `interfejs.go`) i na źródłach
biblioteki standardowej Go.

## Do czego służy i kiedy sięgać

- **Gdzie coś jest zdefiniowane i kto tego używa:** `definition` (z komentarzem dokumentacyjnym),
  `references`, `call_hierarchy`, `implementation`. Wynik jest dokładniejszy niż `grep`, bo pomija
  komentarze i napisy, a rozróżnia metody o tej samej nazwie.
- **Bezpieczna zmiana nazwy** w całym module, łącznie z testami i komentarzem dokumentacyjnym
  (`rename -d`, a po sprawdzeniu `-w`).
- **Refaktoryzacja:** wydzielenie funkcji albo zmiennej, dodanie brakującego importu, wypełnienie
  struktury (`codeaction`).
- **Orientacja w nieznanym repozytorium:** `symbols` (spis pliku), `workspace_symbol` (szukanie
  w module), `stats`.
- **Narzędzie dla agenta przez MCP:** 8 narzędzi, m.in. `go_search`, `go_symbol_references`,
  `go_rename_symbol`, `go_diagnostics` i `go_package_api`.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Do czego | Różnica wobec gopls |
|---|---|---|
| `go build`, `go vet`, `go test` | kompilacja, podstawowa analiza, testy | dają kod wyjścia do bramki; `gopls check` zwraca 0 **nawet przy błędzie** (przepis 2) |
| `golangci-lint` 2.13.2 | dziesiątki linterów stylu i jakości | gopls nie zastępuje lintowania |
| `goimports` (`/danaco-nexus/danaco-programs/kod/go/narzedzia/goimports`) | format i importy w potoku | szybszy do samego formatowania; `gopls imports` robi to samo w ramach sesji |
| `deadcode` | nieosiągalne funkcje w całym programie od `main` | gopls pracuje na symbolach, nie na grafie całego programu |
| `dlv` | debugowanie w trakcie działania | gopls analizuje kod statycznie |
| `rg`, `grep` | tekst | gopls rozumie typy: `references` Sprintf w bibliotece standardowej dało 1357 trafień bez komentarzy i napisów |
| skill `serwery-jezyka-lsp` | serwery LSP innych języków | gopls to serwer dla Go z tej samej rodziny |
| `bramka` | zestaw kontroli projektu, dla Go `go vet` i `go test` | gopls nie jest częścią bramki; to narzędzie do pracy z kodem, nie do bramkowania |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/gopls` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/gopls` (obok `deadcode`, `dlv`, `goimports`, `gotestsum`) |
| Wersja | `gopls version` → `golang.org/x/tools/gopls v0.23.0`; Go `go1.26.0 linux/amd64` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, status „dziala”, zweryfikowano 2026-09-29, wywołanie `gopls references internal/faktura/licz.go:42:6` |
| Środowisko Go | `GOCACHE=/danaco-nexus/danaco-cache/go-build`, `GOPATH=/danaco-nexus/danaco-cache/go`, `GOMODCACHE=/danaco-nexus/danaco-cache/go-mod` — wspólny, zapisywalny dla grupy `programy-zapis` (od 01.10.2026) |
| Wymagania | `go` w PATH, bo gopls wywołuje polecenie `go` przy ładowaniu pakietów |

## Pliki tymczasowe i pamięć podręczna

- **Pamięć podręczna gopls** leży w `$XDG_CACHE_HOME/gopls`, czyli `/danaco-nexus/danaco-cache/konta/admin/xdg/gopls`.
  Na module testowym miała 5 MB, a po zapytaniach do biblioteki standardowej 69 MB. Inne miejsce
  wskazuje zmienna `GOPLSCACHE` (`gopls stats` pokazuje ją jako `"GOPLSCACHE": ""`). Pamięć można
  usunąć; odbuduje się sama.
- **Moduły zależności:** wspólny `GOMODCACHE` jest od 01.10.2026 zapisywalny dla kont grupy
  `programy-zapis`, więc `go mod tidy` pobiera nowe zależności wprost (sprawdzone 02.10.2026). Dopóki
  zależności nie ma w `go.mod`/pamięci, `gopls check` zgłasza „could not import … (no required module
  provides package …)” — najpierw `go mod tidy`. Jeśli ustawiasz własny `GOMODCACHE` (konto spoza grupy),
  **ta sama wartość musi być w środowisku `go` i `gopls`**.
- `gopls rename`, `format`, `imports` i `codeaction` z `-w` zmieniają pliki źródłowe. `-preserve` zostawia
  kopie oryginałów obok. Bez `-w` wynik trafia na stdout i nic nie jest zapisywane.
- Logi i profile tylko na żądanie: `-logfile`, `-profile.cpu` i podobne. Zapisuj je w `$TMPDIR`.

## Przegląd poleceń

Pozycje podaje się jako `plik:linia:kolumna`, **licząc od 1**, albo jako `plik:#przesunięcie_w_bajtach`.
Zakres: `plik:5:2-7:3`. Kolumnę najłatwiej odczytać z `cat -n plik` albo wyznaczyć skryptem (przepis 18). W Go wcięcie to tabulator liczony
jako 1 znak. Wyniki zawierają ścieżki bezwzględne; w przykładach niżej skrócono je do nazw plików.

| Polecenie | Działanie | Czas na module testowym |
|---|---|---|
| `check [-severity=hint/info/warning/error] plik` | diagnostyka pliku (domyślnie od `warning`) | 1,1 s |
| `definition poz` | deklaracja i komentarz dokumentacyjny | 1,10 s |
| `references poz` | wszystkie użycia w module, także w testach | 0,12 s |
| `implementation poz` | typy implementujące interfejs albo interfejsy typu | 0,12 s |
| `call_hierarchy poz` | kto wywołuje i kogo wywołuje | 1,13 s |
| `highlight poz`, `prepare_rename poz` | wystąpienia w pliku, czy zmiana nazwy jest możliwa | 1,1 s |
| `signature poz` | sygnatura funkcji; pozycja na nazwie albo nawiasie, nie w argumencie | — |
| `symbols plik` | spis symboli pliku z pozycjami | 0,08 s |
| `workspace_symbol ZAPYTANIE` | dopasowanie przybliżone w całym module | — |
| `rename [-d/-l/-w/-preserve] poz NOWA` | zmiana nazwy we wszystkich plikach | — |
| `format`, `imports [-d/-l/-w]` | gofmt i porządek importów | — |
| `codeaction [-kind=…] [-title=…] [-exec] [-d/-w] plik[:zakres]` | lista i wykonanie akcji (quickfix, refactor.extract.function, refactor.inline, fillStruct…) | — |
| `codelens [-exec] plik[:linia] ["run test"]` | soczewki, np. uruchomienie testu | 1,10 s (test) |
| `execute KOMENDA 'JSON'` | niestabilne komendy LSP, np. `gopls.add_import` | — |
| `folding_ranges`, `links`, `semtok` | zakresy zwijania, linki, tokeny semantyczne | — |
| `stats [-anon]` | JSON ze statystykami workspace'u; przy okazji zapełnia pamięć podręczną | — |
| `mcp [-mcp.listen=…]` | serwer MCP na stdin albo pod adresem | — |
| `serve`, `-listen=…`, `-remote=…` | serwer LSP, demon współdzielony | — |
| `api-json`, `licenses`, `version`, `help POLECENIE` | informacje | — |

## Przepisy krok po kroku

Na początku ustaw środowisko:

```bash
. /danaco-nexus/danaco-programs/katalog/sciezki.sh && . /etc/profile.d/51-danaco-cache.sh
export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp
```

W `main.go` linia 8 to `func Powitanie(imie string) string {`, a linia 13 to `fmt.Println(Powitanie("Ala"))`.

### 1. Definicja z dokumentacją

```bash
gopls definition main.go:13:14
```

```text
main.go:8:6-15: defined here as func Powitanie(imie string) string
Powitanie zwraca powitanie po polsku.
```

Jedno polecenie zwraca miejsce definicji i opis. W bibliotece standardowej `gopls definition print.go:237:6`
w katalogu `src/fmt` trwało 1,56 s.

### 2. Diagnostyka pliku i pułapka kodu wyjścia

```bash
printf 'package main\n\nimport (\n\t"os"\n)\n' > problem.go
gopls check problem.go; echo "kod=$?"
```

Wynik: `problem.go:4:2-6: "os" imported and not used` i **`kod=0`**. `gopls check` nadaje się do
podglądu, ale nie do bramki. Do bramki używaj `go vet ./...` i `go build ./...`.

`check` uruchamia też analizatory w stylu `go vet`. Dla `fmt.Printf("%d\n", "tekst")` zgłosił
`analiza.go:6:14-16: fmt.Printf format %d has arg "tekst" of wrong type string`. Domyślny próg to
`warning`. Z `-severity=hint` doszły podpowiedzi modernizacji, np.
`analiza.go:5:12-23: interface{} can be replaced by any`.

### 3. Wszystkie użycia przed zmianą sygnatury

```bash
gopls references main.go:8:6
```

```text
main.go:13:14-23
main_test.go:6:12-21
```

Test w osobnym pliku też został znaleziony, a zapytanie trwało 0,12 s. W bibliotece standardowej
`references` dla `fmt.Sprintf` zwróciło 1357 pozycji w 5,0–5,1 s przy 330–430 MB RAM.

### 4. Zmiana nazwy w całym module

```bash
gopls rename -l main.go:8:6 Powitaj    # które pliki się zmienią
gopls rename -d main.go:8:6 Powitaj    # diff
gopls rename -w main.go:8:6 Powitaj && go build ./... && go test ./...
```

`-l` wypisało `main.go` i `main_test.go`. Diff zmienił definicję, wywołanie w `main()`, wywołanie w teście
**i komentarz dokumentacyjny** (`// Powitaj zwraca powitanie po polsku.`). Nazwa testu `TestPowitanie`
została bez zmian, bo to osobny identyfikator. Popraw ją osobnym `rename`, jeśli trzeba.
`prepare_rename poz` sprawdza wcześniej, czy w danym miejscu zmiana nazwy jest możliwa.

### 5. Hierarchia wywołań

```bash
gopls call_hierarchy main.go:8:6
```

Wynik: `caller[0]` to funkcja `main` (`main.go:13:14-23`), `caller[1]` to `TestPowitanie`
(`main_test.go:6:12-21`), a `callee[0]` to `Sprintf` w `/danaco-nexus/danaco-programs/kod/go/go/src/fmt/print.go:237:6-13`.
To pokazuje ryzyko zmiany: ile miejsc woła funkcję i od czego ona zależy.

### 6. Implementacje interfejsu

```bash
gopls implementation interfejs.go:5:2    # metoda Powiedz() w interface Powitajacy
```

Wynik: `interfejs.go:10:15-22` (`Polski.Powiedz`) i `interfejs.go:14:18-25` (`Angielski.Powiedz`)
w 0,12 s. Go nie ma słowa `implements`, więc to jedyny pewny sposób sprawdzenia, ile typów trzeba
dostosować po zmianie metody interfejsu.

### 7. Orientacja w pliku i module

```bash
gopls symbols main.go
gopls workspace_symbol Powit
```

`symbols` (0,08 s) zwrócił `Wersja Variable 5:5-5:11`, `Powitanie Function 8:6-8:15` i
`main Function 12:6-12:10`. `workspace_symbol Powit` znalazł przybliżone dopasowania w całym module:
`Powitanie`, `Powitajacy` (Interface), `TestPowitanie`, `Powitajacy.Powiedz` (Method) i dalsze.

### 8. Sygnatura w miejscu wywołania

```bash
gopls signature main.go:13:14    # Powitanie(imie string) string
gopls signature main.go:13:25    # gopls: …: not a function
```

Pozycja musi wskazywać nazwę funkcji albo nawias. Wnętrze argumentu (literał `"Ala"`) daje `not a function`
i wypisuje pomoc.

### 9. Import dodany automatycznie

```bash
printf 'package main\n\nfunc Duze(s string) string {\n\treturn strings.ToUpper(s)\n}\n' > brak_importu.go
gopls imports -d brak_importu.go
gopls codeaction brak_importu.go
```

Diff dodał `import "strings"`. `codeaction` wypisał m.in. `edit "Add import: \"strings\"" [quickfix]`,
`edit "Organize Imports" [source.organizeImports]` i `command "Split package \"main\""`.
`gopls imports -w` albo `gopls codeaction -kind=quickfix -exec -w` zapisze zmianę.

### 10. Wydzielenie funkcji

```bash
gopls codeaction -kind=refactor.extract suma.go:5:2-7:3
gopls codeaction -kind=refactor.extract.function -exec -diff suma.go:5:2-7:3
```

Dla pętli sumującej w liniach 5–7 lista pokazała `command "Extract function" [refactor.extract.function]`.
Wykonanie z `-diff` utworzyło `newFunction(a []int, s int) int` i wstawiło wywołanie
`s = newFunction(a, s)`. Potem nadaj funkcji sensowną nazwę przez `gopls rename`. Inne rodzaje akcji to
`refactor.extract.variable` i `refactor.extract.constant`, `refactor.inline.call`,
`refactor.rewrite.fillStruct`, `refactor.rewrite.invertIf` i `refactor.rewrite.removeUnusedParam`.

### 11. Uruchomienie testu przez codelens

```bash
gopls codelens main_test.go                          # main_test.go:5: "run test" [gopls.run_tests]
gopls codelens -exec main_test.go:5 "run test"       # Info: all tests passed (1,10 s)
```

Pozwala uruchomić pojedynczy test wskazany pozycją. W CI zostań przy `go test` albo `gotestsum`.

### 12. Formatowanie z podglądem

```bash
gopls format -d zle.go
```

Plik `func  zle ( ){` z niewciętym ciałem został przepisany do `func zle() {` z tabulatorami. To odpowiednik
`gofmt -d`. Przy samym formatowaniu całego repozytorium szybszy jest `gofmt -l -w .` albo `goimports`.

### 13. Projekt z zależnością zewnętrzną

```bash
go mod tidy
gopls check main.go
gopls definition main.go:10:19
```

Przed `go mod tidy` `gopls check` zgłasza „could not import …”. Po nim (0,12 s) `check` jest czysty, a
`definition` na `uuid.NewString` wskazuje plik `…/go-mod/github.com/google/uuid@v1.6.0/version4.go:21:6-15`
razem z opisem funkcji — gopls przechodzi także do kodu zależności. (Do 30.09.2026 wspólna pamięć modułów
była tylko do odczytu i ten przepis wymagał prywatnego `GOMODCACHE`; od 01.10.2026 nie jest to potrzebne.)

### 14. gopls jako serwer MCP dla agenta

```bash
cd /sciezka/modulu && gopls mcp        # „Listening for MCP messages on stdin...”
```

Po `initialize` serwer (`"name":"gopls","version":"v1.0.0"`) udostępnia 8 narzędzi. Wymagane argumenty:

| Narzędzie | Argumenty |
|---|---|
| `go_workspace` | brak |
| `go_search` | `query` |
| `go_file_context` | `file` |
| `go_package_api` | `packagePaths` |
| `go_symbol_references` | `file`, `symbol` |
| `go_rename_symbol` | `file`, `symbol`, `new_name` |
| `go_diagnostics` | `files` (opcjonalnie) |
| `go_vulncheck` | `dir`, `pattern` (opcjonalnie) |

Wynik próby wywołań:

- `go_symbol_references` z `{"file":"…/main.go","symbol":"Powitanie"}` zwrócił opis „The object has
  3 references” z treścią linii.
- `go_search` z `{"query":"Powiedz"}` wypisał `Polski.Powiedz`, `Angielski.Powiedz` i
  `Powitajacy.Powiedz`.

Uwaga: **MCP podaje linie od 0**. Definicja z linii 8 była opisana jako „line 7”, a CLI liczy od 1.
`-mcp.listen=localhost:0` uruchamia serwer pod adresem sieciowym (eksperymentalne).

### 15. Statystyki workspace'u

```bash
gopls stats -anon > stats.json
```

Wynik (JSON): `GoplsVersion v0.23.0`, `GoVersion go1.26.0`, `InitialWorkspaceLoadDuration 60 ms`, 639 plików
w widoku, sterta około 114 MB. `-anon` ukrywa nazwy plików i ścieżki, więc nadaje się do zgłoszeń błędów.

### 16. Pliki z tagami budowania

```bash
gopls references main.go:8:6                             # 2 trafienia
GOFLAGS=-tags=integracja gopls references main.go:8:6    # 3 trafienia
```

Plik z `//go:build integracja` jest dla gopls niewidoczny, dopóki tag nie trafi do `GOFLAGS`. Bez tagu
`references` pominęło wywołanie w `integracja_test_helper.go:5:42-51`, z tagiem je znalazło. Przed
zmianą nazwy w projekcie z tagami (`integration`, `e2e`, platformy) uruchom `rename -d` z każdym zestawem
tagów albo przejrzyj pliki `//go:build` ręcznie. Ten sam `GOFLAGS` musi mieć `go build` i `go test`.

### 17. Kilka modułów naraz: go.work

```bash
go work init ./lib ./app
(cd lib && gopls references lib.go:4:6)
```

Bez `go.work` moduł `app` z `require przyklad/lib v0.0.0` dał `could not import przyklad/lib (no required
module provides package "przyklad/lib")`. Po `go work init` plik `go.work` zawierał `use (./app ./lib)`.
Wtedy `references` funkcji `Podatek` z katalogu `lib` znalazło użycie w `app/main.go:9:31-38`, a
`go run .` w `app` wypisało `23`. Dla gopls workspace'em jest katalog z `go.work` albo `go.mod`
najbliższy wskazanemu plikowi.

### 18. Pozycja symbolu bez ręcznego liczenia kolumn

```bash
poz=$(gopls workspace_symbol Powitanie | awk '$2=="Powitanie" && $3=="Function" {sub(/-[0-9]+$/,"",$1); print $1; exit}')
gopls references "$poz"
off=$(grep -bo 'func Powitanie' main.go | cut -d: -f1)
gopls references "main.go:#$((off+5))"
```

`workspace_symbol` wypisuje `…/main.go:8:6-15 Powitanie Function`. Po obcięciu końca zakresu powstaje
pozycja `…/main.go:8:6`, a `references` z nią zwróciło te same dwa trafienia co przy ręcznie
wpisanej pozycji. Druga droga to przesunięcie w bajtach: `grep -bo` dał 89, a po dodaniu 5 znaków
słowa `func` ze spacją wyszło 94. `main.go:#94` dało ten sam wynik. W skryptach agenta to pewniejsze niż liczenie
kolumn z tabulatorami. Przy znakach wielobajtowych przed szukanym miejscem działają bajty, bo tak
liczą oba narzędzia.

## Integracja z innymi programami serwera

- **Bezpieczna refaktoryzacja:** `gopls references` → `gopls rename -d` → `-w` → `go build ./...` →
  `go vet ./...` → `gotestsum` albo `go test ./...` → `golangci-lint run`.
- **Nieznane repozytorium:** `gopls stats`, `symbols` na kluczowych plikach, `workspace_symbol` dla nazw
  z zadania, `call_hierarchy` na funkcjach do zmiany, `deadcode` dla martwego kodu.
- **Wyniki do skryptów:** format `plik:linia:kolumna-kolumna` jest stały. Przykład:
  `gopls references … | cut -d: -f1 | sort | uniq -c` (liczba użyć w każdym pliku).
- **Edytory i agenty:** `gopls serve` dla LSP, `gopls mcp` dla agentów (przepis 14).

## Wydajność

- Każde polecenie CLI to nowy proces. Większość poleceń na małym module trwała 0,08–0,12 s (`symbols`,
  `references`, `implementation`), a `check`, `definition`, `call_hierarchy`, `highlight` i
  `prepare_rename` około 1,1 s. Seria zapytań w pętli sumuje te czasy.
- Duży workspace: `references` w bibliotece standardowej 5,0–5,1 s i 330–430 MB RAM, `definition`
  1,56 s i 170 MB.
- **Demon współdzielony nie pomaga CLI:** `gopls -listen="unix;$TMPDIR/gopls.sock"` z klientem
  `-remote="unix;…"` dał te same 1,1 s na `check`. `-remote=auto` w sesji Claude kończy się błędem
  `dial unix /run/user/1001/gopls-…-daemon.admin: connect: no such file or directory`. Przy wielu
  zapytaniach lepszy jest jeden długo działający `gopls mcp` albo `gopls serve`.
- Pamięć podręczna w `$XDG_CACHE_HOME/gopls` przyspiesza kolejne ładowania tego samego kodu.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `column is beyond end of line` / `no identifier found` | zła kolumna (np. liczenie od 0) | `cat -n`, liczenie od 1, tabulator jako 1 znak |
| `gopls: …: not a function` przy `signature` | pozycja wewnątrz argumentu | nazwa funkcji albo nawias (przepis 8) |
| `could not import X (no required module provides package …)` | brak zależności w `go.mod` albo nie da się jej pobrać | `go mod tidy` z zapisywalnym `GOMODCACHE` (przepis 13) |
| `mkdir /danaco-nexus/danaco-cache/go-mod/…: permission denied` | konto spoza grupy `programy-zapis` (grupa ma zapis od 01.10.2026) | `id`; awaryjnie `export GOMODCACHE=/danaco-nexus/danaco-cache/konta/$USER/go-mod` dla `go` i `gopls` |
| błąd w `gopls check`, a skrypt przeszedł | `check` zwraca 0 przy diagnostykach | bramka na `go vet` i `go build` |
| `rename` nie zmienił nazwy testu | `TestX` to osobny identyfikator | drugi `rename` |
| linie z MCP przesunięte o 1 | MCP liczy od 0, CLI od 1 | przeliczaj przy łączeniu wyników |
| `dial unix /run/user/1001/gopls-…: connect: no such file` | `-remote=auto` nie uruchomił demona | bez `-remote` albo `gopls mcp` |
| wynik pokazuje zmiany, ale pliki są bez zmian | `rename` bez `-w` wypisuje tylko wynik | `-d` do podglądu, `-w` do zapisu |
| wolne pierwsze zapytanie w dużym repozytorium | budowanie pamięci podręcznej | `gopls stats` na start zapełnia pamięć |
| `references` i `rename` pomijają część kodu | pliki z `//go:build tag` | `GOFLAGS=-tags=…` (przepis 16) |
| `could not import przyklad/lib` między własnymi modułami | brak `go.work` | `go work init ./lib ./app` (przepis 17) |

## Checklista

- [ ] `go mod tidy` wykonane — gopls nie widzi zależności spoza `go.mod`.
- [ ] Pozycje odczytane z `cat -n`, liczone od 1.
- [ ] Przed `rename -w` sprawdzone `references`, `rename -l` i `rename -d`.
- [ ] Po zmianach `go build ./...`, `go vet ./...` i testy przechodzą. `gopls check` nie jest bramką.
- [ ] Wyniki z MCP przeliczone na linie od 1 przy łączeniu z CLI.
- [ ] Pliki `-preserve` i tymczasowe moduły testowe usunięte po pracy.

## Ścieżka nauki

1. **Nawigacja:** `definition`, `references`, `symbols`, `workspace_symbol` (przepisy 1, 3, 7).
2. **Zrozumienie zależności:** `call_hierarchy`, `implementation`, `signature` (przepisy 5, 6, 8).
3. **Zmiany:** `rename -l/-d/-w`, `imports`, `format` (przepisy 4, 9, 12).
4. **Refaktoryzacja:** `codeaction` z rodzajami `refactor.*`, `codelens` (przepisy 10–11).
5. **Środowisko:** `GOMODCACHE`, pamięć podręczna gopls, `stats`, tagi budowania, `go.work`
   (przepisy 13 i 15–17).
6. **Automatyzacja:** `gopls mcp` z narzędziami `go_*`, `execute` i `api-json` (przepis 14).
   Dokumentacja funkcji: `https://go.dev/gopls/features`.

## Licencja

gopls należy do `golang.org/x/tools` i jest wydany na licencji **BSD-3-Clause**. `gopls licenses`
zaczyna się od „gopls is made available under the following BSD-style license” i wypisuje licencje
dołączonych bibliotek. Użycie komercyjne jest wolne, a kod analizowanego projektu niczego nie dziedziczy.
