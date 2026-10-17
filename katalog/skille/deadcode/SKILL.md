---
name: deadcode
description: "Wskazuje funkcje i metody Go nieosiągalne z main() w całym programie (deadcode z golang.org/x/tools 0.50.0, graf wywołań Rapid Type Analysis): martwy kod przechodni, nieużywane funkcje eksportowane, metody typów, które nigdy nie powstają; -test pokazuje API używane tylko przez testy, -whylive wyjaśnia, dlaczego funkcja żyje. Używaj zawsze przy porządkach w projekcie Go po refaktoryzacji lub przed wydaniem, przy pytaniu „czy tej funkcji ktoś używa”, przy kontroli bez nowego martwego kodu oraz przy błędach no main packages i packages contain errors."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0681
  program: deadcode
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "golang.org/x/tools 0.50.0"
---

# deadcode — nieosiągalny kod w programach Go

deadcode ładuje cały program ze źródeł, buduje graf wywołań od `main` i `init` każdego pakietu
wykonywalnego i wypisuje funkcje, do których nie prowadzi żadna ścieżka. Metoda żyje tylko wtedy, gdy
jej typ naprawdę powstaje w osiągalnym kodzie. Lintery pakietowe (`unused`, U1000) tego nie widzą: na
module próbnym `unused` zgłosił 1 funkcję, deadcode 5.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `deadcode` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/deadcode` |
| wersja | brak `--version`; `go version -m $(readlink -f $(command -v deadcode))` → `golang.org/x/tools v0.50.0` |
| wymaga | `go` w PATH (go1.26.0); moduł musi się budować |
| kody wyjścia | **0 także przy znaleziskach**; 1 przy `no main packages`, `packages contain errors` i gdy `-whylive` wskazuje funkcję martwą |

## Kiedy deadcode, a kiedy inny program

| Zadanie | Program |
|---|---|
| martwy kod całego programu, także eksportowany | **deadcode** |
| biblioteka bez `main`, nieużywane zmienne, pola, stałe | `staticcheck` (U1000), `golangci-lint` (`unused`) |
| odwołania do symbolu w edytorze | `gopls references` |
| wizualny graf wywołań | `go-callvis` |
| martwy kod Pythona, JS/TS | `vulture`, `knip` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-test` | testy też są punktami startu; różnica z przebiegiem bez `-test` = API tylko dla testów |
| `-whylive=ścieżka/pakietu.Funkcja` | najkrótsza ścieżka od `main`; metoda: `pakiet.Typ.Metoda` (bez nawiasów i `*`) |
| `-tags a,b` | tagi budowania; wynik dotyczy jednej konfiguracji GOOS/GOARCH/tagów |
| `-generated` | dołącza pliki z nagłówkiem `Code generated … DO NOT EDIT.` (domyślnie pomijane) |
| `-filter=REGEX` | pakiety w raporcie; domyślnie moduły podanych pakietów; pusty filtr wciąga bibliotekę standardową |
| `-json`, `-f='szablon'` | wynik maszynowy: `Package{Path, Funcs[{Name, Position, Generated, Marker}]}` |

## Przepisy

Skrypt `scripts/modul-probny.sh` zakłada moduł `danaco.pl/probadc` z martwym kodem różnego rodzaju
(przechodni, eksportowany, metoda nietworzonego typu `XML`, refleksja, tag `specjalny`, plik generowany).

### Pełny przegląd i API tylko dla testów

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
deadcode ./...
echo "kod=$?"
deadcode -test ./... | grep -c Walidacja || true
# oczekiwane: faktury/faktury.go:9:6: unreachable func: formatujStary
# oczekiwane: faktury/faktury.go:21:12: unreachable func: XML.Eksportuj
# oczekiwane: cmd/narzedzie/main.go:5:6: unreachable func: nieuzywana
# oczekiwane: kod=0
# oczekiwane: 0
```

`formatujStary` ma wywołanie, ale od martwej `StaryNumer`. `XML.Eksportuj` jest martwa, bo nigdzie nie
powstaje wartość `XML`, choć typ implementuje używany interfejs. `Walidacja` znika z `-test` — woła ją tylko test.

### Dlaczego funkcja żyje (-whylive)

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
deadcode -whylive=danaco.pl/probadc/faktury.CSV.Eksportuj ./...
deadcode -whylive=danaco.pl/probadc/wtyczki.Obsluga.Gotowka ./... 2>&1 || true
deadcode -whylive=danaco.pl/probadc/faktury.StaryNumer ./... 2>&1 || echo "kod=$?"
# oczekiwane: dynamic@L0027 --> danaco.pl/probadc/faktury.CSV.Eksportuj
# oczekiwane: is reachable only through reflection
# oczekiwane: function danaco.pl/probadc/faktury.StaryNumer is dead code
# oczekiwane: kod=1
```

`static@` to zwykłe wywołanie, `dynamic@` — przez interfejs. Refleksja (`MethodByName`) ożywia wszystkie
eksportowane metody typu, więc analiza jest tu zachowawcza: faktycznie martwa `Gotowka` nie zostanie zgłoszona.

### Tagi budowania, pliki generowane, biblioteka bez main

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
deadcode ./... | grep -c TylkoZTagiem || true
deadcode -tags specjalny ./... | grep Tag
deadcode -generated ./... | grep gen.go
deadcode ./faktury 2>&1 || echo "kod=$?"
# oczekiwane: 0
# oczekiwane: faktury/specjalny.go:5:6: unreachable func: TylkoZTagiem
# oczekiwane: faktury/gen.go:5:6: unreachable func: Wygenerowana
# oczekiwane: deadcode: no main packages
# oczekiwane: kod=1
```

Plik `…_linux_arm.go` ma niejawne ograniczenie w nazwie i na amd64 nie wchodzi do analizy nawet z `-tags` —
`go list -tags X -f '{{.GoFiles}}' ./pakiet` pokazuje, co jest brane pod uwagę.

### Kontrola: sprawdzaj treść, nie kod wyjścia

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
deadcode -test -f='{{range .Funcs}}{{println .Position}}{{end}}' ./... | sort > nowe.txt
head -2 nowe.txt > baza.txt
comm -13 baza.txt nowe.txt | wc -l
deadcode -json ./... | jq -r '.[] | .Path as $p | .Funcs[] | "\($p).\(.Name)"' | head -1
# oczekiwane: 2
# oczekiwane: danaco.pl/probadc/cmd/narzedzie.nieuzywana
```

W projekcie z historycznym martwym kodem zapisz listę bazową i porównuj (`comm -13 baza nowe` = nowe znaleziska);
w nowym projekcie kontrolą jest pusty wynik: `w=$(deadcode -test ./...) || exit 1; [ -z "$w" ] || { echo "$w"; exit 1; }`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no main packages` | wzorzec obejmuje tylko biblioteki | `./...` z pakietami `main` albo `unused` |
| `packages contain errors` | kod się nie kompiluje lub brak modułów | `go build ./...` |
| funkcja zgłoszona, a działa w produkcji | `//go:linkname`, inny GOOS/tag, inne repozytorium | nie usuwaj; sprawdź konfiguracje i użytkowników API |
| analiza jednego `cmd/x` zgłasza kod innego programu | punktem startu jest tylko ten `main` | zawsze `./...` |
| `function "faktury.StaryNumer" not found` | skrócona nazwa w `-whylive` | pełna ścieżka importu |
| tysiące wpisów z biblioteki standardowej | `-filter=` (pusty) | domyślny filtr |

## Pliki paczki

- `scripts/modul-probny.sh` — zakłada moduł próbny z martwym kodem różnego rodzaju; uruchom w pustym katalogu.
- `references/usuwanie-i-rta.md` — jak RTA ocenia typowe wzorce Go (interfejsy, mapy funkcji, `init`, metody znacznikowe, przykłady) i bezpieczna procedura usuwania; czytaj przed usunięciem zgłoszonego kodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deadcode` · danaco-id-0681 · plik `SKILL.md`
