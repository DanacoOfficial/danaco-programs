---
name: go
description: "Go 1.26.0 na serwerze Danaco (GOROOT /danaco-nexus/danaco-programs/kod/go/go) z gofmt — kompilacja i uruchamianie (build, run), testy z pokryciem, detektorem wyścigów i benchmarkami, go vet, moduły (mod init/tidy/get, list -m, graph, work), go doc, kompilacja krzyżowa (GOOS/GOARCH: Windows, ARM, macOS), wstrzykiwanie wersji przez -ldflags -X. Wspólna pamięć kompilacji /danaco-nexus/danaco-cache/go-build (zapisywalna) i modułów /danaco-nexus/danaco-cache/go-mod (wspólna, zapisywalna dla grupy programy-zapis). Sięgaj po ten skill przy „budowa i testy projektu Go (go build ./..., go test ./...)”, „testy z detektorem wyścigów i pokryciem (go test -race -cover)”, „porządki w zależnościach go.mod (go mod tidy)”, „binarka Go na Windows albo ARM”, „formatowanie kodu Go (gofmt -s -w .)”, „permission denied w go-mod”."
---

# Go 1.26.0 — kompilator, testy, moduły i gofmt

Dystrybucja Go w `/danaco-nexus/danaco-programs/kod/go/go` (polecenia `go`, `gofmt` w PATH). Pamięci podręczne są
wspólne w `/danaco-nexus/danaco-cache` — kompilacja powtórna trwa ułamek sekundy — ale katalog modułów jest tylko do
odczytu, co zmienia sposób dodawania nowych zależności (przepis 3).

## 1. Do czego służy i kiedy go używać

- **Budowa i testy projektów Go**: `go build ./...`, `go test ./...`, `go vet ./...` — także przez `bramka`
  (testy tylko pakietów dotkniętych zmianą).
- **Jakość testów**: pokrycie (`-cover`, `-coverprofile`), wyścigi (`-race`), benchmarki (`-bench`).
- **Zależności**: `go mod tidy`, `go get moduł@wersja`, `go list -m all`, `go mod graph`, obszary robocze `go work`.
- **Wydania**: binarki dla innych systemów (`GOOS`/`GOARCH`), wersja w binarce (`-ldflags -X`), mniejsza
  binarka (`-s -w`).
- **Formatowanie**: `gofmt -l/-d/-w/-s`, mechaniczne przepisywanie wyrażeń `gofmt -r`.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Formatowanie z porządkowaniem importów | `goimports` (dopisuje i usuwa importy) |
| Szeroki lint (setki reguł) | `golangci-lint`, `staticcheck` |
| Podatności w zależnościach i kodzie | `govulncheck` |
| Martwy kod | `deadcode` |
| Debugowanie | `dlv` (Delve) |
| Czytelny raport testów w CI | `gotestsum` |
| Testy mutacyjne | `go-mutesting`, `bramka --jakosc` |
| Definicje, odwołania, zmiana nazw | `gopls` (LSP i CLI) |
| Testy dotknięte zmianą w repozytorium | `bramka` (sekcja 6) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenia | `go`, `gofmt` → `/danaco-nexus/danaco-programs/kod/go/go/bin/` (katalog w PATH z `sciezki.sh`) |
| Wersja | `go version` → `go version go1.26.0 linux/amd64` |
| GOROOT | `/danaco-nexus/danaco-programs/kod/go/go` |
| GOCACHE | `/danaco-nexus/danaco-cache/go-build` (`admin:programy-zapis`, setgid, zapisywalny; ok. 892 MB) |
| GOMODCACHE | `/danaco-nexus/danaco-cache/go-mod` (`admin:programy-zapis`, setgid + ACL grupy — **zapisywalny** dla kont `admin`, `agent`, `danaco-nexus`; stan 02.10.2026; m.in. `golang.org/x/{text,sys,sync,mod,image}`, `gopkg.in`, `fyne.io`, `github.com/…`) |
| GOPATH | `/danaco-nexus/danaco-cache/go` (wspólny, zapisywalny) |
| Ustawienia | zmienne z `/etc/profile.d/51-danaco-cache.sh`; `GOENV=~/.config/go/env`, telemetria `local` w `~/.config/go/telemetry` |
| GOPROXY / GOSUMDB / GOTOOLCHAIN | `https://proxy.golang.org,direct` / `sum.golang.org` / `auto` |
| CGO | `CGO_ENABLED=1` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`: `go` (wywołanie `go vet ./... && go test -race -cover ./... && go build -o bin/app ./cmd/app`) i `gofmt` (`gofmt -s -l .`) |

## 3. Pliki tymczasowe i pamięć podręczna

- **Sesja bez zmiennych serwera** (np. uruchomiona przez serwer aplikacji Claude) nie ma `GOCACHE`/`GOMODCACHE` —
  go użyje wtedy `~/.cache/go-build` i `~/go` (dom zamknięty do zapisu). Wczytaj je:
  `. /etc/profile.d/51-danaco-cache.sh`.
- **Nowe moduły** trafiają do wspólnej pamięci (od 01.10.2026 zapisywalnej dla grupy `programy-zapis`;
  wcześniej była tylko do odczytu i stare instrukcje kazały ustawiać `GOMODCACHE` konta — to już niepotrzebne).
  Sprawdzone 02.10.2026: `go mod tidy` z nowym `github.com/rs/xid` pobrał moduł do `/danaco-nexus/danaco-cache/go-mod` w 0,15 s.
  Pliki modułów Go zapisuje tylko do odczytu (`dr-xr-sr-x`) — nie usuwaj ich ręcznie; moduły już obecne działają
  bez sieci (`GOPROXY=off`, przepis 4).
- `GOCACHE` wspólny dla kont przyspiesza kompilację (zimna 5,2 s → ciepła 0,16 s); nie czyść go bez potrzeby
  (`go clean -cache` usuwa go wszystkim).
- Binarki i próby w katalogu projektu (`bin/`) albo w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`); nie w `~`.

## 4. Przegląd opcji i podkomend

| Polecenie | Najważniejsze opcje |
|---|---|
| `go build [-o PLIK] [pakiety]` | `-ldflags '-X pakiet.Zmienna=wartość -s -w'`, `-trimpath`, `-race`, `-tags`, `-v`, `-x` |
| `go run .` | kompilacja do katalogu tymczasowego i uruchomienie |
| `go test [pakiety]` | `-run WZORZEC`, `-v`, `-count=1` (bez pamięci wyników), `-cover`, `-coverprofile=c.out`, `-race`, `-bench WZORZEC -benchmem`, `-json`, `-short`, `-timeout` |
| `go vet [pakiety]` | analiza: `Printf`, nieosiągalny kod, kopiowanie blokad, błędne tagi struktur… |
| `go mod init/tidy/download/graph/why/edit` | zarządzanie `go.mod`/`go.sum` |
| `go get moduł@wersja` | dodanie lub zmiana wersji zależności |
| `go list -m all`, `go list -deps ./...`, `go list -f '{{…}}'` | drzewo modułów, pakiety, szablony |
| `go work init/use/sync` | kilka modułów w jednym obszarze roboczym |
| `go doc [-short] [-all] PAKIET[.SYMBOL]` | dokumentacja z komentarzy |
| `go env [-w]`, `go version -m BINARKA` | ustawienia, moduły wbudowane w binarkę |
| `go clean -cache/-testcache/-modcache` | czyszczenie pamięci (wspólnej!) |
| `gofmt -l/-d/-w/-s/-r 'wzorzec -> zamiennik'` | formatowanie, uproszczenia, przepisywanie wyrażeń |

Zmienne: `GOOS`, `GOARCH`, `CGO_ENABLED`, `GOFLAGS`, `GOPROXY`, `GOTOOLCHAIN`, `GOMODCACHE`, `GOCACHE`.
Kody wyjścia: `go test`/`go vet` → 1 przy błędzie; `gofmt -l` zawsze 0 (wynik to lista plików).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/go` (moduł `przyklad.pl/app` z funkcją `Suma` i testami).

### Przepis 1. Moduł od zera: vet, build, run, test

```bash
mkdir app && cd app && go mod init przyklad.pl/app       # go.mod z linią "go 1.25.0"
go vet ./... && go build -o bin/app . && ./bin/app && go test -cover ./...
```

Wynik (1,0 s): `Suma: 6`, `ok przyklad.pl/app 0.010s coverage: 50.0% of statements`. `go mod init` w Go 1.26
wpisał do `go.mod` wersję języka `1.25.0` — minimalna wymagana wersja, nie wersja kompilatora.

### Przepis 2. Wersja w binarce i mniejszy plik

```bash
go build -ldflags '-X main.Wersja=1.4.2 -s -w' -o bin/app . && ./bin/app --wersja    # 1.4.2
```

`-X` ustawia zmienną typu `string` (tu `var Wersja = "dev"` w pakiecie `main`) bez zmiany kodu — w CI wstawiaj
numer z tagu (`$(git describe --tags)`). `-s -w` usuwa tablice symboli i informacje debugowe (binarka 1,6 MB),
ale takiej binarki nie zdebugujesz w `dlv`.

### Przepis 3. Nowa zależność

```bash
printf 'package main\nimport ("fmt"; "github.com/rs/xid")\nfunc main(){ fmt.Println(len(xid.New().String())) }\n' > main.go
go mod tidy          # go: found github.com/rs/xid in github.com/rs/xid v1.6.0 — 0,15 s, kod 0
go run .             # 20
```

Sprawdzone 02.10.2026: moduł trafił do wspólnej pamięci (`/danaco-nexus/danaco-cache/go-mod/github.com/rs/xid@v1.6.0`,
grupa `programy-zapis`), więc kolejne konta i projekty mają go bez sieci. Przed dodaniem zależności sprawdź
licencję i utrzymanie (`go list -m -json`, strona modułu); `go.sum` zawsze do repozytorium.

### Przepis 4. Zależność ze wspólnej pamięci bez sieci

```bash
mkdir tekst && cd tekst && go mod init przyklad.pl/tekst
# main.go: cases.Title(language.Polish).String("zażółć gęślą jaźń")
GOPROXY=off go get golang.org/x/text@v0.40.0 && GOPROXY=off go build -o t . && ./t     # Zażółć Gęślą Jaźń
```

Moduły obecne w `/danaco-nexus/danaco-cache/go-mod` (sprawdź `ls /danaco-nexus/danaco-cache/go-mod/golang.org/x`) dodasz bez sieci i bez
zapisu. `GOPROXY=off` gwarantuje, że build nie sięgnie do internetu — dobry test „czy projekt zbuduje się offline”.

### Przepis 5. go vet łapie błąd formatu

```bash
printf 'package main\nimport "fmt"\nfunc zle(){fmt.Printf("%%d\\n","tekst")}\n' > zle.go
go vet ./...; echo $?
```

Wynik: `zle.go:3:24: fmt.Printf format %d has arg "tekst" of wrong type string`, kod 1. `go test` uruchamia podzbiór
analiz vet automatycznie, ale pełne `go vet ./...` przed testami łapie błędy szybciej.

### Przepis 6. Formatowanie: lista, różnice, zapis, uproszczenia

```bash
printf 'package main\nfunc  Zle( a int)int{\nreturn a}\n' > brzydki.go
gofmt -l .               # brzydki.go
gofmt -d brzydki.go      # diff: func Zle(a int) int { return a }
gofmt -s -w brzydki.go && gofmt -l .      # pusto — plik poprawiony
```

`gofmt -l` zwraca kod 0 także przy niesformatowanych plikach — w CI sprawdzaj, czy wynik jest pusty:
`test -z "$(gofmt -l .)"`. `-s` dodatkowo upraszcza kod (np. zbędne typy w literałach).

### Przepis 7. Mechaniczna zmiana wyrażeń (`gofmt -r`)

```bash
printf 'package main\nvar y = []int{1,2}[0:len([]int{1,2})]\n' > r.go
gofmt -r 'a[b:len(a)] -> a[b:]' r.go       # var y = []int{1, 2}[0:]
```

Pojedyncze litery w regule to dowolne wyrażenia. Do większych refaktoryzacji: `gopls rename`, `ast-grep`
(Go jest wśród języków, uwaga na wzorce `pakiet.Funkcja(...)` — skill `ast-grep`).

### Przepis 8. gofmt bez argumentów czeka na stdin

```bash
timeout 5 gofmt; echo $?                 # 0 — w sesji agenta stdin to /dev/null, więc kończy się od razu
timeout 5 sh -c 'sleep 10 | gofmt'; echo $?    # 124 — przy otwartym stdin czeka
```

Samo `gofmt` formatuje stdin. W terminalu albo potoku bez końca danych zawiesza się — zawsze podawaj plik, katalog
albo `-l`.

### Przepis 9. Kompilacja krzyżowa

```bash
for c in windows/amd64 linux/arm64 darwin/arm64; do
  GOOS=${c%/*} GOARCH=${c#*/} go build -o bin/app-${c%/*}-${c#*/} . && file bin/app-${c%/*}-${c#*/}
done
```

Wynik (0,95 s łącznie): `PE32+ executable for MS Windows … x86-64`, `ELF 64-bit LSB executable, ARM aarch64`,
`Mach-O 64-bit arm64 executable`. Czyste Go nie potrzebuje kompilatorów C; projekty z cgo wymagają `CGO_ENABLED=0`
albo kompilatora dla celu (np. `zig cc` — skill `zig`).

### Przepis 10. Detektor wyścigów

```go
func TestWyscig(t *testing.T) {
	licznik := 0
	var wg sync.WaitGroup
	for i := 0; i < 50; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); licznik++ }()
	}
	wg.Wait()
}
```

```bash
go test -race -run TestWyscig ./...
```

Wynik (0,9 s): `WARNING: DATA RACE`, `--- FAIL: TestWyscig … race detected during execution of test`, `FAIL`.
Bez `-race` ten test przechodzi — wyścigi wykrywa tylko instrumentacja. `-race` wymaga cgo i wydłuża testy
kilkukrotnie; uruchamiaj go w pełnym przebiegu (CI, `bramka --pelna` z `-race` w poleceniu projektu), nie przy
każdym zapisie.

### Przepis 11. Benchmark z alokacjami

```bash
go test -run '^$' -bench . -benchmem ./...
```

Wynik: `BenchmarkSuma-32 399143732 2.592 ns/op 0 B/op 0 allocs/op`. `-run '^$'` pomija testy; sufiks `-32` to
`GOMAXPROCS` (liczba rdzeni). Na obciążonym serwerze wyniki wahają się — porównuj warianty w jednym przebiegu,
najlepiej z `-count=5` i `benchstat` (niesprawdzone).

### Przepis 12. Dokumentacja i drzewo modułów

```bash
go doc strings.Fields              # func Fields(s string) []string
go doc -cmd -short .               # pakiet main: bez -cmd go doc nic nie pokaże
go list -m all
go mod graph | head
```

`go doc` działa bez sieci i serwera. Dla pakietu `main` potrzebne jest `-cmd` (`go doc -cmd -u . Suma` →
`func Suma(liczby ...int) int`); zwykłe `go doc . Suma` w pakiecie `main` nic nie wypisało. `go mod graph` pokazał m.in. `przyklad.pl/app go@1.25.0` i
`go@1.25.0 toolchain@go1.25.0` — wymagania wersji języka i toolchaina są częścią grafu.

### Przepis 13. Wymagana nowsza wersja Go — GOTOOLCHAIN

```bash
sed -i 's/^go 1\.25\.0$/go 1.99/' go.mod
go build ./...                   # go: downloading go1.99.0 (linux/amd64) … toolchain not available
GOTOOLCHAIN=local go build ./... # go: go.mod requires go >= 1.99 (running go 1.26.0; GOTOOLCHAIN=local)
```

Przy `GOTOOLCHAIN=auto` (domyślnie) go pobiera wymagany toolchain z sieci do wspólnej pamięci modułów (dziesiątki MB,
inna wersja Go niż katalog serwera). W skryptach ustawiaj `GOTOOLCHAIN=local`: błąd jest wtedy natychmiastowy i
jednoznaczny, a nowszy Go dodaje właściciel serwera.

### Przepis 14. Pamięć kompilacji: zimna i ciepła

```bash
GOCACHE=$TMPDIR/gocache GOPROXY=off go build -o t .      # zimna: 5,20 s (41 MB pamięci)
touch main.go; GOCACHE=$TMPDIR/gocache GOPROXY=off go build -o t .   # ciepła: 0,16 s
```

Wspólny `/danaco-nexus/danaco-cache/go-build` sprawia, że zależności skompilowane przez kogokolwiek na serwerze nie kompilują
się ponownie. Osobny `GOCACHE` ma sens tylko do pomiarów albo izolacji.

### Przepis 15. Testy bez pamięci wyników i z profilem pokrycia

```bash
go test -count=1 ./...                          # wymusza uruchomienie (bez „(cached)”)
go test -coverprofile="$TMPDIR/c.out" ./... && go tool cover -func="$TMPDIR/c.out" | tail -1
```

`go test` zapamiętuje wyniki niezmienionych pakietów: drugie zwykłe uruchomienie wypisało `ok przyklad.pl/app (cached)`;
`-count=1` wymusza wykonanie i nie zapisuje wyniku do pamięci. `go tool cover -func` podał `total: (statements) 50.0%`. Profil pokrycia
zapisuj poza repozytorium; `go tool cover -html` tworzy raport HTML.

### Przepis 16. Kilka modułów naraz: go work

```bash
mkdir -p ws/lib ws/cmd
(cd ws/lib && go mod init przyklad.pl/lib)   # lib.go: func Powitanie(imie string) string
(cd ws/cmd && go mod init przyklad.pl/cmd)   # main.go: fmt.Println(lib.Powitanie("Ala"))
cd ws && go work init ./lib ./cmd && cd cmd && go run .                 # Cześć, Ala
GOWORK=off go build .      # no required module provides package przyklad.pl/lib; to add it: go get przyklad.pl/lib
```

`go.work` łączy lokalne moduły bez publikowania ich i bez `replace` w `go.mod` — wygodne przy pracy nad biblioteką
i aplikacją jednocześnie. `GOWORK=off` pokazuje, jak moduł zbuduje się sam (np. w CI po publikacji) — tu brakuje
wymaganej zależności. Plik `go.work` zwykle nie trafia do repozytorium.

### Przepis 17. Co jest w binarce i powtarzalne buildy

```bash
go build -o bin/app . && go version -m bin/app | head
for t in "" "-trimpath"; do go build $t -o b1 . && go build $t -o b2 . && cmp -s b1 b2 && echo "$t identyczne"; grep -c "$PWD" b1; done
```

`go version -m` wypisał wersję Go (`go1.26.0`), moduł i jego pseudo-wersję z commita
(`v0.0.0-20260929130205-3b24bd1f1a1b`), ustawienia budowania (`CGO_ENABLED=1`, `GOARCH=amd64`, `GOAMD64=v1`)
oraz dane gita (`vcs.revision`, `vcs.time`, `vcs.modified`) — tak sprawdzisz, z czego zbudowano binarkę klienta.
Dwa buildy z rzędu były identyczne co do bajtu, ale domyślna binarka zawierała ścieżkę katalogu budowania
(`/danaco-nexus/danaco-cache/konta/…`); z `-trimpath` — już nie. Do wydań używaj `-trimpath` (prywatność ścieżek serwera
i powtarzalność między maszynami).

### Przepis 18. Trwałe ustawienia go env — gdzie trafiają

```bash
GOENV=$TMPDIR/go/goenv go env -w GOTOOLCHAIN=local GOFLAGS=-modcacherw
cat $TMPDIR/go/goenv                      # GOFLAGS=-modcacherw / GOTOOLCHAIN=local
GOENV=$TMPDIR/go/goenv go env -u GOTOOLCHAIN
GOENV=$TMPDIR/go/goenv GOTOOLCHAIN=auto go env GOTOOLCHAIN    # auto — zmienna środowiska wygrywa z plikiem
```

`go env -w` zapisuje do pliku `GOENV` — domyślnie `~/.config/go/env` (na koncie admin plik jeszcze nie istniał;
`~/.config` pozostaje zapisywalny). Ustawienia z tego pliku działają we wszystkich sesjach konta, więc do prób
wskazuj osobny `GOENV`, a zmiany wspólne dla projektu zapisuj w jego skryptach budowania. Zmienna środowiska ma
pierwszeństwo przed wpisem w pliku; `go env -u` usuwa wpis.

## 6. Integracja z innymi programami serwera

- **`bramka`**: dla Go (`/danaco-nexus/danaco-programs/kod/bramka/bramka/jezyk_go.py`) wyznacza pakiety zależne od zmienionych
  plików (`go list -deps`), uruchamia `go vet` (gdy `[go] vet = true` w `.bramka.toml`, domyślnie tak) i `go test -json`
  tylko dla nich, z pamięcią wyników; w `--jakosc` liczy pokrycie zmienionych linii (`-coverprofile`, `-coverpkg`)
  i robi testy mutacyjne przez `-overlay`. Nie uruchamia `gofmt`, `golangci-lint` ani `-race` — te kroki dodaj do haka
  (`lefthook`) i CI.
- **Pełna bramka przed wydaniem** (od najszybszego): `test -z "$(gofmt -l .)"` → `go vet ./...` → `go build ./...` →
  `go test -race ./...` → `golangci-lint run` → `govulncheck ./...` → `deadcode ./...`.
- **`goimports`**: formatowanie z importami (po refaktoryzacji, `ast-grep -U`).
- **`dlv`**: debugowanie (binarki bez `-s -w`); **`gopls`**: nawigacja i zmiana nazw.
- **`zig`**: `CC="zig cc -target …"` przy kompilacji krzyżowej z cgo (skill `zig`).
- **`gh release`**: publikacja binarek z przepisu 9 (skill `gh`, zapis tylko na zlecenie).

## 7. Wydajność

| Pomiar (29.09.2026) | Wynik |
|---|---|
| vet + build + run + test małego modułu | 1,0 s |
| 3 binarki krzyżowe | 0,95 s |
| `go test -race` jednego testu | 0,9 s |
| build z `golang.org/x/text`: zimna / ciepła pamięć | 5,20 s / 0,16 s |
| benchmark `Suma` | 2,59 ns/op, 0 alokacji |
| zimny build z `golang.org/x/text` przy load average ok. 119: `-p 32` / `-p 4` | 9,23 s / 5,08 s — przy przeciążonym serwerze mniej równoległych kompilacji jest szybciej |

- `go build`/`go test` używają wszystkich rdzeni (`GOMAXPROCS=32`); na obciążonym serwerze ogranicz `-p 4`
  (liczba równoległych kompilacji) i `GOMAXPROCS=4` dla testów.
- Pamięć wyników testów (`(cached)`) i wspólny `GOCACHE` sprawiają, że powtórne przebiegi są prawie darmowe.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `mkdir /danaco-nexus/danaco-cache/go-mod/cache/download/…: permission denied` | konto spoza grupy `programy-zapis` albo sesja ze starym `GOMODCACHE` | `id` (grupa), `go env GOMODCACHE`; awaryjnie `GOMODCACHE=/danaco-nexus/danaco-cache/konta/$USER/go-mod GOFLAGS=-modcacherw` |
| go pisze do `~/go` albo `~/.cache` i dostaje odmowę | sesja bez zmiennych serwera | `. /etc/profile.d/51-danaco-cache.sh` |
| `toolchain not available` / pobieranie `go1.XX` | `go.mod` wymaga nowszego Go, `GOTOOLCHAIN=auto` | `GOTOOLCHAIN=local`; obniż wymaganie albo poproś o nowszy Go |
| `fmt.Printf format %d has arg … of wrong type` | błąd formatu | popraw według `go vet` |
| `WARNING: DATA RACE` | wyścig danych | synchronizacja (`sync.Mutex`, kanały, `atomic`) |
| `gofmt` „wisi” | brak argumentu, czyta stdin | podaj plik/katalog/`-l` |
| CI przepuszcza niesformatowany kod | `gofmt -l` zwraca 0 | `test -z "$(gofmt -l .)"` |
| Testy „(cached)” mimo zmiany zależności zewnętrznej | pamięć wyników | `go test -count=1` |
| Binarki nie da się debugować | zbudowana z `-s -w` | build bez tych flag |

## 9. Checklista

- [ ] Zmienne serwera wczytane (`GOCACHE`, `GOMODCACHE`, `GOPATH`); `go.sum` w repozytorium.
- [ ] `test -z "$(gofmt -l .)"`, `go vet ./...`, `go test ./...` przechodzą; przed wydaniem `-race`.
- [ ] `bramka` po każdej zmianie; `golangci-lint` i `govulncheck` w CI.
- [ ] `go.mod`/`go.sum` uporządkowane (`go mod tidy`), build offline sprawdzony (`GOPROXY=off`).
- [ ] Binarki wydań z wersją (`-ldflags -X`), dla docelowych systemów (`GOOS/GOARCH`), sprawdzone `file`.
- [ ] `GOTOOLCHAIN=local` w skryptach; na obciążonym serwerze `-p 4`.

## 10. Ścieżka nauki

1. **Podstawy.** Przepisy 1, 5, 6: moduł, build, testy, vet, gofmt.
2. **Moduły na tym serwerze.** Przepisy 3–4 i 12: wspólna pamięć modułów, build offline (`GOPROXY=off`),
   drzewo zależności.
3. **Testy dogłębnie.** Przepisy 10, 11, 15: wyścigi, benchmarki, profile pokrycia; porównaj z tym, co liczy
   `bramka --jakosc`.
4. **Wydania.** Przepisy 2, 9, 13: wersja w binarce, kompilacja krzyżowa, kontrola toolchaina.
5. **Wydajność pracy.** Przepis 14: pamięć kompilacji; ogranicz równoległość na współdzielonym serwerze.
6. **Ekosystem.** `golangci-lint`, `govulncheck`, `dlv`, `gopls` (osobne skille) — zbuduj pełną bramkę z sekcji 6
   dla własnego repozytorium.

## 11. Licencja

Go — licencja BSD 3-Clause (plik `/danaco-nexus/danaco-programs/kod/go/go/LICENSE`, „Copyright 2009 The Go Authors”); binarki
zbudowane Go zawierają kod biblioteki standardowej na tej licencji.
