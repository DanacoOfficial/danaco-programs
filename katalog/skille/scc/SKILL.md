---
name: scc
description: "scc 4.1.0 (Sloc, Cloc and Code) — liczy wiersze kodu, komentarzy i pustych oraz złożoność cyklomatyczną w podziale na języki (ponad 300) albo pliki, wykrywa duplikaty, pliki zminifikowane i wygenerowane, liczy unikalne linie (ULOC, DRYness), szacuje koszt COCOMO i LOCOMO; z historii gita robi raporty hotspotów (złożoność × częstość zmian), sprzężeń plików i autorów (bus factor); wynik w tabeli, JSON, CSV, SQL, OpenMetrics, samodzielnym raporcie HTML, a także jako serwer MCP. Sięgaj po ten skill przy „rozmiar repozytorium w wierszach kodu według języka (sloc, cloc)”, „przed planowaniem dużej zmiany albo wyceną (COCOMO)”, „najbardziej złożone pliki projektu (--by-file -s complexity)”, „które pliki zmieniają się razem”, „kto zna ten kod”, „podział pracy na kilku agentów według rozmiaru”."
---

# scc — statystyki kodu, złożoność i raporty z historii gita

## 1. Do czego służy i kiedy po niego sięgać

`scc` to jedno bardzo szybkie polecenie w Go, które przechodzi katalog, rozpoznaje język każdego
pliku po rozszerzeniu i zawartości, i liczy: pliki, wiersze łącznie, puste, komentarze, wiersze
kodu oraz **złożoność cyklomatyczną** (liczbę rozgałęzień: `if`, `for`, `while`, `case`, `&&`,
`||`…). Do tego dokłada rzeczy, których nie ma zwykły licznik wierszy: szacunek kosztu i czasu
wytworzenia (COCOMO), wykrywanie duplikatów i plików wygenerowanych, liczbę **unikalnych** wierszy
(ULOC — miara powtarzalności kodu) oraz — jeśli katalog jest repozytorium gita — raporty oparte na
historii zmian: hotspoty, sprzężenia plików i rozkład autorów.

Sięgaj po `scc`, gdy:

- ktoś pyta „ile ten projekt ma linii kodu”, „w jakich językach jest napisany”, „jak duży jest” —
  odpowiedź w tabeli w ułamku sekundy;
- **orientujesz się w nieznanym repozytorium** przed pierwszą edycją: `scc` od razu pokazuje, gdzie
  jest masa kodu i gdzie siedzi złożoność (to skrót do sekcji „mapa repozytorium” w metodzie pracy
  w dużym repo);
- planujesz dużą zmianę albo refaktoryzację i chcesz wiedzieć, które pliki są najbardziej ryzykowne
  (`--by-file -s complexity`, `--hotspots`);
- **dzielisz pracę między kilku agentów** — rozmiar i złożoność plików to naturalne kryterium
  podziału na rozłączne części;
- potrzebujesz liczby do wyceny albo do raportu (COCOMO, koszt, osobomiesiące) albo maszynowego
  wyniku do dalszego przetwarzania (JSON, CSV, SQL).

Kiedy **nie** `scc`:

- gdy chcesz wykryć **błędy** w kodzie, a nie go zmierzyć — to `ruff`, `mypy`, `basedpyright`,
  `golangci-lint`, `staticcheck`, `oxlint`, `shellcheck` albo bramka `bramka`;
- gdy potrzebujesz najprostszej liczby SLOC — to też `scc` (`--no-cocomo`, `--no-complexity`);
  `tokei` wycofano 02.10.2026 (sekcja 6: „Po wycofaniu `tokei`”);
- gdy liczysz coś w jednym pliku tekstowym bez pojęcia języka — wystarczy `wc -l`;
- jeśli znasz klasyczny `cloc` — `scc` jest jego znacznie szybszym zamiennikiem (Go, zrównoleglony)
  i umie wprost format `cloc-yaml`, więc nie ma powodu instalować `cloc` osobno.

## 2. Instalacja i ścieżki na serwerze

`scc` jest w PATH każdej sesji (`/danaco-nexus/danaco-programs/bin/scc` → binarka w
`/danaco-nexus/danaco-programs/kod/narzedzia/scc`). Sprawdzenie:

```bash
scc --version      # scc version 4.1.0
```

Program jest samodzielną binarką Go — nie ma zależności, nie potrzebuje sieci ani interpretera.
Wpis w rejestrze: dział `kod` (`grep -l '"scc"' /danaco-nexus/danaco-programs/katalog/rejestr/*.json`).

## 3. Pliki tymczasowe i pamięć podręczna

`scc` domyślnie **niczego nie zapisuje** — czyta pliki i wypisuje wynik na standardowe wyjście.
Katalog projektu zostaje nietknięty. Kiedy zapisujesz raport (`-o`, `--report=…`), kieruj go poza
projekt, do `$TMPDIR`:

```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/$(id -un)/tmp
scc --format html-table -o "$TMPDIR/rozmiar.html" .
```

Nie ma pamięci podręcznej między uruchomieniami — każdy przebieg liczy od nowa (i tak jest szybki:
setki tysięcy plików w kilka sekund). Konfigurację można trzymać w `./.sccconfig` (projekt) albo
globalnie przez `SCC_CONFIG_PATH`; kolejność ważności: globalny < projektowy < flagi z wiersza
poleceń.

## 4. Przegląd opcji i podkomend

`scc [flagi] [pliki lub katalogi]`. Bez argumentów liczy bieżący katalog.

Podstawowe:

| Flaga | Działanie |
|---|---|
| `--by-file` | wiersz na plik zamiast zbiorczo na język |
| `-s, --sort <pole>` | sortowanie: `files`, `lines`, `code`, `comments`, `blanks`, `complexity`, `name` |
| `-i, --include-ext a,b` | tylko te rozszerzenia (np. `-i py,go`) |
| `--exclude-dir a,b` | pomiń katalogi (domyślnie `.git,.hg,.svn`) |
| `-M, --not-match <regex>` | pomiń pliki pasujące do wzorca (np. testy) |
| `--count-as jsp:html` | licz nieznane rozszerzenie jako podany język |
| `--count-as-pattern '*_spec.rb:Ruby Spec:Ruby'` | wydziel pliki wg wzorca ścieżki jako osobną kategorię |
| `--no-cocomo` | bez szacunku kosztu (krótsza tabela) |
| `--no-complexity` | nie licz złożoności (szybciej na ogromnych repo) |
| `--no-gen` / `--no-min` | pomiń pliki wygenerowane / zminifikowane |
| `--dryness` / `--uloc` | pokaż unikalne wiersze i wskaźnik powtarzalności |

Formaty wyjścia (`--format`): `tabular` (domyślny), `wide`, `csv`, `csv-stream`, `json`, `json2`,
`cloc-yaml`, `html`, `html-table`, `sql`, `sql-insert`, `openmetrics`. Zapis do pliku: `-o plik`.

Raport HTML (samodzielny, do wysłania): `--report` albo `--report=out.html`, z
`--report-title "nazwa"` i `--report-skip cocomo`.

Raporty z historii gita (działają tylko w repozytorium gita; okno historii ustawia `--depth`,
domyślnie 1000 commitów, `0` = cała historia — na dużych repo wolne):

| Flaga | Raport |
|---|---|
| `--hotspots` | pliki wg złożoność × częstość zmian (gdzie najczęściej grzebano w skomplikowanym kodzie) |
| `--coupling` | pary plików, które zmieniają się razem |
| `--coupling-for <plik>` | „promień rażenia”: co zwykle zmienia się razem z danym plikiem |
| `--coupling-weighted` | sprzężenia ważone złożonością (złożone pary wyżej niż churn plików danych) |
| `--by-author` | rozkład autorów, bus factor, ostatni edytujący |
| `--buckets N` | rozdzielczość osi czasu w raportach czasowych |

COCOMO stroisz przez `--avg-wage` i `--cocomo-project-type` (`organic`, `semi-detached`,
`embedded`, albo własne `custom,a,b,c,d`).

`scc mcp` uruchamia go jako serwer MCP (narzędzie liczenia kodu dla modelu) — na tym serwerze
katalog programów ma jednak własny serwer MCP `danaco-programy`, więc tryb MCP `scc` zwykle nie
jest potrzebny.

### Jak `scc` rozpoznaje język i co liczy jako „kod”

Język ustala się po rozszerzeniu pliku, a dla plików bez jednoznacznego rozszerzenia (np. skrypty
bez `.sh`) — po szebangu i heurystyce zawartości. „Kod” to wiersze, które nie są ani puste, ani
komentarzem; `scc` zna składnię komentarzy każdego z ponad 300 języków, więc `#`, `//`, `/* */`,
`<!-- -->`, `"""…"""` są liczone jako komentarz, nie kod. Złożoność liczy się przez zliczanie słów
kluczowych rozgałęzień właściwych dla danego języka (`if`, `for`, `while`, `switch`/`case`,
`&&`, `||`, `?`, `catch`…), a nie przez pełny parser — dlatego jest szybka i przybliżona: służy do
porównań („który plik jest bardziej pogmatwany”), nie do metryki bezwzględnej. Pliki oznaczone jako
**wygenerowane** (nagłówek „generated”, typowe artefakty) i **zminifikowane** (bardzo długie
wiersze) są wykrywane i można je odciąć (`--no-gen`, `--no-min`), żeby nie zawyżały statystyk.

### Pola wyniku `--format json2` (dla agenta i skryptów)

W `languageSummary` każdy język ma m.in.: `Name`, `Count` (liczba plików), `Lines`, `Code`,
`Comment`, `Blank`, `Complexity`, `WeightedComplexity`, `Bytes`, `ULOC` (unikalne wiersze).
Z `--by-file` dochodzi tablica `Files` z tymi samymi polami per plik. To stabilny kontrakt do
budowania własnych zestawień — np. posortować pliki po `Complexity` albo policzyć udział `Code`
w `Lines` jako miarę „gęstości” modułu.

### Kody wyjścia i użycie w bramce/CI

`scc` zwraca 0 przy powodzeniu. Sam w sobie nie jest bramką (nie ma progów „za dużo/za złożone”),
ale łatwo zrobić z niego bramkę w skrypcie: policz złożoność albo rozmiar przez `--format json2`,
wczytaj w `jq`/Pythonie i zwróć niezerowy kod, gdy przekroczony próg. Przykład prostej reguły
„żaden plik nie powinien przekraczać złożoności 200”:

```bash
scc --by-file --format json2 . \
  | python3 -c 'import json,sys; z=[f for l in json.load(sys.stdin)["languageSummary"] for f in l["Files"] if f["Complexity"]>200]; [print("ZBYT ZLOZONY", f["Location"], f["Complexity"]) for f in z]; sys.exit(1 if z else 0)'
```

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

**5.1. Rozmiar i skład językowy repozytorium.**
```bash
scc /danaco-nexus/danaco-programs/kod/bramka
```
Tabela: język, pliki, wiersze, puste, komentarze, kod, złożoność, na końcu COCOMO. Dla modułu
bramki: 13 plików Pythona, 2410 wierszy kodu, złożoność 1102.

**5.2. Bez COCOMO (sama tabela liczb), np. do szybkiego porównania dwóch katalogów.**
```bash
scc --no-cocomo src/ tests/
```

**5.3. Najbardziej złożone pliki — kandydaci do refaktoryzacji i uwagi w przeglądzie.**
```bash
scc --by-file -s complexity --no-cocomo .
```
Wypisuje pliki od najwyższej złożoności. W module bramki na czele `jezyk_python.py` (złożoność 193)
i `py_wydmuszki.py` (145) — tam siedzi najwięcej rozgałęzień, więc tam najłatwiej o błąd.

**5.4. Tylko wybrane języki.**
```bash
scc -i py,go,rs .          # pomiń resztę
scc -M '_test\.go$' .      # policz Go bez plików testowych
```

**5.5. Wynik maszynowy dla innego programu albo agenta.**
```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/$(id -un)/tmp
scc --format json2 -o "$TMPDIR/scc.json" .
# json2 ma podsumowanie języków z bajtami, kodem, złożonością i ULOC
```

**5.6. Samodzielny raport HTML do wysłania (bez kosztu COCOMO).**
```bash
scc --report=$TMPDIR/repo.html --report-title "danaco-nexus" --report-skip cocomo .
```
Plik jest kompletny (style w środku) — można go otworzyć albo wysłać przez `SendUserFile`.

**5.7. Wycena rzędu wielkości (COCOMO) z realistyczną stawką.**
```bash
scc --avg-wage 200000 --cocomo-project-type semi-detached .
```
Traktuj wynik jako rząd wielkości, nie kosztorys — COCOMO liczy z samego rozmiaru kodu.

**5.8. Powtarzalność kodu (ULOC / DRYness).**
```bash
scc --uloc --dryness .
```
Duża różnica między wierszami kodu a unikalnymi (ULOC) i niski wskaźnik DRYness = dużo kopiuj-wklej;
warto poszukać wspólnego kodu do wydzielenia.

**5.9. Hotspoty — gdzie grzebano najczęściej w skomplikowanym kodzie (repozytorium gita).**
```bash
scc --hotspots --depth 500 .
```
Łączy złożoność z częstością zmian z ostatnich 500 commitów. Plik wysoko na tej liście to
naturalny cel testów i przeglądu.

**5.10. Co zmienia się razem z danym plikiem (promień rażenia zmiany).**
```bash
scc --coupling-for shared/contract.json .
```
Zanim ruszysz `contract.json`, zobacz, które pliki historycznie zmieniały się razem z nim — to
lista miejsc, które prawdopodobnie też trzeba dotknąć.

**5.11. Kto zna dany kod (bus factor).**
```bash
scc --by-author --depth 0 .
```
Rozkład autorstwa po całej historii; niski bus factor (kod znany jednej osobie) to ryzyko.

**5.12. Podział pracy między agentów według rozmiaru.**
```bash
scc --by-file -s code --format csv --no-cocomo . > $TMPDIR/pliki.csv
# potem rozdziel wiersze CSV round-robin na N list — każdy agent dostaje podobną masę kodu
```

**5.13. Porównanie dwóch katalogów albo dwóch wersji.**
```bash
scc --format json2 stara/ > $TMPDIR/stara.json
scc --format json2 nowa/  > $TMPDIR/nowa.json
# różnicę Code/Complexity policz w jq albo Pythonie - widać, gdzie urósł kod i złożoność
```

**5.14. Sprzężenia ważone złożonością (pomija churn plików danych).**
```bash
scc --coupling-weighted --depth 800 .
```
Zwykłe `--coupling` wypycha na górę pliki, które zmieniają się często, ale są proste (dane,
tłumaczenia). `--coupling-weighted` promuje pary złożonych plików — to one niosą ryzyko regresji.

**5.15. Oś czasu aktywności repozytorium.**
```bash
scc --by-author --buckets 24 --depth 0 .
```
`--buckets` dzieli historię na przedziały czasu — widać, kiedy projekt rósł najintensywniej.

**5.16. Liczenie z uwzględnieniem plików ignorowanych przez git.**
```bash
scc --count-ignore .        # domyślnie scc szanuje .gitignore/.ignore; ta flaga każe liczyć też je
```

**5.17. Wykluczenie wielu śmieciowych katalogów naraz (typowy front-end).**
```bash
scc --exclude-dir node_modules,dist,build,.next,.turbo,coverage,.venv,target .
```

### Plik konfiguracyjny `.sccconfig`

Zamiast powtarzać te same flagi, trzymaj je w pliku. `scc` czyta (w kolejności rosnącej ważności):
plik globalny wskazany przez `SCC_CONFIG_PATH`, potem `./.sccconfig` w katalogu projektu, na końcu
flagi z wiersza poleceń. Typowa zawartość projektowa dla front-endu:

```
--exclude-dir node_modules,dist,build,.next,coverage
--no-gen
--no-min
```

Dzięki temu `scc .` w tym projekcie zawsze liczy to, co trzeba, a każdy agent i człowiek dostają te
same liczby. Plik `.sccconfig` to jedyny plik `scc` w projekcie — nie zapisuje on tam niczego więcej.

### Języki i `--count-as` w praktyce

`scc --languages` wypisuje wszystkie rozpoznawane języki z ich rozszerzeniami. Gdy projekt używa
nietypowego rozszerzenia dla znanego języka (np. szablony `.njk` jako HTML), użyj `--count-as`:

```bash
scc --count-as njk:html,vue:html .
```

Gdy chcesz policzyć pewien wzorzec ścieżek jako **osobną kategorię** (np. wydzielić testy albo
migracje z ogólnej sumy języka):

```bash
scc --count-as-pattern '**/migrations/*.py:Migracje:Python' \
    --count-as-pattern '*_test.go:Testy Go:Go' .
```

### Pełny przykład hotspotów z odczytem

```bash
scc --hotspots --depth 500 --no-cocomo .
```

Wynik to lista plików uszeregowana malejąco według iloczynu złożoności i liczby zmian w ostatnich
500 commitach. Czytaj ją tak: plik na górze jest jednocześnie skomplikowany **i** często ruszany —
to najgorszy możliwy zestaw z punktu widzenia ryzyka regresji. Zanim go dotkniesz, sprawdź jego
pokrycie testami (`bramka --jakosc` po zmianie) i rozważ rozbicie na mniejsze części. Plik złożony,
ale nieruszany od dawna, jest niżej — jest ryzykowny w zmianie, ale skoro nikt go nie tyka, ryzyko
się nie materializuje. Plik prosty, ale często zmieniany (np. `contract.json`), też jest niżej mimo
częstych zmian, bo niska złożoność oznacza małe ryzyko błędu przy edycji.

## 6. Integracja z innymi programami serwera

- **Metoda pracy w dużym repo:** `scc` to pierwszy krok orientacji — mapa rozmiaru i złożoności,
  zanim cokolwiek zmienisz. `--hotspots` i `--coupling-for` liczą „zasięg zmiany”, o którym mówi ta
  metoda, wprost z historii gita.
- **`bramka`:** `scc` mierzy kod, `bramka` go sprawdza (lint, typy, testy dotknięte zmianą, mutacje).
  Naturalna kolejność: `scc` żeby zrozumieć skalę i wybrać, gdzie patrzeć; `bramka` żeby wymusić
  jakość zmiany.
- **Wynik CSV/JSON** karmi dowolny skrypt Pythona albo `jq`; `--format sql` ładuje statystyki do
  bazy do porównań w czasie.

### Po wycofaniu `tokei` (02.10.2026) — przepisy przeniesione do `scc`

`tokei` zdjęto z rejestru: w próbie audytu (repozytorium `backend`, 375 plików `.py`) oba programy
dały te same liczby plików i wierszy w 0,012 s, a `scc` dodaje złożoność, COCOMO i historię gita.
Różnice, o których trzeba pamiętać przy porównaniu ze starszym raportem z `tokei` (sprawdzone 02.10.2026
na repozytorium próbnym, `scc` 4.1.0):

| Sytuacja | `scc` | dawny `tokei` |
|---|---|---|
| docstring Pythona (`"""…"""`) | komentarz | kod — stąd np. 90 wobec 45 komentarzy na module `bramka` |
| Markdown | tekst i bloki kodu razem jako `Code` (6 z 8 wierszy pliku próbnego) | tekst jako komentarze, bloki kodu jako języki osadzone |
| katalogi ukryte (`.github/`) | liczone domyślnie | tylko z `--hidden` |
| nieznane rozszerzenie | `--verbose`: `skipping file unknown extension: dziennik.log` | `-v`: `Unknown extension: log` |

Przepisy z dawnego skilla `tokei` w wersji `scc` (wszystkie sprawdzone):

```bash
scc --format json2 src   | jq '.languageSummary[]|{Name,Code}' -c   # kod produkcyjny
scc --format json2 tests | jq '.languageSummary[]|{Name,Code}' -c   # kod testów → proporcja
git diff --name-only | xargs -r scc --by-file --no-cocomo           # rozmiar plików dotkniętych zmianą
scc --by-file --no-cocomo --include-ext yml,yaml,tf,hcl .           # pliki CI i infrastruktury
scc --verbose . 2>&1 | grep -i 'unknown extension'                  # czego scc nie rozpoznał
```

Proporcja testów do kodu to tylko szybki sygnał w audycie; o jakości testów mówi `bramka --jakosc`
(pokrycie i mutacje). W raporcie zawsze podaj datę, wersję (`scc 4.1.0`) i listę wykluczeń.

### `scc` a `lizard` — złożoność repo vs złożoność funkcji

`scc` liczy złożoność **na plik i na język** — mówi „ten plik jest pogmatwany”. `lizard` (też na
serwerze) liczy złożoność cyklomatyczną **na funkcję** i wskazuje konkretne funkcje przekraczające
próg, z liczbą parametrów i długością. Kolejność w praktyce: `scc --by-file -s complexity` wskazuje
najgorszy plik, potem `lizard <ten plik>` pokazuje, która funkcja w nim jest do rozbicia. `scc`
zawęża, `lizard` celuje.

### Jak czytać kolumny tabeli

- **Code vs Lines** — udział kodu w całości; bardzo niski (dużo `Blank`/`Comment`) bywa OK dla
  dokumentacji, ale w module logiki może znaczyć rozwleczenie.
- **Comment do Code** — skrajności w obie strony są podejrzane: zero komentarzy w złożonym module
  albo więcej komentarza niż kodu (często zakomentowany, martwy kod — sprawdź).
- **Complexity do Code** — gęstość rozgałęzień. Wysoka wartość na małym pliku to kandydat do
  uproszczenia; `WeightedComplexity` uwzględnia rozmiar, więc lepiej porównuje pliki różnej długości.
- **ULOC znacznie mniejsze niż Code** — dużo powtarzalnych wierszy; szukaj kopiuj-wklej.

## 7. Wydajność

`scc` jest zrównoleglony i liczony w Go — na serwerze z 32 rdzeniami przechodzi duże repozytoria
w sekundy. Na bardzo dużych drzewach:

- `--no-complexity` pomija liczenie rozgałęzień (najdroższy krok) i znacząco przyspiesza;
- raporty gita z `--depth 0` (cała historia) potrafią być wolne — zostaw domyślne 1000 albo podaj
  mniejsze okno;
- `--exclude-dir node_modules,dist,.venv,target` odcina masę plików zależności, których zwykle nie
  chcesz liczyć.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczby ogromne, dużo „języków” typu JSON/CSS | policzone `node_modules`, `dist`, `.venv`, dane | `--exclude-dir node_modules,dist,.venv,vendor,target` |
| raporty gita puste albo błąd | katalog nie jest repozytorium gita, albo `--depth` obejmuje zero commitów | uruchom w repo; sprawdź `git log`; zwiększ `--depth` |
| plik liczony jako zły język | nietypowe rozszerzenie | `--count-as ext:Język` |
| wygenerowany/zminifikowany kod zawyża wynik | brak filtra | `--no-gen --no-min` |
| COCOMO daje absurdalną kwotę | domyślna stawka i model organic | `--avg-wage …`, `--cocomo-project-type`, albo `--no-cocomo` |
| chcę policzyć testy osobno | są wliczone do języka | `--count-as-pattern '*_test.go:Go Test:Go'` |
| raport HTML nie chce się zapisać w projekcie | katalog projektu nie jest miejscem na wyniki narzędzi | kieruj `-o` do `$TMPDIR` |

## 9. Checklista

- [ ] Duże katalogi zależności wykluczone (`--exclude-dir`).
- [ ] Do orientacji: `scc` (skład) i `scc --by-file -s complexity` (ryzyko).
- [ ] Wynik dla innego programu: `--format json2|csv -o $TMPDIR/…`, nie do projektu.
- [ ] Raporty gita tylko w repozytorium; rozsądny `--depth`.
- [ ] COCOMO traktowane jako rząd wielkości, nie kosztorys.

## 10. Ścieżka nauki

1. **Podstawa:** `scc .` w kilku projektach — naucz się czytać kolumny (kod vs komentarze vs
   złożoność).
2. **Orientacja:** `scc --by-file -s complexity` przed pierwszą edycją nieznanego repo.
3. **Filtry:** `--exclude-dir`, `-i`, `-M`, `--count-as-pattern` — policz dokładnie to, co chcesz.
4. **Maszynowo:** `--format json2/csv` do skryptów i podziału pracy.
5. **Historia gita:** `--hotspots`, `--coupling-for`, `--by-author` — od statystyki rozmiaru do
   decyzji, gdzie skupić testy i uwagę.
6. **Raport:** `--report` jako artefakt do wysłania zespołowi.

## 11. Śledzenie rozmiaru i złożoności w czasie

Żeby zobaczyć, jak repozytorium rośnie, zapisuj metryki po każdym większym scaleniu w stałym
formacie i porównuj. Dwie drogi:

- **SQL** — `scc --format sql-insert -o $TMPDIR/scc.sql .` daje gotowe `INSERT`-y do wrzucenia do
  bazy (np. SQLite w pamięci podręcznej konta), z których łatwo o wykres kodu i złożoności w czasie.
- **OpenMetrics** — `scc --format openmetrics .` wypluwa metryki w formacie zgodnym z Prometheusem,
  jeśli chcesz podpiąć rozmiar repo pod monitoring.

Nie trzymaj tych plików w projekcie — kieruj je do `$TMPDIR` albo do katalogu danych narzędzia poza
strefą projektową.

## 12. Uwaga o kolejności i pierwszeństwie flag

Ustawienia nakładają się w kolejności: globalny `.sccconfig` (`SCC_CONFIG_PATH`) → projektowy
`./.sccconfig` → flagi w wierszu poleceń, gdzie każda kolejna warstwa nadpisuje poprzednią. Gdy
wynik zaskakuje (np. coś jest liczone mimo `--exclude-dir`), sprawdź, czy projektowy `.sccconfig`
nie ustawia czegoś sprzecznego — flaga z wiersza poleceń wygrywa, więc możesz ją dołożyć wprost,
żeby wymusić swoje.

