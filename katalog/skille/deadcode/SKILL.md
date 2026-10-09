---
name: deadcode
description: "Wskazuje funkcje i metody Go nieosiągalne z main() w całym programie — graf wywołań Rapid Type Analysis łapie martwy kod przechodni, nieużywane funkcje eksportowane i metody typów, które nigdy nie powstają, a poprawnie traktuje interfejsy, wartości funkcyjne i refleksję. Użyj przy porządkowaniu projektu Go po refaktoryzacji lub przed wydaniem, przy pytaniu, dlaczego funkcja jest żywa (-whylive), czy API używają tylko testy (-test), co jest martwe dla danego tagu lub systemu — oraz przy błędach „no main packages” i „packages contain errors”. Uzupełnia golangci-lint/unused, które patrzą pakiet po pakiecie."
---

# deadcode — nieosiągalny kod w programach Go

## 1. Do czego służy i kiedy sięgać

`deadcode` (polecenie z `golang.org/x/tools/cmd/deadcode`) ładuje program ze źródeł, buduje graf
wywołań od funkcji `main` (i `init`) każdego pakietu wykonywalnego i wypisuje wszystkie funkcje, do
których nie prowadzi żadna ścieżka. Stosuje **Rapid Type Analysis**: metoda jest żywa tylko wtedy,
gdy jej typ faktycznie zostaje utworzony w osiągalnym kodzie i trafia do interfejsu lub jest
wołany wprost.

Co potrafi, a czego nie widzi lokalny linter:
- **martwy kod przechodni** — `StaryNumer` → `formatujStary`: obie zgłoszone, choć druga ma
  wywołanie (od martwej funkcji);
- **eksportowane funkcje bez wywołań** — `unused` z `golangci-lint` ich nie zgłasza, bo inny moduł
  mógłby ich używać; `deadcode` patrzy na konkretne programy;
- **metody typów nigdy nietworzonych** — `XML.Eksportuj` zgłoszone, bo w programie powstaje tylko
  `CSV{}`, choć obie implementują ten sam interfejs;
- **ścieżkę „dlaczego żywe”** (`-whylive`) z rozróżnieniem wywołań statycznych i dynamicznych.

Porównanie na tym samym module próbnym (sekcja 5): `golangci-lint run --enable-only unused` —
**1** zgłoszenie (nieeksportowana `nieuzywana`), `deadcode ./...` — **5** zgłoszeń.

### Kiedy NIE używać (alternatywy na serwerze)

| Sytuacja | Lepiej |
|---|---|
| Nieużywane zmienne, importy, pola, stałe; szybka kontrola w edytorze/CI | `golangci-lint` (linter `unused`), `gopls` |
| Biblioteka bez `main` (importowana przez inne projekty) | `deadcode` odmawia: `deadcode: no main packages`; użyj `unused` albo napisz `main` testowy |
| Pełne zapytania o graf wywołań | `callgraph` z `x/tools` (nie jest zainstalowany na serwerze) |
| Pokrycie testami | `go test -cover`, `gotestsum -- -cover` |
| Martwe pliki/zależności w JS/TS | `knip` |
| Martwy kod Pythona | `vulture` 2.16 (`/danaco-nexus/danaco-programs/bin/vulture`), `ruff` (nieużywane importy/zmienne) |

## 2. Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `deadcode` → `/danaco-nexus/danaco-programs/bin/deadcode` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/deadcode` |
| Wersja | moduł `golang.org/x/tools` **v0.50.0**, zbudowany Go 1.27.0 (`go version -m $(readlink -f $(which deadcode))`); brak flagi `--version` |
| Wymaga | `go` w `PATH` (lokalnie `go1.26.0`) — ładuje pakiety przez `go list` |
| Rejestr | `jezyk-go.json`, wpis `"polecenie": "deadcode"`, próba `deadcode --help` |
| Sąsiedzi | `gotestsum`, `dlv`, `gopls`, `goimports` w `/danaco-nexus/danaco-programs/kod/go/narzedzia`; `golangci-lint` 2.13.2 osobno |

Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` oraz, gdy sesja nie ma zmiennych Go,
`. /etc/profile.d/51-danaco-cache.sh`.

## 3. Pliki tymczasowe i cache

- `deadcode` niczego nie zapisuje (poza opcjonalnymi profilami `-cpuprofile`/`-memprofile`).
- Korzysta z cache Go: `GOCACHE=/danaco-nexus/danaco-cache/go-build`, `GOMODCACHE=/danaco-nexus/danaco-cache/go-mod`.
- **Wspólny `GOMODCACHE` jest od 01.10.2026 zapisywalny dla grupy `programy-zapis`** (konta `admin`,
  `agent`, `danaco-nexus`) — brakujące moduły `deadcode` pobiera przez `GOPROXY` wprost do niego
  (sprawdzone 02.10.2026 na nowym module `github.com/rs/xid`). Stara instrukcja o prywatnym
  `GOMODCACHE="$TMPDIR/go-mod"` jest potrzebna tylko kontu spoza tej grupy. Moduły Go są zapisywane
  tylko do odczytu — nie kasuj ich ręcznie (`rm` odmówi); prywatną pamięć sprząta
  `GOMODCACHE=… go clean -modcache`.
- Próbne moduły zakładaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nigdy w `~`. Nie uruchamiaj
  analizy z flagami zmieniającymi `go.mod` (`-mod=mod`) w cudzych katalogach — skopiuj projekt.

## 4. Pełny przegląd opcji

| Flaga | Znaczenie |
|---|---|
| `deadcode [flagi] pakiety…` | wzorce jak w `go list` (`./...`, `./cmd/...`); punktami startu są tylko pakiety `main` |
| `-test` | dołącza pakiety i binarki testowe jako punkty startu; publiczna funkcja zgłoszona **mimo** `-test` = nie używa jej ani program, ani testy |
| `-filter=REGEX` | raportuj tylko pakiety pasujące do wzorca; domyślnie `<module>` = moduły podanych pakietów; `-filter=` pokazuje wszystko (także bibliotekę standardową) |
| `-generated` | dołącza funkcje z plików wygenerowanych (z komentarzem `// Code generated … DO NOT EDIT.`) |
| `-tags a,b` | dodatkowe tagi budowania, jak `go build -tags` |
| `-whylive=pełna.nazwa` | zamiast listy — najkrótsza ścieżka od `main` do funkcji (preferuje ścieżki statyczne, z pakietów nietestowych, od `main` zamiast `init`) |
| `-json` | tablica obiektów `Package{Name, Path, Funcs[]}`; `Function{Name, Position{File, Line, Col}, Generated, Marker}`; dla `-whylive` — lista `Edge{Initial, Kind, Position, Callee}` |
| `-f='SZABLON'` | szablon `text/template` na każdy rekord `Package` (lub `Edge`) |
| `-cpuprofile`, `-memprofile` | profile wydajności samej analizy |

Zapis nazw dla `-whylive`: `ścieżka/pakietu.Funkcja`, metoda: `ścieżka/pakietu.Typ.Metoda`
(np. `danaco.pl/probadc/faktury.CSV.Eksportuj`).

**Kod wyjścia:** 0 także wtedy, gdy znaleziono martwy kod (sprawdzone); 1 przy błędach (`no main
packages`, `packages contain errors`) i gdy `-whylive` wskazuje funkcję martwą. W bramce CI
sprawdzaj więc treść wyjścia, nie kod (przepis 10).

Czego narzędzie domyślnie nie zgłasza (z `deadcode -h`): metod „znacznikowych” (pusta metoda
interfejsu służąca tylko do ograniczenia implementacji) oraz funkcji z plików wygenerowanych.
Czego nie rozumie: dyrektyw `//go:linkname` — funkcja, do której prowadzi tylko linkname, może być
fałszywie zgłoszona. Funkcja `Example…` bez komentarza `// Output:` to tylko dokumentacja i też jest
martwa.

## 5. Moduł próbny użyty w przepisach

W `$TMPDIR/proba-dc` (`go mod init danaco.pl/probadc`), sprawdzone 29.09.2026:
- `faktury/faktury.go`: `Numer` (używana), `StaryNumer` → `formatujStary` (nieużywane),
  `Walidacja` (tylko w teście), interfejs `Eksporter` z typami `CSV` (tworzony w `Rejestr`) i `XML`
  (nigdy nietworzony), `EksportujWszystko` (woła `Eksportuj` przez interfejs);
- `faktury/gen.go`: `Wygenerowana` z nagłówkiem „Code generated … DO NOT EDIT.”;
- `faktury/specjalny.go`: `//go:build specjalny`, funkcja `TylkoZTagiem`;
- `wtyczki/w.go`: typ `Obsluga` z metodami `Przelew`, `Gotowka`, wołanymi przez
  `reflect.ValueOf(Obsluga{}).MethodByName(nazwa)`;
- `cmd/serwer/main.go` (używa faktur i wtyczek), `cmd/narzedzie/main.go` (z funkcją `nieuzywana`).

## 6. Przepisy krok po kroku

### Przepis 1. Pełny przegląd modułu
```bash
cd "$TMPDIR/proba-dc" && deadcode ./...
```
```
cmd/narzedzie/main.go:7:6: unreachable func: nieuzywana
faktury/faktury.go:7:6: unreachable func: StaryNumer
faktury/faktury.go:9:6: unreachable func: formatujStary
faktury/faktury.go:12:6: unreachable func: Walidacja
faktury/faktury.go:18:12: unreachable func: XML.Eksportuj
```
Czas: 0,32 s. Zauważ: `formatujStary` ma wywołanie, ale od martwej funkcji; `XML.Eksportuj`
jest martwa, bo nigdzie nie powstaje wartość `XML`; `Obsluga.Gotowka` **nie** została zgłoszona
(refleksja, przepis 4).

### Przepis 2. Kod używany tylko przez testy
```bash
deadcode -test ./...
```
Znika `Walidacja` (woła ją `TestWalidacja`), reszta zostaje. Różnica między przebiegiem bez i z
`-test` to lista „API tylko dla testów” — kandydaci do przeniesienia do `_test.go` albo do
usunięcia razem z testem.

### Przepis 3. Dlaczego funkcja jest żywa
```bash
deadcode -whylive=danaco.pl/probadc/faktury.CSV.Eksportuj ./...
```
```
                   danaco.pl/probadc/cmd/serwer.main
  static@L0010 --> danaco.pl/probadc/faktury.EksportujWszystko
 dynamic@L0023 --> danaco.pl/probadc/faktury.CSV.Eksportuj
```
`static@L0010` — zwykłe wywołanie w linii 10; `dynamic@L0023` — wywołanie przez interfejs w linii 23.
Dla funkcji martwej: `deadcode: function danaco.pl/probadc/faktury.StaryNumer is dead code` (kod 1).

### Przepis 4. Refleksja — kod żywy „tylko przez refleksję”
```bash
deadcode -whylive=danaco.pl/probadc/wtyczki.Obsluga.Gotowka ./...
# deadcode: danaco.pl/probadc/wtyczki.Obsluga.Gotowka is reachable only through reflection
```
`MethodByName` sprawia, że wszystkie eksportowane metody typu przekazanego do refleksji uznawane są
za żywe — analiza jest tu zachowawcza (nie zgłosi fałszywie, ale może przeoczyć faktycznie martwą
metodę). Sprawdź ręcznie, czy nazwa `"Gotowka"` gdziekolwiek trafia do `MethodByName`.

### Przepis 5. Kod za tagami budowania i dla innych systemów
```bash
deadcode ./... | grep -c TylkoZTagiem           # 0 — plik bez tagu nie jest kompilowany
deadcode -tags specjalny ./... | grep Tag
# faktury/specjalny.go:5:6: unreachable func: TylkoZTagiem
GOOS=windows deadcode ./...                      # analiza konfiguracji Windows
```
Wynik dotyczy **jednej** konfiguracji GOOS/GOARCH/tagów. Funkcja martwa w jednej konfiguracji może
być żywa w innej — uruchom dla każdej wspieranej i weź część wspólną (przepis 9). Pułapka sprawdzona
na serwerze: plik nazwany `…_linux_arm.go` ma **niejawne** ograniczenie GOOS/GOARCH w nazwie i na
amd64 nie wchodzi do analizy nawet z `-tags`; `go list -tags X -f '{{.GoFiles}}' ./pakiet` pokazuje,
które pliki faktycznie są brane pod uwagę.

### Przepis 6. Pliki wygenerowane
```bash
deadcode -generated ./... | grep gen.go
# faktury/gen.go:5:6: unreachable func: Wygenerowana
```
Martwy kod w plikach generowanych (protobuf, sqlc, stringer) naprawia się w konfiguracji generatora,
nie ręcznie — dlatego domyślnie jest pomijany.

### Przepis 7. Wynik pogrupowany według pakietów
```bash
deadcode -f='{{println .Path}}{{range .Funcs}}{{printf "\t%s\n" .Name}}{{end}}' ./...
```
```
danaco.pl/probadc/cmd/narzedzie
	nieuzywana
danaco.pl/probadc/faktury
	StaryNumer
	formatujStary
	Walidacja
	XML.Eksportuj
```

### Przepis 8. JSON do dalszej obróbki
```bash
deadcode -json ./... > "$TMPDIR/martwe.json"
jq -r '.[] | .Path as $p | .Funcs[] | select(.Generated|not) | "\(.Position.File):\(.Position.Line)\t\($p).\(.Name)"' "$TMPDIR/martwe.json"
```
Pola `Generated` i `Marker` pozwalają odfiltrować wpisy, których nie chcesz ruszać.

### Przepis 9. Część wspólna kilku konfiguracji
```bash
deadcode -f='{{range .Funcs}}{{println .Position}}{{end}}' ./... | sort > "$TMPDIR/linux.txt"
GOOS=windows deadcode -f='{{range .Funcs}}{{println .Position}}{{end}}' ./... | sort > "$TMPDIR/windows.txt"
comm -12 "$TMPDIR/linux.txt" "$TMPDIR/windows.txt"      # martwe w obu konfiguracjach
```

### Przepis 10. Bramka „bez nowego martwego kodu”
```bash
wynik=$(deadcode -test ./...) || exit 1          # błąd ładowania pakietów = porażka
if [ -n "$wynik" ]; then printf '%s\n' "$wynik"; exit 1; fi
```
Kod wyjścia `deadcode` jest 0 mimo znalezisk, więc bramka musi sprawdzać treść. W istniejącym
projekcie z historycznym martwym kodem porównuj z zapisaną listą bazową (`comm -13 baza.txt nowe.txt`).

### Przepis 11. Tylko wybrane pakiety w raporcie
```bash
deadcode -filter='faktury' ./...      # tylko pakiety pasujące do wzorca
deadcode -filter= ./cmd/serwer | wc -l
# 2589 — z pustym filtrem raport obejmuje też bibliotekę standardową (np. cmp.Less) — zwykle bezużyteczne
```

### Przepis 12. Zawsze wszystkie programy naraz
```bash
deadcode ./cmd/narzedzie        # cmd/narzedzie/main.go:7:6: unreachable func: nieuzywana
deadcode ./...                  # pełny obraz
```
Analiza jednego `main` widzi tylko to, co on importuje. W module z wieloma programami (`cmd/*`)
funkcja używana wyłącznie przez `cmd/serwer` zostałaby zgłoszona jako martwa przy analizie samego
`cmd/narzedzie`, gdyby ten importował ten sam pakiet. Do decyzji o usunięciu używaj zawsze `./...`.

### Przepis 13. Biblioteka bez `main`
```bash
deadcode ./faktury
# deadcode: no main packages   (kod 1)
```
Dla bibliotek: `golangci-lint run --enable-only unused ./...` (nieeksportowane) albo napisz mały
program `cmd/przyklad`, który używa publicznego API tak jak klienci, i analizuj go.

### Przepis 14. Jak RTA ocenia typowe wzorce Go (sprawdzone na drugim module próbnym)
Program: typ `Kwota` z metodami `MarshalJSON` i `String`, przekazywany do `json.Marshal`; typ
`Stawka` z metodą `String`, tworzony w gorutynie, ale nigdy nieprzekazywany jako interfejs; mapa
`polecenia` z wartością funkcyjną `eksport`; niepodpięta funkcja `importuj`; `http.HandleFunc` z
funkcją `zdrowie`; `init()` wołające `rejestruj()`.
```
main.go:17:17: unreachable func: Stawka.String
main.go:24:6: unreachable func: importuj
```
Wnioski:
- **metody typu przekazanego jako interfejs są żywe** — `Kwota.String` żyje, choć nikt jej nie
  woła wprost, bo `Kwota` trafia do `any` w `json.Marshal`; ścieżka `-whylive` do `MarshalJSON`
  prowadzi przez `encoding/json.addrMarshalerEncoder` (krawędź `dynamic`);
- **samo utworzenie wartości nie wystarcza** — `Stawka(1)` powstaje, ale nigdy nie staje się
  interfejsem, więc `Stawka.String` jest martwa;
- **wartości funkcyjne w mapach i rejestracje (`http.HandleFunc`) są żywe** — `eksport`, `zdrowie`;
  nieobecna w mapie `importuj` jest martwa, choć ma „poprawną” sygnaturę polecenia;
- **`init` jest punktem startu** — `rejestruj` żyje przez `danaco.pl/dc2.init#1`.

- **metody „znacznikowe” są pomijane** — po dopisaniu interfejsu `Zdarzenie{ zdarzenie() }`, typu
  `Wplata` z pustą metodą `zdarzenie()` i metodą `Opis()` oraz kontroli `var _ Zdarzenie = Wplata{}`
  raport dostał tylko `main.go:45:15: unreachable func: Wplata.Opis`; pusta `zdarzenie()` nie jest
  zgłaszana, a przypisanie do `_` nie ożywia metod typu.

### Przepis 15. Gdy analiza trwa za długo — profil CPU
```bash
deadcode -cpuprofile "$TMPDIR/dc.prof" ./... > /dev/null
go tool pprof -top -nodecount=10 "$TMPDIR/dc.prof"
# Duration: 579.82ms, Total samples = 3550ms (612.26%)  ← analiza równoległa na wielu rdzeniach
```
Najwięcej czasu zajmuje zwykle ładowanie i sprawdzanie typów pakietów (także zależności), a nie
sama RTA. Ogranicz wzorzec do potrzebnych programów albo usuń zbędne zależności z `go.mod`.

### Przepis 16. Przykłady (`Example…`) w testach
Po dodaniu do `faktury/example_test.go` funkcji `ExampleNumer` z komentarzem `// Output: FV/2026/0007`
i `ExampleStaryNumer` **bez** komentarza `// Output:`, `deadcode -test ./...` zgłosił
`faktury/example_test.go:10:6: unreachable func: ExampleStaryNumer`, a `StaryNumer` pozostała
martwa — przykład bez `Output:` nie jest uruchamiany przez `go test`, więc nie daje ani pokrycia,
ani „życia” funkcjom, które woła.

## 7. Jak bezpiecznie usuwać zgłoszony kod

1. Uruchom `deadcode -test ./...` na czystym drzewie git.
2. Dla każdej funkcji potwierdź `-whylive` (musi zwrócić „is dead code”).
3. Sprawdź tekstowo refleksję, szablony i `linkname`: `rg -n 'MethodByName|linkname|"NazwaFunkcji"'`.
4. Sprawdź inne konfiguracje (`GOOS`, `-tags`) — przepis 9.
5. Usuwaj od „liści” (np. najpierw `StaryNumer`, potem ponowny przebieg pokaże, że `formatujStary`
   nadal jest martwa); usunięcie metody może złamać implementację interfejsu — kompilator to zgłosi.
6. `go build ./... && go vet ./... && gotestsum -- -count=1 ./...`, przegląd `git diff`.

`deadcode -h` wprost ostrzega: zgłoszona funkcja nie zawsze jest bezpieczna do usunięcia (np.
martwa metoda wymagana do spełnienia interfejsu, którego nikt nie woła).

## 8. Integracja z innymi programami serwera

- **`golangci-lint`** (2.13.2) — lokalne `unused` i reszta linterów; `deadcode` jako uzupełnienie
  całoprogramowe (na module próbnym: 1 vs 5 zgłoszeń).
- **`gotestsum`** — testy po usunięciu kodu; `gotestsum -- -cover` pokaże, czy pokrycie nie spadło.
- **`gopls`** — „Find references” w edytorze do ręcznego potwierdzenia.
- **`rg`** — wyszukiwanie refleksji i nazw w napisach (krok 3 w sekcji 7).
- **`jq`**, **`comm`** — obróbka wyników JSON i porównania konfiguracji.
- **`bramka`** — dla projektów Go uruchamia `go vet` i `go test`; `deadcode` dodaje się osobno
  (przepis 10), np. w skrypcie CI projektu.
- **`knip`** — odpowiednik dla części TypeScript tego samego repozytorium.

## 9. Wydajność

- Moduł próbny: 0,32 s (real), 1,2 s CPU — analiza wykorzystuje wiele rdzeni.
- Kopia `kosz-fuse` z zależnością `go-fuse`: 0,8 s, łącznie z pobraniem modułów do prywatnego cache.
- Czas rośnie z liczbą **wszystkich** ładowanych pakietów (łącznie z zależnościami), nie tylko
  własnego kodu; RTA jest dużo tańsza niż analiza wskaźników, więc nawet duże programy to zwykle
  sekundy. Gdy trwa dłużej: `-cpuprofile "$TMPDIR/dc.prof"` i `go tool pprof`.
- Cache kompilacji (`GOCACHE`) przyspiesza kolejne przebiegi tylko częściowo — analiza czyta
  źródła i typy od nowa.

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `deadcode: no main packages` | wzorzec obejmuje tylko biblioteki | podaj `./...` z pakietami `main` lub użyj `unused` |
| `mkdir /danaco-nexus/danaco-cache/go-mod/cache/download/…: permission denied` + `packages contain errors` | konto spoza grupy `programy-zapis` (od 01.10.2026 grupa ma zapis) | `id`; awaryjnie `GOMODCACHE="$TMPDIR/go-mod" deadcode ./...` |
| `rm: nie można usunąć … Brak dostępu` przy sprzątaniu | moduły Go są tylko do odczytu | `GOMODCACHE=… go clean -modcache` |
| `packages contain errors` z błędami typów | kod się nie kompiluje | najpierw `go build ./...` |
| `pattern ./...: directory prefix . does not contain main module` | poza modułem Go | `cd` do katalogu z `go.mod` |
| Brak zgłoszeń, choć funkcja „na pewno” nieużywana | refleksja, `init`, inna konfiguracja, inny `main` | `-whylive`, przepisy 4, 5, 12 |
| Zgłoszona funkcja, która działa w produkcji | `//go:linkname`, inny GOOS/tag, wołanie z innego repozytorium | nie usuwaj; sprawdź konfiguracje i użytkowników API |
| Tysiące wpisów z `/danaco-nexus/danaco-programs/kod/go/go/src/…` | `-filter=` (pusty) | domyślny filtr albo własny wzorzec |
| Plik z tagiem pominięty mimo `-tags` | niejawne ograniczenie w nazwie (`_linux_arm.go`, `_windows.go`, `_test.go`) | `go list -tags … -f '{{.GoFiles}}'`, właściwy `GOOS/GOARCH` |
| `deadcode: function "faktury.StaryNumer" not found in program` | skrócona nazwa w `-whylive` | pełna ścieżka importu: `danaco.pl/probadc/faktury.StaryNumer` |
| `function "….(XML).Eksportuj" not found` | zapis metody z nawiasami | `pakiet.XML.Eksportuj` (bez nawiasów i gwiazdki) |
| Bramka przepuszcza martwy kod | kod wyjścia 0 mimo znalezisk | sprawdzaj pusty wynik (przepis 10) |

## 11. Checklista

- [ ] Uruchamiam w katalogu z `go.mod`, na `./...` (wszystkie programy naraz).
- [ ] Projekt się kompiluje (`go build ./...`); brakujące moduły — prywatny `GOMODCACHE` w `$TMPDIR`.
- [ ] Porównuję wynik z `-test` i bez niego.
- [ ] Sprawdzam każdą wspieraną konfigurację (`GOOS`, `-tags`).
- [ ] Przed usunięciem: `-whylive`, wyszukanie refleksji/linkname, przegląd interfejsów.
- [ ] Po usunięciu: build, vet, testy (`gotestsum`), `git diff`.
- [ ] W CI sprawdzam treść wyjścia, nie kod wyjścia.

## 12. Ścieżka nauki

1. **Podstawy:** przepis 1 na module próbnym — zrozum każdy z pięciu wpisów.
2. **Punkty startu:** przepisy 12 i 13 — rola `main`, dlaczego zawsze `./...`.
3. **Testy:** przepis 2 — API tylko dla testów.
4. **Diagnoza:** przepisy 3 i 4 — `-whylive`, ścieżki statyczne/dynamiczne, refleksja.
5. **Konfiguracje:** przepisy 5, 6, 9 — tagi, GOOS, pliki generowane, część wspólna.
6. **Automatyzacja:** przepisy 7, 8, 10, 11 — szablony, JSON, bramka z listą bazową.
7. **Zaawansowane:** zasada działania RTA (typy tworzone vs. metody), ograniczenia (`linkname`),
   łączenie z `golangci-lint` i `gopls` w procesie porządkowania (sekcja 7).

## 13. Licencja

`deadcode` jest częścią `golang.org/x/tools` — licencja **BSD-3-Clause**; swobodne użycie
komercyjne.
