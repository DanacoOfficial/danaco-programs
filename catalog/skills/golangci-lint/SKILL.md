---
name: golangci-lint
description: "Uruchamia naraz zestaw linterów Go (golangci-lint 2.13.2, 117 linterów: errcheck, govet, staticcheck, unused, ineffassign domyślnie, do włączenia gosec, revive, gocritic i inne) sterowany plikiem .golangci.yml w formacie v2, z --fix, formaterami (golangci-lint fmt), wyjściem JSON i checkstyle oraz filtrem tylko nowych ustaleń (--new-from-rev). Używaj zawsze przy przeglądzie kodu Go pod kątem błędów i stylu, w kontroli przed scaleniem i w CI, przy konfiguracji albo migracji .golangci.yml, przy błędzie unknown flag: --enable-all, także gdy użytkownik pisze tylko „zlintuj projekt Go”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0723
  program: golangci-lint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.13.2"
---

# golangci-lint — zestaw linterów Go

Jedno polecenie uruchamia wiele analizatorów, zbiera ustalenia w raport `plik:linia:kolumna (linter)`
i zapamiętuje wyniki w pamięci podręcznej. Wersja 2 zmieniła konfigurację i flagi — przykłady z sieci
dla v1 w większości nie działają.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `golangci-lint` → `/danaco-nexus/danaco-programs/code/go/golangci-lint/golangci-lint` |
| wersja | 2.13.2 (zbudowany go1.27.0; analizuje kod Go 1.26.0 z serwera) |
| pamięć | `/danaco-nexus/danaco-cache/accounts/<konto>/xdg/golangci-lint` (`golangci-lint cache status`) |
| kody wyjścia | 0 brak ustaleń; 1 są ustalenia; 3 błąd konfiguracji (`config verify`) |
| domyślny zestaw | `errcheck`, `govet`, `ineffassign`, `staticcheck`, `unused` (bez pliku konfiguracji) |

Na współdzielonym serwerze dodawaj `--concurrency 4` — domyślnie narzędzie zajmuje wszystkie rdzenie.

## Kiedy golangci-lint, a kiedy inny program

| Zadanie | Program |
|---|---|
| pełny lint przed scaleniem, CI | **golangci-lint** |
| szybka kontrola po zmianie (vet i testy dotkniętych pakietów) | `danaco-quality-check` |
| sam błąd kompilacji lub typów | `go build`, `go vet` |
| jedno narzędzie z pełnym zestawem reguł SA/S/ST, bez konfiguracji | `staticcheck` |
| możliwe dereferencje nil między funkcjami | `nilaway` |
| martwe funkcje całego programu | `deadcode` |

## Najważniejsze różnice v2 względem przykładów z sieci

- `--enable-all` i `--disable-all` usunięte (`unknown flag`). Zestaw ustawiasz w `.golangci.yml`:
  `linters.default: all | none | standard | fast` oraz `enable`, `disable`.
- `--out-format` zastąpione przez `--output.<format>.path` (`text`, `json`, `checkstyle`, `sarif`, `junit-xml`…),
  można podać kilka wyjść naraz; ścieżka `stdout` kieruje format na ekran.
- Formatery to osobne polecenie `golangci-lint fmt` i sekcja `formatters` (`gofmt`, `gofumpt`, `goimports`, `gci`, `golines`).
- Plik v1 przenosi `golangci-lint migrate`; poprawność sprawdza `golangci-lint config verify` (kod 3 przy błędzie schematu).
- `--enable-only=a,b` zawęża zestaw jednorazowo, bez zmiany pliku.

## Przepisy

### Usterki zestawu domyślnego i kod wyjścia

```bash przepis
go mod init przyklad >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
golangci-lint run --concurrency 4 ./... > raport.txt || echo "kod=$?"
grep -E '^main.go' raport.txt
# oczekiwane: kod=1
# oczekiwane: main.go:9:9: Error return value of `f.Close` is not checked (errcheck)
# oczekiwane: (ineffassign)
```

Moduł musi się budować — błąd kompilacji zatrzymuje analizę komunikatem budowania, nie ustaleniami.

### Flagi v1 nie działają, zestaw ustawia plik v2

```bash przepis
go mod init przyklad >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
# opcja-spoza-pomocy: --enable-all — flaga v1, celowo pokazany błąd
golangci-lint run --enable-all ./... 2>&1 | head -1 || true
printf 'version: "2"\nlinters:\n  default: none\n  enable: [errcheck, revive]\n' > .golangci.yml
golangci-lint config verify && echo poprawna
golangci-lint linters | sed -n '2,3p' | cut -d: -f1
# oczekiwane: unknown flag: --enable-all
# oczekiwane: poprawna
# oczekiwane: errcheck
# oczekiwane: revive
```

### Literówka w konfiguracji

```bash przepis
printf 'version: "2"\nlinters:\n  enabel: [gosec]\n' > .golangci.yml
golangci-lint config verify > verify.txt 2>&1 || echo "kod=$?"
grep -o "additional properties 'enabel' not allowed" verify.txt
# oczekiwane: kod=3
# oczekiwane: additional properties 'enabel' not allowed
```

Bez `config verify` nieznany klucz potrafi zostać po cichu pominięty, a linter nigdy się nie uruchamia.

### Wyjście JSON do agregacji

```bash przepis
go mod init przyklad >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
golangci-lint run --concurrency 4 --output.json.path=wynik.json --output.text.path=stdout ./... >/dev/null || true
jq -r '.Issues[] | "\(.FromLinter) \(.Pos.Line)"' wynik.json
# oczekiwane: errcheck 9
# oczekiwane: ineffassign 10
```

Obiekt `Report` w tym samym pliku mówi, które lintery w ogóle zadziałały — sprawdzaj go, gdy linter „milczy”.

### Tylko nowe ustalenia względem rewizji

```bash przepis
go mod init przyklad >/dev/null 2>&1
git init -q . && git config user.email t@t && git config user.name t
cp "$SKILL_DIR/assets/main.go" . && git add . && git commit -qm start
printf 'package main\n\nimport "os"\n\nfunc nowa() { os.Remove("x") }\n' > nowa.go
golangci-lint run --concurrency 4 --new-from-rev=HEAD ./... | grep -E '^[a-z]+\.go' || true
# oczekiwane: nowa.go:5:24: Error return value of `os.Remove` is not checked (errcheck)
```

Stare usterki z `main.go` nie wchodzą do raportu. W CI porównuj z `origin/main` — kontrola „nie dodawaj
nowych problemów” bez spłacania całego długu naraz. Nowe, nieśledzone pliki są traktowane jako zmiana.

### Formatery jako kontrola

```bash przepis
go mod init przyklad >/dev/null 2>&1
printf 'version: "2"\nformatters:\n  enable: [gofumpt]\n' > .golangci.yml
printf 'package main\n\nfunc g() { var y = 1; _ = y }\n' > g.go
golangci-lint fmt --diff ./... > fmt.diff || echo "kod=$?"
grep '^+' fmt.diff | tail -1
# oczekiwane: kod=1
# oczekiwane: y := 1
```

`fmt --diff` kończy się kodem 1 przy różnicach (w przeciwieństwie do `gofmt -l`), więc nadaje się wprost do CI.
Bez `--diff` `fmt` zapisuje pliki na miejscu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unknown flag: --enable-all` / `--out-format` | flagi v1 | `linters.default` w pliku, `--output.<format>.path` |
| `--fix` niczego nie zmienił | linter bez auto-fix (np. `errcheck`) | znacznik `[auto-fix]` w `golangci-lint help linters`; `git diff` po `--fix` |
| zalew ustaleń stylu po `default: all` | rygorystyczne lintery (`wsl`, `exhaustruct`, `gochecknoglobals`) | zacznij od `standard` i wąskiej listy, potem dokładaj |
| `typecheck` / `could not import` | moduł się nie buduje | najpierw `go build ./...` |
| podejrzanie stare wyniki | pamięć podręczna | `golangci-lint cache clean` |
| analiza trwa minutami | duże repozytorium, ciężkie lintery | `--timeout 10m`, `--new-from-rev`, zawężenie ścieżek |

## Pliki paczki

- `assets/main.go` — plik z dwiema celowymi usterkami do prób.
- `assets/golangci.yml` — wzorcowa konfiguracja v2 (lintery poprawności i bezpieczeństwa, wykluczenia, formatery); skopiuj jako `.golangci.yml` i dostosuj.
- `references/configuration-and-ci.md` — sekcje pliku v2, wykluczenia, ustawienia linterów, wyjścia dla CI i miejsce w kontroli; czytaj przy tworzeniu lub migracji konfiguracji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `golangci-lint` · danaco-id-0723 · plik `SKILL.md`
