---
name: go
description: "Kompiluje, testuje i uruchamia programy Go 1.26 oraz zarządza modułami: go build, run, test z -race, -cover i benchmarkami, go vet, go mod tidy, go get, go work, go doc, kompilacja krzyżowa przez GOOS i GOARCH, wersja w binarce przez -ldflags -X. Używaj zawsze, gdy zadanie dotyczy projektu Go: budowa, testy, wyścigi danych, pokrycie, zależności w go.mod, binarka dla Windows, ARM albo macOS, błąd permission denied w pamięci modułów, toolchain not available, także gdy użytkownik pisze tylko „zbuduj to”, „uruchom testy” w repozytorium z go.mod."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0718
  program: go
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.26.0"
---

# go — kompilator, testy i moduły Go

Polecenie `go` znasz; ten plik podaje stan serwera (wspólne pamięci podręczne, toolchain), sprawdzone
wzorce i pułapki, które na współdzielonym serwerze kosztują najwięcej czasu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `go` → `/danaco-nexus/danaco-programs/bin/go` → GOROOT `/danaco-nexus/danaco-programs/code/go/go` |
| wersja | `go version go1.26.0 linux/amd64`; `go mod init` wpisuje `go 1.25.0` (minimalna wersja języka) |
| GOCACHE | `/danaco-nexus/danaco-cache/build/go-build` — wspólny, ciepła kompilacja trwa ułamek sekundy |
| GOMODCACHE | `/danaco-nexus/danaco-cache/packages/go-mod` — wspólny, zapisywalny dla grupy `danaco-programs-users-access` |
| GOPATH | `/danaco-nexus/danaco-cache/packages/go` |
| GOENV | `~/.config/go/env` (plik konta; `go env -w` zmienia ustawienia wszystkich sesji konta) |
| inne | `GOPROXY=https://proxy.golang.org,direct`, `GOTOOLCHAIN=auto`, `CGO_ENABLED=1` |

Zmienne pamięci ustawia `/etc/profile.d/51-danaco-cache.sh`. Sesja bez nich (serwer aplikacji, `env -i`)
pisze do `~/.cache/go-build` i `~/go` i dostaje odmowę zapisu — wczytaj plik: `. /etc/profile.d/51-danaco-cache.sh`.

## Kiedy co innego

| Zadanie | Program |
|---|---|
| samo formatowanie | `gofmt` |
| formatowanie z dopisaniem i usunięciem importów | `goimports` |
| szeroki lint (wiele analizatorów naraz) | `golangci-lint`; pojedynczo `staticcheck`, `nilaway` |
| martwy kod | `deadcode` |
| debugowanie | `dlv`; profil CPU i pamięci — `pprof` |
| porównanie benchmarków | `benchstat` |
| definicje, odwołania, zmiana nazw | `gopls` |
| wydanie z archiwami, sumami i paczkami | `goreleaser` |
| testy tylko pakietów dotkniętych zmianą | `danaco-quality-check` |

## Zasady pracy na współdzielonym serwerze

- Ogranicz równoległość: `go build -p 4`, `go test -p 4`, a testom `GOMAXPROCS=4`. Przy dużym obciążeniu
  serwera mniej równoległych kompilacji kończy się szybciej (zmierzone: `-p 32` 9,2 s, `-p 4` 5,1 s).
- Nie uruchamiaj `go clean -cache` ani `go clean -modcache` — pamięci są wspólne dla wszystkich kont.
- W skryptach ustawiaj `GOTOOLCHAIN=local`: przy `auto` plik `go.mod` z nowszą wersją każe pobrać inny
  toolchain z sieci, zamiast od razu zgłosić błąd.
- Binarki i próby trzymaj w katalogu projektu albo w `$TMPDIR`, nigdy w `~`.

## Przepisy

### Moduł od zera: vet, build z wersją, testy z pokryciem

```bash przepis
go mod init przyklad.pl/app >/dev/null 2>&1
cp "$SKILL_DIR"/assets/main.go "$SKILL_DIR"/assets/main_test.go .
go vet ./... && go build -p 4 -trimpath -ldflags '-X main.Wersja=1.4.2' -o app . && ./app
go test -p 4 -count=1 -cover ./... | sed 's/[0-9.]*s//'
# oczekiwane: Suma: 6 wersja 1.4.2
# oczekiwane: coverage: 80.0% of statements
```

`-X` ustawia zmienną typu `string` bez zmiany kodu (w CI wstaw `$(git describe --tags)`). `-trimpath`
usuwa ścieżkę katalogu budowania z binarki — używaj go w wydaniach. `-count=1` wyłącza pamięć wyników
testów; bez niego niezmieniony pakiet pokaże `(cached)`.

### go vet łapie błąd formatu

```bash przepis
go mod init przyklad.pl/vet >/dev/null 2>&1
printf 'package main\n\nimport "fmt"\n\nfunc main() { fmt.Printf("%%d\\n", "tekst") }\n' > zle.go
go vet ./... 2>&1 || echo "kod=$?"
# oczekiwane: format %d has arg "tekst" of wrong type string
# oczekiwane: kod=1
```

`go test` uruchamia tylko podzbiór analiz vet; pełne `go vet ./...` przed testami łapie więcej.

### Detektor wyścigów danych

```bash przepis
# limit: 300
go mod init przyklad.pl/wyscig >/dev/null 2>&1
cp "$SKILL_DIR"/assets/wyscig_test.go .
go test -count=1 ./... | tail -1 | cut -c1-2
GOMAXPROCS=4 go test -race -count=1 ./... > race.txt 2>&1 || grep -m1 -o 'WARNING: DATA RACE' race.txt
# oczekiwane: ok
# oczekiwane: WARNING: DATA RACE
```

Bez `-race` test przechodzi — wyścig wykrywa tylko instrumentacja. `-race` wymaga cgo i spowalnia testy
kilkukrotnie: uruchamiaj go w pełnym przebiegu przed wydaniem, nie przy każdym zapisie.

### Kompilacja krzyżowa i informacje o binarce

```bash przepis
go mod init przyklad.pl/krzyz >/dev/null 2>&1
printf 'package main\n\nfunc main() { println("ok") }\n' > main.go
for c in windows/amd64 linux/arm64 darwin/arm64; do
  GOOS=${c%/*} GOARCH=${c#*/} go build -p 4 -o app-${c%/*}-${c#*/} . && file -b app-${c%/*}-${c#*/} | cut -d, -f1
done
go build -o app . && go version -m app | grep -E 'path|GOARCH='
# oczekiwane: PE32+ executable for MS Windows
# oczekiwane: ELF 64-bit LSB executable
# oczekiwane: Mach-O 64-bit arm64 executable
# oczekiwane: path	przyklad.pl/krzyz
```

Czyste Go nie potrzebuje kompilatora C dla celu. Projekt z cgo buduj z `CGO_ENABLED=0` albo z `CC="zig cc -target …"`.
`go version -m` pokazuje moduły, ustawienia budowania i dane gita wbudowane w binarkę — tak sprawdzisz,
z czego zbudowano binarkę klienta.

### Zależność ze wspólnej pamięci bez sieci

```bash przepis
go mod init przyklad.pl/tekst >/dev/null 2>&1
cat > main.go <<'EOF'
package main

import (
	"fmt"

	"golang.org/x/text/cases"
	"golang.org/x/text/language"
)

func main() { fmt.Println(cases.Title(language.Polish).String("zażółć gęślą jaźń")) }
EOF
GOPROXY=off GOFLAGS=-mod=mod go get golang.org/x/text@v0.22.0 2>&1 | tail -1
GOPROXY=off go build -p 4 -o t . && ./t
# oczekiwane: Zażółć Gęślą Jaźń
```

`GOPROXY=off` gwarantuje, że build nie sięga do sieci — to test „czy projekt zbuduje się offline”. Nowy moduł
spoza pamięci pobierze zwykłe `go mod tidy`; trafia on do wspólnej pamięci i kolejne konta mają go bez sieci.
`go.sum` zawsze trafia do repozytorium.

### Za nowy go.mod: GOTOOLCHAIN=local

```bash przepis
go mod init przyklad.pl/tc >/dev/null 2>&1
printf 'package main\n\nfunc main() {}\n' > main.go
sed -i 's/^go 1\.25\.0$/go 1.99/' go.mod
GOTOOLCHAIN=local go build . 2>&1 || echo "kod=$?"
# oczekiwane: requires go >= 1.99 (running go 1.26.0; GOTOOLCHAIN=local)
# oczekiwane: kod=1
```

Przy `GOTOOLCHAIN=auto` ten sam build próbuje pobrać `go1.99.0` z sieci. Nowszy Go instaluje administrator.

## Ilustracje (bez uruchamiania)

```bash
go test -run '^$' -bench . -benchmem -count=6 ./... > nowe.txt     # benchmarki do benchstat
go test -coverprofile="$TMPDIR/c.out" ./... && go tool cover -func="$TMPDIR/c.out" | tail -1
go work init ./lib ./cmd            # kilka lokalnych modułów bez replace w go.mod; GOWORK=off wyłącza
go doc -cmd -u . Suma               # dokumentacja w pakiecie main wymaga -cmd
go list -m all; go mod why -m golang.org/x/text
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `mkdir /danaco-nexus/danaco-cache/packages/go-mod/…: permission denied` | konto spoza grupy `danaco-programs-users-access` albo stary `GOMODCACHE` w sesji | `go env GOMODCACHE`; awaryjnie `GOMODCACHE=/danaco-nexus/danaco-cache/accounts/$USER/go-mod GOFLAGS=-modcacherw` |
| go pisze do `~/go` lub `~/.cache` | sesja bez zmiennych serwera | `. /etc/profile.d/51-danaco-cache.sh` |
| `go: downloading go1.XX` / `toolchain not available` | `go.mod` wymaga nowszego Go | `GOTOOLCHAIN=local`; obniż wymaganie albo poproś administratora |
| testy `(cached)` mimo zmiany danych zewnętrznych | pamięć wyników testów | `go test -count=1` |
| binarki nie da się debugować w `dlv` | build z `-ldflags '-s -w'` | buduj bez tych flag, do debugowania `-gcflags=all='-N -l'` |
| `go doc . Funkcja` nic nie pokazuje | pakiet `main` | `go doc -cmd -u . Funkcja` |
| serwer zwalnia przy buildzie | domyślnie wszystkie 32 rdzenie | `-p 4`, `GOMAXPROCS=4` |

## Pliki paczki

- `assets/main.go`, `assets/main_test.go` — mały moduł z funkcją `Suma` i testem; kopiuj, gdy potrzebujesz próbnego projektu.
- `assets/wyscig_test.go` — test z celowym wyścigiem danych do sprawdzenia `-race`.

Pełna kontrola przed wydaniem, od najszybszego kroku: `test -z "$(gofmt -l .)"` → `go vet ./...` →
`go build ./...` → `go test -race ./...` → `golangci-lint run` → `deadcode ./...`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `go` · danaco-id-0718 · plik `SKILL.md`
