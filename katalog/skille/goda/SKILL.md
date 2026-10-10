---
name: goda
description: "Analizuje graf zależności między pakietami Go (goda 0.10.1): drzewo, lista i graf w formacie dot do SVG, cut (ile pakietów, plików i wierszy odpadnie po usunięciu zależności), wyrażenia zbiorów pakietów (:all, :import, reach, incoming, shared, odejmowanie), weight dla symboli binarki. Używaj zawsze, gdy trzeba ustalić, co ciągnie ciężki pakiet, który pakiet modułu korzysta z danej biblioteki, co zyskasz po usunięciu importu, jak rozbić duży moduł Go albo narysować graf pakietów do dokumentacji. Graf wywołań funkcji robi go-callvis, odwołania do symboli gopls."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0720
  program: goda
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.10.1"
---

# goda — graf zależności pakietów Go

goda odpowiada na pytania o importy między pakietami, a nie o wywołania funkcji. Siłą programu są
wyrażenia zbiorów pakietów: jednym wyrażeniem wybierasz np. „pakiety mojego modułu, które przez dowolną
ścieżkę sięgają do `golang.org/x/text`”.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `goda` → `/danaco-nexus/danaco-programs/bin/goda` (binarka) |
| wersja | `github.com/loov/goda v0.10.1` (`go version -m $(readlink -f $(command -v goda))`) |
| wymaga | `go` w PATH; uruchamiaj w katalogu modułu |
| wykresy | `dot` (Graphviz) w PATH |

## Kiedy goda, a kiedy inny program

| Zadanie | Program |
|---|---|
| importy między pakietami, skutek usunięcia zależności | **goda** |
| graf wywołań funkcji | `go-callvis` |
| odwołania do symbolu, zmiana nazwy | `gopls` |
| martwe funkcje programu | `deadcode` |
| dlaczego moduł jest w `go.mod` | `go mod why -m moduł`, `go mod graph` |

## Podpolecenia

| Polecenie | Działanie |
|---|---|
| `goda list WYR` | lista pakietów (`-std` dołącza bibliotekę standardową, `-f '{{.ID}}'` szablon) |
| `goda tree WYR` | drzewo zależności |
| `goda graph WYR` | graf w formacie dot (`\| dot -Tsvg -o graf.svg`); węzły z liczbą wierszy i rozmiarem |
| `goda cut WYR` | tabela: `InDegree` (ile pakietów importuje), `Cut.PackageCount`, `Cut.AllFiles.Size`, `Cut.Go.Lines` — ile odpadnie po usunięciu pakietu |
| `goda weight BINARKA` | rozmiar symboli w zbudowanej binarce według pakietów (argumentem jest plik, nie wyrażenie) |
| `goda weight-diff A B` | różnica rozmiarów symboli dwóch binarek (eksperymentalne) |
| `goda help expr`, `goda help format` | składnia wyrażeń i szablonów |

## Wyrażenia

| Zapis | Znaczenie |
|---|---|
| `./...:all` | pakiety modułu i wszystkie ich zależności (biblioteka standardowa pomijana bez `-std`) |
| `X:import`, `X:import:all` | bezpośrednie importy; zależności bez samego X |
| `X:mod` | zależności należące do modułów X |
| `X:test`, `test=1(X)` | pakiety testowe; rozwiązywanie z testami |
| `X + Y`, `X - Y`, `shared(X, Y)` | suma, różnica, część wspólna |
| `reach(X, Y)` | pakiety z X, które sięgają do któregoś z Y |
| `incoming(X, Y)` | pakiety z X importujące Y wprost (z Y) |
| `goos=windows(X)` | rozwiązywanie dla innego systemu |
| `deadcode(X)` | pakiety, które wyłączają eliminację martwego kodu (np. `reflect.Value.MethodByName`) |

## Przepisy

Moduł próbny `assets/modul-probny` ma łańcuch `przyklad` → `przyklad/domena` → `przyklad/dane`.

### Drzewo i skutek usunięcia zależności

```bash przepis
cp -r "$SKILL_DIR/assets/modul-probny" m && cd m
goda tree ./...
goda cut ./... | sed 's/  */ /g'
# oczekiwane: └ przyklad/domena
# oczekiwane: └ przyklad/dane
# oczekiwane: przyklad/domena 1 2
# oczekiwane: przyklad/dane 1 1
```

`Cut.PackageCount` 2 dla `przyklad/domena`: usunięcie jej importu z `main` zabiera też `przyklad/dane`.
W dużym module sortuj według tej kolumny — najwyższe wartości przy `InDegree` 1 to najtańsze cięcia.

### Kto sięga do danego pakietu

```bash przepis
cp -r "$SKILL_DIR/assets/modul-probny" m && cd m
goda list 'reach(./...:all, przyklad/dane)' | tail -n +2
goda list 'incoming(./..., przyklad/dane)' | tail -n +2 | tr '\n' ' '; echo
goda list './... - przyklad/dane' | tail -n +2 | wc -l
# oczekiwane: przyklad/domena
# oczekiwane: przyklad/dane przyklad/domena
# oczekiwane: 2
```

W prawdziwym repozytorium: `goda list 'reach(./...:all, github.com/ciezka/biblioteka/...)'` pokazuje wszystkie
pakiety do przerobienia przed usunięciem biblioteki.

### Graf do SVG i biblioteka standardowa

```bash przepis
cp -r "$SKILL_DIR/assets/modul-probny" m && cd m
goda graph ./... | dot -Tsvg -o graf.svg && grep -c '<svg' graf.svg
goda graph ./... | grep -o '"przyklad" -> "przyklad/domena"'
goda list -std 'shared(przyklad:all, fmt:all)' | grep -cx errors
# oczekiwane: 1
# oczekiwane: "przyklad" -> "przyklad/domena"
# oczekiwane: 1
```

Graf całego dużego modułu jest nieczytelny — zawężaj wyrażeniem (`reach`, `:import`, odejmowanie
`- golang.org/x/...`).

### Waga symboli w binarce

```bash przepis
cp -r "$SKILL_DIR/assets/modul-probny" m && cd m
go build -o app . && goda weight app | head -1 | grep -o '/runtime'
goda weight ./... 2>&1 | head -1 || true
# oczekiwane: /runtime
# oczekiwane: nm failed
```

`weight` czyta symbole zbudowanej binarki (przez `nm`), więc argumentem jest plik, a nie wyrażenie pakietów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pakietów biblioteki standardowej | domyślnie pomijane | `goda list -std …` |
| `loading syms failed: nm failed … open ./...` | `weight` z wyrażeniem | zbuduj binarkę i podaj plik |
| pusty wynik | wyrażenie poza modułem albo literówka w ścieżce | `goda list ./...` dla kontroli |
| inne zależności niż w produkcji | rozwiązywanie dla bieżącego GOOS i bez testów | `goos=windows(X)`, `test=1(X)` |
| nieczytelny graf | za szerokie wyrażenie | `reach`, `incoming`, odejmowanie |

## Pliki paczki

- `assets/modul-probny/go.mod`, `assets/modul-probny/main.go`, `assets/modul-probny/domena/suma.go`, `assets/modul-probny/dane/dodaj.go` — moduł z łańcuchem trzech pakietów; kopiuj go do prób.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goda` · danaco-id-0720 · plik `SKILL.md`
