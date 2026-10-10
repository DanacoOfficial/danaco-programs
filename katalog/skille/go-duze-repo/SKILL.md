---
name: go-duze-repo
description: "Praca nad duzymi bazami kodu Go na danaco-nexus: gopls jako serwer MCP (8 narzedzi go_*: go_symbol_references, go_search, go_file_context, go_package_api, go_diagnostics, go_rename_symbol, go_vulncheck, go_workspace) zamiast grep/gopls CLI - zmierzone 0,07-0,10 s na zapytanie wobec kilku sekund i setek MB CLI; drabina weryfikacji od go_diagnostics przez go build ./zmieniony/... do bramka i gotestsum; testy cache'owalne (zasady testlog, zakaz -count=1); migracje go fix ./... i //go:fix inline; generatory przez dyrektywe tool w go.mod (go tool mockery, go tool stringer); benchstat do porownan benchmarkow (p-wartosc), goda do grafu i wagi zaleznosci (goda cut), mockery do atrap interfejsow; -race tylko w pelnej bramce. Siegaj przy duze repozytorium Go, monorepo Go, powolne go test ./..., gopls MCP, go_symbol_references, benchstat, mockery, goda, go fix, wyscigi -race, wycieki gorutyn."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# go-duze-repo — Go w duzym repozytorium: szybkie pytania, tania weryfikacja

Skill laczy ustawienie gopls jako serwera MCP z zasadami pracy, ktore utrzymuja weryfikacje w sekundach,
oraz z narzedziami `benchstat`, `mockery`, `goda` (katalog `kod/go-generowanie-analiza`). Toolchain Go i
pamieci podreczne opisuje skill `go`; samo gopls (CLI i MCP, pulapki) — skill `gopls`.

## 1. gopls jako serwer MCP (zamiast grep i gopls CLI)

Agent pracujacy nad duzym repozytorium Go nie pyta grep-em ani `gopls` z CLI — kazde takie pytanie laduje
obszar roboczy od nowa (kilka sekund, setki MB RAM). Zamiast tego uruchamia gopls jako serwer MCP i pyta
jego narzedziami `go_*`.

Wlaczenie w projekcie — plik `.mcp.json` w katalogu repozytorium:

```json
{ "mcpServers": { "gopls": { "command": "gopls", "args": ["mcp"] } } }
```

Globalnie dla wszystkich sesji mozna wpisac ten sam serwer do `~/.claude.json` (decyzja wlasciciela —
zmienia zachowanie wszystkich sesji; domyslnie trzymamy go per projekt).

Osiem narzedzi: `go_workspace`, `go_search`, `go_file_context`, `go_package_api`, `go_symbol_references`,
`go_diagnostics`, `go_rename_symbol`, `go_vulncheck`.

Pomiar na bibliotece standardowej Go (`$(go env GOROOT)/src`, ok. 2,8 mln wierszy), odwolania do
`strings.Builder.WriteString`, danaco-nexus 2026-10-02:

| Sposob | Czas |
|---|---|
| `gopls references` (CLI, zimny start) | ok. 1,5 s wall nawet dla trywialnego zapytania (cieższe: 3-4 s, 290-730 MB RAM) |
| `go_symbol_references` przez MCP (pierwsze) | 0,10 s |
| `go_symbol_references` przez MCP (powtorne, cieple) | 0,07 s |

**Pulapka:** MCP gopls numeruje wiersze od 0 (CLI od 1). Przeliczaj przy przekazywaniu pozycji.

## 2. Drabina weryfikacji Go (od najtanszego)

Nie uruchamiaj `go test ./...` po kazdej zmianie. Wchodz po drabinie:

| Szczebel | Polecenie | Kiedy |
|---|---|---|
| 1. typy i diagnostyka | `go_diagnostics` (MCP) dla zmienionych plikow | po kazdej edycji |
| 2. kompilacja pakietow | `go build ./zmieniony/...` (nie `./...`) | po serii edycji |
| 3. vet i lint przyrostowy | `go vet ./zmieniony/...`; `golangci-lint run --new-from-merge-base=main --fast-only` | przed commitem |
| 4. testy dotkniete zmiana | `bramka` (pakiety odbiorcow z `go list`, wynik z GOCACHE) | przed commitem |
| 5. testy calosci | `gotestsum --format pkgname -- -p 32 ./...` | przed scaleniem |
| 6. wyscigi i integracja | `go test -race -tags integration ./...`; `gotestsum --rerun-fails` | pelna bramka, raz |
| 7. podatnosci | `govulncheck ./...` | pelna bramka |

## 3. Testy, ktore da sie cache'owac

`go test` pamieta wynik pakietu, dopoki nie zmienia sie pliki, zmienne srodowiska i pliki czytane przez
test (sledzone przez `testlog`). Wynik psuja: `-count=1` w skryptach, `GOFLAGS=-count=1`, testy czytajace
czas, siec albo pliki spoza modulu. Zasady:

- integracje oznaczaj `//go:build integration`, dlugie testy `testing.Short()`;
- nie dopisuj `-count=1` poza doraźną diagnoza;
- `-race` tylko w pelnej bramce i nocnie, z `GORACE=halt_on_error=1` (wydluza testy kilkukrotnie).

## 4. Migracje i generowanie w calym repozytorium

- **Modernizacja API:** `go fix ./...` (Go 1.26+) uruchamia modernizatory (min/max, `any`, `strings.Cut`,
  petle po mapach). Dyrektywa `//go:fix inline` nad przestarzala funkcja przepisuje wszystkie jej wywolania.
  Bezpieczniejsze na duzej bazie niz masowa edycja; uruchamiaj po kazdej zmianie wersji toolchainu.
- **Generatory bez instalacji globalnych:** wpisz narzedzie w `go.mod` dyrektywa `tool`
  (`go get -tool github.com/vektra/mockery/v3`) i uruchamiaj `go tool mockery` — wersja przypięta w
  repozytorium, `go generate` powtarzalny. Wymaga zapisywalnej pamieci modulow (przepis z skilla `go`,
  `GOFLAGS=-modcacherw`).

## 5. Narzedzia tego skilla

- **benchstat** (`golang.org/x/perf`, BSD-3): statystyczne porownanie `go test -bench`. Nie wnioskuj z
  jednego pomiaru. `go test -bench=. -count=10 ./... > przed.txt`; po zmianie `> po.txt`;
  `benchstat przed.txt po.txt` (p-wartosc, przedzial).
- **goda** (`github.com/loov/goda`): graf i waga zaleznosci pakietow. `goda graph ./...`,
  `goda tree ./...`, `goda cut ./...` (co odpadnie po usunieciu zaleznosci). Graf pakietow, nie wywolan
  (to `go-callvis`).
- **mockery** (`github.com/vektra/mockery/v3`, BSD-3): atrapy interfejsow. Konfiguracja `.mockery.yaml`,
  `mockery` generuje do pakietu. Preferuj dyrektywe `tool` w `go.mod` (p. 4) zamiast wersji globalnej.

## 6. Czego nie robic

- Nie przeszukuj duzego repozytorium `grep`/`rg` po symbolach Go, gdy dziala gopls MCP.
- Nie uruchamiaj `-race` ani `govulncheck` w petli szybkiej — naleza do pelnej bramki.
- Nie instaluj generatorow globalnie, gdy projekt moze przypiac je w `go.mod`.
