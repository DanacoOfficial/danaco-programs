---
name: scip-go
description: "Buduje indeks SCIP modułu Go (definicje, odwołania, implementacje interfejsów, dokumentacja symboli) toolchainem Go serwera: uruchamiany w katalogu z go.mod zapisuje index.scip do odczytu poleceniem scip albo przez Sourcegraph; listuje pakiety modułu i brakujące dokumenty. Używaj zawsze, gdy pada „zbuduj indeks kodu Go”, „które typy implementują ten interfejs w całym module”, „gdzie jest używana ta funkcja Go”, „przygotuj mapę monorepo Go przed refaktoryzacją”, także gdy trzeba zasilić narzędzie analizy kodu. Interaktywna nawigacja to gopls, szukanie tekstu rg i zoekt, odczyt gotowego indeksu scip."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip-go), toolchain Go serwera; moduły z zależnościami wymagają sieci do proxy.golang.org; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0871
  program: scip-go
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.2.7"
---

# scip-go

Ładuje pakiety modułu przez `go/packages` (tak jak kompilator), przechodzi drzewa składni z
rozwiązanymi typami i zapisuje każde wystąpienie symbolu z rolą, a dla typów — relacje
`implementation` z interfejsami. Indeks jest tak pełny, jak kompilowalny jest moduł.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | scip-go 0.2.7 |
| toolchain | `go version go1.26.0`; `GOMODCACHE=/danaco-nexus/danaco-cache/packages/go-mod`, `GOPROXY=https://proxy.golang.org,direct` |
| podpolecenia | `index` (domyślne), `packages`, `missing` |
| wynik | `index.scip` w bieżącym katalogu (`-o PLIK`, `-o -` na stdout) |

Kiedy co innego: definicje i odwołania na żywo w edytorze lub agencie — `gopls`; odczyt i
zapytania do indeksu — `scip`; tekst i wzorce — `rg`, `ast-grep`, wiele repozytoriów — `zoekt`.

## Przepisy

Moduł próbny tworzy `scripts/modul-probny.sh`.

### Indeks modułu i implementacje interfejsu

```bash przepis
mkdir modul && cd modul && bash "$SKILL_DIR/scripts/modul-probny.sh" >/dev/null
scip-go index --quiet
scip stats --from index.scip 2>/dev/null | grep '"documents"'
scip snapshot --from index.scip --to ../podglad --strict=false >/dev/null 2>&1
grep -m1 -o 'relationship .*Ksztalt# implementation' ../podglad/main.go
# oczekiwane: "documents": 1
# oczekiwane: relationship scip-go gomod przyklad . przyklad/Ksztalt# implementation
```

Podgląd (`snapshot`) zapisuj **poza** katalogiem modułu: pliki `.go` w podglądzie są dla
`go/packages` nowym pakietem i trafią do kolejnego indeksu.

### Pakiety modułu i pominięcie implementacji

```bash przepis
mkdir modul && cd modul && bash "$SKILL_DIR/scripts/modul-probny.sh" >/dev/null
scip-go packages 2>/dev/null | grep -A1 -x "Current packages"
scip-go missing 2>/dev/null | tail -n 1
scip-go index --skip-implementations --skip-tests -o szybki.scip --quiet
scip snapshot --from szybki.scip --to ../bez --strict=false >/dev/null 2>&1
grep -c implementation ../bez/main.go || true
# oczekiwane: przyklad
# oczekiwane: No missing documents
# oczekiwane: 0
```

`--skip-implementations` przyspiesza indeks dużego monorepo, ale usuwa relacje interfejs —
typ; `--skip-tests` pomija pliki `_test.go`. `missing` pokazuje pliki, których indeks nie objął
(np. z powodu ograniczeń budowania).

### Wersja modułu i biblioteki standardowej w symbolach

```bash przepis
mkdir modul && cd modul && bash "$SKILL_DIR/scripts/modul-probny.sh" >/dev/null
scip-go index --quiet --module-version v1.4.0 --go-version go1.26.0
scip print --json index.scip | grep -o 'gomod przyklad v1.4.0 [^"]*Dodaj()\.' | head -n 1
scip print --json index.scip | grep -o 'github.com/golang/go/src go1.26.0 fmt/Println()\.' | head -n 1
# oczekiwane: gomod przyklad v1.4.0 przyklad/Dodaj().
# oczekiwane: github.com/golang/go/src go1.26.0 fmt/Println().
```

Wersja w symbolu odróżnia indeksy kolejnych wydań; `--go-version` (domyślnie `go1.22`) ustaw
na wersję toolchainu, żeby odwołania do biblioteki standardowej wskazywały właściwe źródła.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty indeks albo błąd ładowania pakietów | uruchomienie poza katalogiem z `go.mod` | `cd` do modułu albo `--module-root` |
| brak części plików | błąd kompilacji pakietu albo ograniczenia budowania (`//go:build`) | `go build ./...` przed indeksem, `scip-go missing` |
| `permission denied` przy pobieraniu zależności | wspólny `GOMODCACHE` bez prawa zapisu dla konta | `GOMODCACHE=$TMPDIR/gomod scip-go index` |
| dodatkowy pakiet `przyklad/podglad` w indeksie | `snapshot` zapisany w katalogu modułu | podgląd poza modułem |
| paski postępu w logu | wyjście na stderr | `--quiet` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip-go` · danaco-id-0871 · plik `SKILL.md`
