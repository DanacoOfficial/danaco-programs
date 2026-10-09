---
name: goimports
description: "goimports (golang.org/x/tools v0.50.0) na serwerze Danaco: formatuje kod Go jak gofmt i dopisuje brakujące oraz usuwa nieużywane importy, grupując je (biblioteka standardowa, zewnętrzne, własny moduł z -local); -l do CI (kod 0, sprawdzaj pustość), -d podgląd, -w zapis, stdin z -srcdir. Zawiera pułapki: math/rand zamiast crypto/rand i text/template zamiast html/template, przypadkowe moduły ze wspólnego GOMODCACHE (tu lepszy gopls imports), pliki generowane nie są pomijane, ./... nie działa. Sięgaj, gdy pada: brakujący import Go, imported and not used, uporządkuj importy, goimports."
---

# goimports (golang.org/x/tools v0.50.0) — formatowanie Go i porządek w importach

`goimports` robi to samo formatowanie co `gofmt`, a dodatkowo **dopisuje brakujące importy, usuwa
nieużywane i układa je w grupy**: najpierw biblioteka standardowa, potem pakiety spoza niej, a z `-local`
własny moduł w osobnej, trzeciej grupie. Agent po edycji logiki uruchamia jedno polecenie zamiast
ręcznie poprawiać listę importów.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`) w module
testowym `danaco.pl/przyklad` w `$TMPDIR/rozb/gi/mod` i na źródłach `net/http` biblioteki standardowej.

## Do czego służy i kiedy sięgać

- po edycji kodu Go, gdy przybyły albo zniknęły wywołania z innych pakietów;
- przy błędzie kompilacji `"os" imported and not used` albo `undefined: strings`;
- żeby ujednolicić kolejność i grupy importów w repozytorium (`-local` dla własnego modułu);
- w CI i hookach jako kontrola, że pliki są sformatowane i mają poprawne importy (`goimports -l`).

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Co robi | Różnica wobec goimports |
|---|---|---|
| `gofmt` (w Go 1.26.0) | tylko format | nie dopisuje ani nie usuwa importów; na `net/http` 0,08 s wobec 0,73 s goimports |
| `gopls imports` / `gopls format` (skill `gopls`) | to samo przez serwer języka | **zna wymagania z `go.mod`**: dla `yaml.Marshal` dopisał `gopkg.in/yaml.v3`, gdzie goimports się mylił (przepis 6) |
| `golangci-lint` 2.13.2 | lint (może uruchamiać formatery) | szerszy zakres, wolniejszy; goimports to szybka pojedyncza poprawka |
| `go vet`, `go build` | poprawność | goimports nie gwarantuje, że kod się skompiluje |
| `deadcode` | martwe funkcje | goimports usuwa tylko nieużywane importy |
| `bramka` | dla Go `go vet` i `go test` | formatu nie sprawdza; `goimports -l` dodaj do hooka albo CI |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/goimports` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/goimports` |
| Wersja | brak `--version`; `go version -m $(readlink -f $(command -v goimports))` → `go1.26.0`, `mod golang.org/x/tools v0.50.0` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, status „dziala”, zweryfikowano 2026-09-29, wywołanie `goimports -w -local github.com/danaco/faktury .` |
| Środowisko Go | `GOROOT=/danaco-nexus/danaco-programs/kod/go/go`, `GOPATH=/danaco-nexus/danaco-cache/go`, `GOMODCACHE=/danaco-nexus/danaco-cache/go-mod` (wspólna pamięć modułów; od 01.10.2026 zapisywalna dla grupy `programy-zapis`) |

## Pliki tymczasowe i pamięć podręczna

- goimports nie tworzy pamięci podręcznej. Z `-w` nadpisuje pliki źródłowe, a bez niego pisze na stdout.
- Do znajdowania pakietów skanuje `GOROOT/src`, bieżący moduł i pamięć modułów (log `-v`: `scanning
  /danaco-nexus/danaco-programs/kod/go/go/src … in 6.7ms`). Przy wspólnej pamięci serwera widzi moduły, których
  projekt nie używa, co prowadzi do błędnych importów (przepis 6).
- Próby rób w `$TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, nie w `~`.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-l` | lista plików różnych od wyniku goimports; **kod wyjścia zawsze 0**, jeśli nie ma błędu składni |
| `-d` | diff (`diff -u plik.go.orig plik.go`) zamiast zapisu |
| `-w` | zapis w miejscu |
| `-local PREFIKS[,PREFIKS]` | importy z tym przedrostkiem idą do osobnej grupy za zewnętrznymi |
| `-format-only` | tylko format, bez dodawania i usuwania importów (grupowanie zostaje) |
| `-srcdir KATALOG\|PLIK` | przy czytaniu ze stdin rozwiązuj importy tak, jakby plik leżał tutaj |
| `-e` | wszystkie błędy składni, nie tylko pierwsze 10 |
| `-v` | log rozwiązywania importów (polecenia `go env`, `go list -m`, skanowane katalogi) |
| `-cpuprofile`, `-memprofile`, `-trace` | profilowanie samego narzędzia |
| argumenty | pliki i katalogi (rekurencyjnie); **bez argumentów czyta stdin** |

Kody wyjścia (sprawdzone): 0 przy sukcesie, także gdy `-l` coś wypisał. 2 przy błędzie składni
(`skladnia.go:3:11: expected ')', found '{'`) i przy nieistniejącej ścieżce (`stat ./...: no such file
or directory`).

## Przepisy krok po kroku

Na początku ustaw środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh && . /etc/profile.d/51-danaco-cache.sh`.
Moduł testowy ma `go.mod` z `module danaco.pl/przyklad` i pakiet `pakiet/` ze stałą `X`.

### 1. Które pliki wymagają poprawy

```bash
goimports -l .
test -z "$(goimports -l .)" || { echo "Uruchom: goimports -w ." >&2; exit 1; }
```

`goimports -l .` wypisał `brakujacy.go`, `kolejnosc.go` i `uzycie.go`, ale zakończył się **kodem 0**.
W CI i hookach sprawdzaj pustość wyniku, jak w drugiej linii. Katalog `.` jest przeszukiwany rekurencyjnie.

### 2. Brakujący import z biblioteki standardowej

```bash
printf 'package main\n\nfunc Brak() string { return strings.TrimSpace(" x ") }\n' > brakujacy.go
goimports -d brakujacy.go
```

Diff dodał `import "strings"` z pustymi liniami wokół. `gofmt -d` na tym pliku nie pokazuje różnic,
bo nie sprawdza kompletności importów.

### 3. Kolejność i grupy

Plik miał importy w kolejności `"strings"`, `"danaco.pl/przyklad/pakiet"`, `"fmt"`. Po `goimports -d`:

```go
import (
	"fmt"
	"strings"

	"danaco.pl/przyklad/pakiet"
)
```

Biblioteka standardowa trafiła na górę alfabetycznie, a reszta do osobnej grupy za pustą linią.
`-local danaco.pl` dałby tu ten sam wynik, bo nie ma importów z innych modułów. Różnica pojawia się
przy mieszance: zewnętrzne (np. `gopkg.in/yaml.v3`) idą w drugiej grupie, a własne (`danaco.pl/…`)
w trzeciej.

### 4. Import pakietu z własnego modułu

```bash
printf 'package main\n\nfunc Uzycie() string { return pakiet.X }\n\nfunc main() {}\n' > uzycie.go
goimports -d uzycie.go
```

Dodany został `import "danaco.pl/przyklad/pakiet"`. goimports czyta `go.mod` od pliku w górę i sam znajduje
pakiety modułu. `-local` wpływa tylko na grupę, a nie na to, czy import zostanie znaleziony.

To samo działa w zewnętrznym pakiecie testowym. Plik `pakiet/pakiet_test.go` z `package pakiet_test`,
`func TestX(t *testing.T)` i odwołaniem do `pakiet.X` dostał dwie grupy: `"testing"` oraz, po pustej
linii, `"danaco.pl/przyklad/pakiet"`.

### 5. Niejednoznaczne nazwy: pułapka bezpieczeństwa

```bash
printf 'package main\n\nfunc Losuj() int { return rand.Intn(10) }\n\nfunc Bajty(b []byte) { rand.Read(b) }\n\nfunc Szablon() { _ = template.New("x") }\n' > niejednoznaczne.go
goimports -d niejednoznaczne.go | grep '^+\s'
```

Wynik: `+ "math/rand"` i `+ "text/template"`.

- `rand.Read` do generowania tokenów i haseł **wymaga `crypto/rand`**. `math/rand` nie jest
  kryptograficznie bezpieczny.
- Szablony HTML **wymagają `html/template`**, bo `text/template` nie escapuje HTML, co otwiera drogę
  do XSS.

W takich miejscach wpisz import ręcznie przed uruchomieniem goimports. goimports nie zmienia importu,
który już istnieje i pasuje do użycia: plik z `import "crypto/rand"` i `rand.Read(b)` nie dostał
żadnego diffu.

### 6. Pakiety spoza biblioteki standardowej: goimports zgaduje, gopls wie

```bash
printf 'package main\n\nfunc Yaml() ([]byte, error) { return yaml.Marshal(map[string]int{"a": 1}) }\n' > zewnetrzny.go
goimports -d zewnetrzny.go          # wspólny GOMODCACHE serwera: import "github.com/oasdiff/yaml"
go build ./...                       # no required module provides package github.com/oasdiff/yaml
gopls imports -d zewnetrzny.go       # import "gopkg.in/yaml.v3" (zgodnie z go.mod)
```

Ze wspólną pamięcią modułów (`/danaco-nexus/danaco-cache/go-mod` zawiera `github.com/oasdiff/yaml@v0.1.1`) goimports
wybrał przypadkowy moduł z pamięci, a kompilacja się nie udała. Po `go get gopkg.in/yaml.v3@v3.0.1`
z prywatnym `GOMODCACHE` goimports nie dodał niczego: log `-v` pokazał „module gopkg.in/yaml.v3 has
not been downloaded and will be ignored”. `gopls imports` w obu konfiguracjach dopisał poprawny
`gopkg.in/yaml.v3`.

Zasady:

- importy spoza biblioteki standardowej dopisuj ręcznie albo przez `gopls imports -w`;
- potem `go mod tidy` (z zapisywalnym `GOMODCACHE`, skill `gopls`, przepis 13);
- goimports zostaw do porządkowania i biblioteki standardowej.

### 7. Zapis wielu plików naraz

```bash
goimports -w -local danaco.pl .
goimports -l .        # pusto
```

Jedno wywołanie obsługuje cały katalog. Przy repozytoriach z kodem generowanym zawęź listę plików
(przepis 9).

### 8. Samo formatowanie

```bash
goimports -format-only -d plik.go
```

Przydaje się, gdy import ma zostać nietknięty (np. import z efektem ubocznym `_ "…"` albo świadomie
nietypowa lista), a chcesz formatu i grup. Na `net/http` trwało to 0,46 s wobec 0,73 s pełnego trybu
i 0,08 s `gofmt`.

### 9. Pliki generowane NIE są pomijane

```bash
printf '// Code generated by narzedzie; DO NOT EDIT.\n\npackage main\n\nfunc Gen() string { return strings.ToLower("X") }\n' > wygenerowany.go
goimports -d wygenerowany.go         # + import "strings"
```

Nagłówek `// Code generated … DO NOT EDIT.` nie powstrzymał zmiany. Kodu z `protoc`, `sqlc` czy
`mockgen` nie przepuszczaj przez `goimports -w`. Listę plików przygotuj tak:

```bash
goimports -w $(grep -rL --include='*.go' '^// Code generated .* DO NOT EDIT\.$' .)
```

### 10. `./...` nie działa

```bash
goimports -l ./...     # stat ./...: no such file or directory (kod 2)
goimports -l .         # poprawnie, rekurencyjnie
```

goimports i gofmt działają na plikach, a nie na wzorcach pakietów polecenia `go`.

### 11. Stdin i `-srcdir` (fragmenty kodu, edytory, potoki)

```bash
echo 'package main; func F() { fmt.Println() }' | goimports
echo 'package main; func F() string { return pakiet.X }' | goimports -srcdir "$PWD/uzycie.go"
```

Pierwsze polecenie wypisało sformatowany kod z `import "fmt"`. Drugie, dzięki `-srcdir`, rozwiązało
`pakiet` jako `danaco.pl/przyklad/pakiet`, choć kod przyszedł ze stdin. **Bez argumentów i bez
przekierowania** goimports czeka na stdin w terminalu. Zawsze podawaj plik, katalog albo potok.

### 12. Plik z tagiem budowania

```go
//go:build linux

package main

func Wyjdz() { os.Exit(0) }
```

`goimports -d` dodał `import "os"` pod klauzulą `package`, a linia `//go:build` została nad nią
nietknięta. Ręczne wstawienie importu przed `//go:build` psuje ograniczenie budowania.

### 13. Co zostaje, a co znika z bloku importów

```go
import (
	_ "embed" // osadzanie plików
	. "fmt"
	str "strings"
	"os"
	"time" // czas lokalny
)

func main() { Println(time.Now()) }
```

`goimports -d` usunął nieużywane `str "strings"` (import z aliasem) i `"os"`. Zostawił import pusty
`_ "embed"`, import z kropką `. "fmt"` (użyty przez `Println`) oraz komentarze przy liniach importu.
Importy `_` wykonują kod inicjalizujący pakietu (sterowniki baz danych, `embed`, formaty obrazów), więc
goimports ich nie rusza.

### 14. Katalog vendor jest sprawdzany

```bash
goimports -l .                                                       # także vendor/przyklad.com/lib/lib.go
goimports -l $(find . -name '*.go' -not -path './vendor/*')          # tylko własny kod
```

W projekcie z `vendor/` `goimports -l .` zgłosił też źle sformatowany plik zależności. Cudzego kodu
nie formatuj, bo przy następnym `go mod vendor` zmiany i tak znikną. Wyklucz katalog tak jak wzorzec
lefthook (`exclude: ["vendor/**"]`).

### 15. cgo: `import "C"` zostaje osobno

```go
package main

// #include <stdlib.h>
import "C"

func Wolna() { C.free(nil); fmt.Println("x") }
```

goimports dopisał `import "fmt"` jako osobną deklarację **pod** `import "C"`. Komentarz z preambułą
C, który musi stać bezpośrednio nad `import "C"`, został nietknięty. Nie łącz tych importów ręcznie
w jeden blok.

### 16. Dwa pakiety o tej samej nazwie: aliasy tylko ręcznie

```go
import "crypto/rand"

func Oba(b []byte) int { rand.Read(b); return mrand.Intn(5) }
```

goimports nie dodał niczego dla `mrand`, bo nie zgaduje aliasów. Wpisz `mrand "math/rand"` sam. Ta sama
zasada dotyczy par `html/template`/`text/template` oraz `crypto/rand`/`math/rand` (przepis 5).
Nierozpoznany identyfikator nie spowalnia pracy: plik z `nieznany.Zrob()` zajął 0,02 s bez żadnej
zmiany.

### 17. Tylko zmienione pliki, z przeglądem przed zapisem

```bash
git add -N nowa.go                                      # nowe pliki widoczne dla git diff
zmienione=$(git diff --name-only --diff-filter=ACMR -- '*.go')
goimports -d $zmienione | less                           # przegląd
goimports -d $zmienione | patch -p0                      # albo: goimports -w $zmienione
go build ./...
```

W repozytorium testowym lista objęła `main.go` (dopisane `strconv.Itoa`) i nowy `nowa.go`
(`strings.Repeat`). Po `goimports -w` `go build ./...` przeszedł. Diff z `-d` ma nagłówki
`plik.go.orig`/`plik.go`, więc `patch -p0` stosuje go bez zmian. Sprawdzone na `importy2.go`: po łatce
`goimports -l` był pusty. (Do 30.09.2026, gdy wspólna pamięć modułów była tylko do odczytu, `go build`
wypisywał przy tym ostrzeżenie `go: writing stat cache: … permission denied` — bez wpływu na wynik.)

### 18. Surowszy format w CI: `golangci-lint fmt`

```yaml
# .golangci.yml
version: "2"
formatters:
  enable: [gofumpt, goimports]
  settings:
    goimports:
      local-prefixes: [danaco.pl]
```

```bash
golangci-lint fmt --diff     # kod 1, gdy są zmiany
golangci-lint fmt            # zapis
```

golangci-lint 2.13.2 ma wbudowane formatery `gofmt`, `gofumpt`, `goimports`, `gci`, `golines` i `swaggo`
(domyślnie wyłączone; lista: `golangci-lint formatters`). Z konfiguracją powyżej `--diff` w 0,21 s
przeniósł `danaco.pl/trzeci/pakiet` do osobnej grupy za `fmt`, a gofumpt zamienił `var x = 1` na
`x := 1`. **W przeciwieństwie do `goimports -l` zakończył się kodem 1**, więc nadaje się wprost do
bramki. Osobnych binarek `gofumpt`, `gci` ani `golines` na serwerze nie ma.

### 19. Czego goimports nie robi, a co robi „przy okazji”

```bash
goimports -l upr.go        # pusto
gofmt -s -l upr.go         # upr.go: []P{P{X: 1}, P{X: 2}} → []P{{X: 1}, {X: 2}}
goimports -l crlf.go       # crlf.go (plik z końcami linii CRLF)
goimports -w crlf.go && file crlf.go    # crlf.go: ASCII text (już LF)
```

goimports nie ma opcji `-s`, więc uproszczenia `gofmt -s` (zbędne nazwy typów w literałach, `s[a:len(s)]`)
wymagają osobnego kroku `gofmt -s -w` albo formatera `gofumpt` w golangci-lint. Końce linii CRLF
z plików edytowanych w Windows goimports zamienia na LF, tak jak gofmt, więc taki plik pojawia się na
liście `-l`, choć „nic w nim nie zmieniano”.

### 20. Diagnoza: dlaczego import się nie dodał

```bash
goimports -v -d plik.go 2>&1 | grep -E 'scanning|scanned|has not been downloaded|skipping|fixImports'
```

Log `-v` pokazuje kolejne kroki:

- `go env -json GO111MODULE GOFLAGS … GOMODCACHE …` odczytuje konfigurację;
- `go list -m -e -json ...` wypisuje moduły;
- `scanning /danaco-nexus/danaco-programs/kod/go/go/src` (około 7 ms) przeszukuje bibliotekę standardową;
- `scanning <moduł>` przeszukuje bieżący moduł.

Linie `module X has not been downloaded and will be ignored` i `skipping nonexistent directory` znaczą,
że goimports nie widzi danej zależności. Wtedy dopisz import sam albo użyj `gopls imports` (przepis 6).
Brak nowych linii w diffie przy znanym pakiecie zwykle oznacza, że nazwa pakietu różni się od ostatniego
członu ścieżki (np. `gopkg.in/yaml.v3` to pakiet `yaml`), a moduł nie jest widoczny.

### 21. Jeden skrypt dla całego projektu

```bash
#!/bin/bash
# formatuj-go.sh [KATALOG] — goimports + gofmt -s dla własnego kodu modułu (bez vendor i plików generowanych)
set -euo pipefail
cd "${1:-.}"
modul=$(go list -m)
mapfile -t pliki < <(find . -name '*.go' -not -path './vendor/*' -print0 | xargs -0 -r grep -L '^// Code generated .* DO NOT EDIT\.$')
[ "${#pliki[@]}" -eq 0 ] && { echo "brak plików Go"; exit 0; }
goimports -w -local "$modul" "${pliki[@]}"
gofmt -s -w "${pliki[@]}"
go vet ./...
echo "sformatowano ${#pliki[@]} plików modułu $modul"
```

`shellcheck` nie zgłosił uwag. Na module z nowym plikiem `nowa.go` (`strings.Repeat` bez importu)
skrypt wypisał `sformatowano 3 plików modułu danaco.pl/trzeci` i zakończył się kodem 0, a plik dostał
`import "strings"`. Plik z nagłówkiem `// Code generated … DO NOT EDIT.` został pominięty (import
niedodany). Ponieważ był celowo zepsuty, `go vet` zatrzymał skrypt komunikatem
`vet: ./gen.go:5:12: undefined: fmt` i kodem 1. Nazwa modułu dla `-local` pochodzi z `go list -m`.

## Integracja z innymi programami serwera

- **Hook i CI:** `test -z "$(goimports -l .)"` → `go vet ./...` → `go build ./...` → `go test ./...` (albo
  `gotestsum`) → `golangci-lint run`. Wzorzec `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` ma zadanie
  `format-go` z `glob: "*.go"`, `exclude: ["vendor/**"]`, `run: "{sciezka} goimports -w {staged_files}"`
  i `stage_fixed: true`. Poprawia pliki przy commicie i dodaje je ponownie do indeksu. Pliki generowane
  wyklucz tam dodatkowym wzorcem `exclude`.
- **Edytory i agenci:** `gopls` używa tej samej logiki przy „Organize Imports”, ale z wiedzą
  o `go.mod`. Przy importach zewnętrznych wybieraj gopls.
- **Po `-w`:** `go build ./...` natychmiast ujawnia zły albo niezadeklarowany import (przepisy 5–6).

## Wydajność

- `net/http` (112 plików): goimports 0,73 s i 51 MB, `-format-only` 0,46 s, `gofmt` 0,08 s. Koszt
  bierze się z indeksowania pakietów przy każdym uruchomieniu.
- Pojedynczy plik to milisekundy (`zewnetrzny.go`: 0,02 s).
- W hooku podawaj tylko zmienione pliki (`{staged_files}`), a nie całe repozytorium.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI przechodzi, choć pliki są źle sformatowane | `-l` zwraca 0 | `test -z "$(goimports -l .)"` |
| `stat ./...: no such file or directory` | wzorzec pakietów zamiast ścieżki | `.` albo katalog |
| proces wisi | brak argumentów, czeka na stdin | podaj plik albo katalog |
| `math/rand` zamiast `crypto/rand`, `text/template` zamiast `html/template` | zgadywanie po nazwie | import ręcznie przed goimports (przepis 5) |
| `no required module provides package github.com/oasdiff/yaml` | goimports wziął moduł ze wspólnej pamięci | `gopls imports`, import ręcznie i `go mod tidy` (przepis 6) |
| goimports nic nie dodaje dla pakietu zewnętrznego | log `-v`: „has not been downloaded and will be ignored” | jak wyżej |
| zmieniony plik z nagłówkiem `DO NOT EDIT` | goimports nie pomija generowanych plików | wyklucz je z listy (przepis 9) |
| `expected ')', found '{'`, kod 2 | błąd składni | popraw składnię; `-e` pokazuje wszystkie błędy |
| brak różnicy po `-local` | brak importów zewnętrznych do oddzielenia | to poprawne; efekt widać przy mieszance |
| zmieniony kod w `vendor/` | `-l .` i `-w .` wchodzą do vendor | lista plików bez `./vendor/*` (przepis 14) |
| `undefined: mrand` mimo goimports | aliasów się nie zgaduje | import z aliasem wpisany ręcznie (przepis 16) |
| `go: writing stat cache: … permission denied` przy `go build` | konto bez zapisu do wspólnego `GOMODCACHE` (spoza grupy `programy-zapis`) | ostrzeżenie bez skutków; własny `GOMODCACHE` je usuwa |

## Checklista

- [ ] Importy `crypto/rand` i `html/template` (i inne niejednoznaczne) wpisane świadomie.
- [ ] Importy spoza biblioteki standardowej dodane przez `gopls imports` albo ręcznie, a `go.mod`
  uporządkowany `go mod tidy`.
- [ ] `goimports -w -local <moduł>` na plikach nie-generowanych, potem `goimports -l` pusty.
- [ ] `go build ./...`, `go vet ./...` i testy przechodzą.
- [ ] W CI sprawdzana jest pustość `goimports -l`, a nie kod wyjścia.

## Ścieżka nauki

1. **Podstawy:** `-l`, `-d`, `-w`, różnica względem `gofmt` (przepisy 1–2, 7).
2. **Grupy:** `-local`, kolejność, `-format-only` (przepisy 3, 8).
3. **Rozwiązywanie importów:** własny moduł, niejednoznaczności, moduły zewnętrzne i gopls, diagnoza
   `-v` (przepisy 4–6, 20).
4. **Automatyzacja:** CI, hooki, pliki generowane, stdin z `-srcdir`, tagi budowania (przepisy 9–12).
5. **Przypadki szczególne:** importy `_` i `.`, vendor, cgo, aliasy (przepisy 13–16).
6. **Praca zespołowa:** tylko zmienione pliki, przegląd diffu, `golangci-lint fmt` w CI, `gofmt -s`
   i CRLF, skrypt dla projektu (przepisy 17–19, 21).

## Licencja

goimports należy do `golang.org/x/tools` (moduł v0.50.0) i jest wydany na licencji **BSD-3-Clause**,
tak jak kompilator Go. Użycie komercyjne jest wolne, a formatowany kod niczego nie dziedziczy.
