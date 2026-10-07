---
name: qsv
description: "qsv 23.0.1 — bardzo szybkie operacje na CSV (76 podkomend, silnik Rust + jemalloc, Polars): statystyki i typy (`stats`), tabele częstości (`frequency`), filtrowanie regexem (`search`), wybór/porządek kolumn (`select`), sortowanie i deduplikacja (`sort`/`dedup`), łączenie (`join`/`joinp`), SQL na CSV przez Polars (`sqlp`), walidacja RFC4180 i JSON Schema (`validate`/`schema`), konwersje (Excel/Parquet/SQLite/JSON przez `to`/`excel`/`json`). Sięgaj po ten skill przy „policz/przefiltruj/zsumuj kolumny CSV\", „statystyki zbioru\", „połącz dwa pliki CSV po kluczu\", „SQL na CSV\", „sprawdź poprawność/schemat CSV\", „CSV do Excela/Parquet\". Do złożonej logiki analitycznej użyj Pythona (pandas/polars) w `python-narzedzia`; do JSON `jq`."
license: qsv — MIT lub Unlicense (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# qsv — szybkie operacje na CSV

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`qsv` to zestaw 76 podkomend do pracy z plikami CSV/TSV w wierszu poleceń — od liczenia wierszy i
statystyk, przez filtrowanie i łączenie, po SQL i walidację. Napisany w Rust z alokatorem jemalloc i
przetwarzaniem strumieniowym, radzi sobie z plikami znacznie większymi niż pamięć, a operacje wykonuje w
ułamkach sekund tam, gdzie skrypt w Pythonie startowałby dłużej. Podkomendy łączy się potokiem (`|`), z
`-` jako oznaczeniem standardowego wejścia.

**Mocne strony na tym serwerze:**
- Prędkość: statystyki 500 000 wierszy policzone w **0,26 s** (zweryfikowano) dzięki równoległości i jemalloc.
- Kompletność: `stats`, `frequency`, `search`, `select`, `sort`, `dedup`, `join`, `sqlp` (SQL Polars),
  `validate`, `schema`, konwersje do Excela/Parquet/SQLite — w jednym narzędziu.
- Przetwarzanie strumieniowe i `extsort`/`extdedup` dla plików większych niż RAM.
- SQL na plikach CSV przez silnik Polars (`sqlp`) — agregacje i złączenia znaną składnią.

**Kiedy NIE używać i czym zastąpić:**
- **Złożona analiza/model danych** (wiele kroków, wykresy, ML) → Python z pandas/polars w
  `python-narzedzia`; qsv jest do szybkich, jednorazowych operacji i potoków, nie do rozbudowanej analityki.
- **Dane w JSON, nie CSV** → `jq` (qsv ma `json`/`jsonl` do konwersji, ale samą strukturą JSON operuje jq).
- **Arkusz z formułami/formatowaniem** → narzędzia Excela/`xlsx`; qsv `excel`/`to xlsx` przenosi dane,
  nie zachowuje formuł ani stylów.
- **Jednorazowe zajrzenie do małego pliku** → `column -s, -t`/`less` wystarczy; qsv opłaca się przy
  operacjach (filtr, agregacja) i większych zbiorach.

**Konkretny obieg danych na tym serwerze.** Plik CSV z dostawy (eksport z systemu, zrzut z bazy) najpierw
przechodzi `qsv sniff` (delimiter, kodowanie, typy) i `qsv validate` (poprawność RFC4180), potem `qsv
stats`/`frequency` daje szybki obraz zawartości (typy, zakresy, rozkłady, wartości puste). Właściwe
przetworzenie — filtr, złączenie ze słownikiem, agregacja — robi `sqlp` albo łańcuch `search`/`select`/
`join`, a wynik ląduje w Excelu (`to xlsx`), Parquet do analityki albo bazie (`to sqlite`). Dla powtarzalnej
dostawy raz wygenerowany `schema` staje się bramką: każdy kolejny plik `validate` sprawdza względem niego,
a niezgodność (nowa kolumna, zły typ) kończy się kodem błędu, zanim dane trafią dalej.

## 2. Ścieżki na serwerze

```
qsv --version   # qsv 23.0.1-jemalloc … polars-0.55.1 … (x86_64 … Rust 1.98)
command -v qsv    # /danaco/programy/bin/qsv  ->  exec /danaco/programy/kod/qsv/program/qsv
qsv --list        # 76 podkomend
```

`/danaco/programy/bin/qsv` to **skrypt-uruchamiacz** (`#!/bin/sh` + `exec …/kod/qsv/program/qsv "$@"`),
bez specjalnych zmiennych środowiska. Wersja 23.0.1 jest zbudowana z jemalloc, wątkiem tła, Polars 0.55,
Luau i innymi rozszerzeniami. Rejestr: `/danaco/programy/katalog/rejestr/dane.json`, dział `dane`, próba
`qsv --version`. Praca headless, CPU (16 rdzeni wykorzystywanych przez część podkomend).

## 3. Pliki tymczasowe, indeksy i cache

- **Indeks** (`qsv index plik.csv`) tworzy plik `plik.csv.idx` obok danych — przyspiesza `count`, `slice`,
  `sample`, `stats` (dostęp swobodny zamiast liniowego). Indeks jest **nieaktualny po zmianie pliku** —
  qsv to wykrywa po czasie modyfikacji i przebudowuje albo ostrzega; usuwa go `qsv clean`.
- Część podkomend (`stats`, `frequency`, `schema`) zapisuje pliki pomocnicze obok danych (`*.stats.csv`,
  `*.schema.json`, cache) — przy pracy na plikach projektu kieruj wejście/wyjście do `$TMPDIR`.
- **`stats` ma pamięć podręczną wyników** — kolejne podkomendy (`frequency`, `schema`, `tojsonl`) potrafią
  z niej korzystać, przyspieszając potok; `qsv clean` czyści pliki generowane przez qsv.
- Duże pliki: `extsort`/`extdedup` używają dysku zamiast RAM — kieruj ich pliki tymczasowe do `$TMPDIR`.
- Próby i dane testowe trzymaj w `$TMPDIR` (`/danaco/cache/konta/$USER/tmp`), nie w projekcie ani `~`.

## 4. Przegląd podkomend (najważniejsze z 76)

| Grupa | Podkomendy |
|---|---|
| Podgląd/metadane | `count`, `headers`, `table`, `color`, `flatten`, `sniff`, `slice`, `sample`, `lens` |
| Selekcja/filtr | `select`, `search`, `searchset`, `exclude`, `dedup`, `sort`, `sortcheck`, `reverse` |
| Statystyka | `stats`, `moarstats`, `frequency`, `pragmastat` |
| Łączenie/kształt | `cat`, `join`, `joinp`, `pivotp`, `transpose`, `explode`, `implode`, `split`, `partition` |
| SQL/skrypty | `sqlp` (SQL Polars), `luau`, `template`, `apply`, `replace` |
| Walidacja/schemat | `validate` (RFC4180 / JSON Schema), `schema`, `safenames`, `fixlengths` |
| Konwersje | `excel`, `json`, `jsonl`, `tojsonl`, `to` (Parquet/XLSX/SQLite/PostgreSQL), `readstat`, `geoconvert` |
| Duże pliki | `index`, `extsort`, `extdedup`, `snappy` (kompresja) |

Wspólne opcje: `-s/--select` (kolumny), `-d/--delimiter`, `--no-headers`, `-o/--output`, `-` (stdin).
`qsv <podkomenda> --help` daje pełną listę opcji danej podkomendy.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Plik próbny `dane.csv`: kolumny `id,klient,kwota,miasto`, 5 wierszy (klienci z powtórzeniami, miasta).

### Przepis 1. Szybkie policzenie wierszy (`count`)
```bash
qsv count dane.csv
```
Sprawdzono: `5`. `count` jest natychmiastowy, a z indeksem (`qsv index`) działa w stałym czasie niezależnie
od rozmiaru pliku (czyta liczbę z indeksu, nie skanuje). To pierwszy krok oceny zbioru — ile w ogóle rekordów.
Dla plików bez nagłówka dodaj `--no-headers`, inaczej pierwszy wiersz nie jest liczony jako dane.

### Przepis 2. Statystyki i typy kolumn (`stats`)
```bash
qsv stats dane.csv | qsv table
```
Sprawdzono: `stats` wnioskuje typ każdej kolumny (Integer/String) i liczy sum, min, max, mean, stddev,
wariancję, nullcount i więcej; `qsv table` wyrównuje wynik do czytelnych kolumn. Dla `kwota` dostajemy
sum 5350, mean 1070, stddev 860 — pełny obraz rozkładu jednym poleceniem. `--everything` włącza dodatkowe
metryki (mediana, kwartyle, mody), kosztem czasu.

### Przepis 3. Nazwy i wybór kolumn (`headers`, `select`)
```bash
qsv headers dane.csv                 # ponumerowana lista kolumn
qsv select klient,kwota dane.csv     # tylko wybrane, w tej kolejności
qsv select '!id' dane.csv            # wszystkie OPRÓCZ id
```
Sprawdzono: `headers` numeruje kolumny (do wskazywania po indeksie), `select` wybiera, zmienia kolejność,
duplikuje lub (z `!`) odrzuca kolumny. `select` przyjmuje nazwy, indeksy (`1-3`) i zakresy — podstawowe
narzędzie do przygotowania podzbioru danych przed dalszą operacją.

### Przepis 4. Filtrowanie regexem (`search`)
```bash
qsv search -s klient Kowalski dane.csv | qsv select id,kwota -
```
Sprawdzono: `search -s klient Kowalski` przepuszcza tylko wiersze, gdzie kolumna `klient` pasuje do wzorca
(wynik: id 1 i 3); potok `| qsv select id,kwota -` (z `-` = stdin) zawęża kolumny. `search` bez `-s`
szuka we wszystkich kolumnach; `--invert-match` odwraca, `searchset` filtruje po zbiorze wzorców z pliku.

### Przepis 5. Tabela częstości (`frequency`)
```bash
qsv frequency -s miasto dane.csv
```
Sprawdzono: dla kolumny `miasto` zwraca `value,count,percentage,rank` — Gdansk 2 (40%), Warszawa 2 (40%),
Krakow 1 (20%). To natychmiastowa odpowiedź na „ile jest każdej wartości" bez pisania grupowania.
`--limit N` ogranicza do najczęstszych, przydatne przy kolumnach o wielu unikalnych wartościach.

### Przepis 6. Sortowanie i deduplikacja (`sort`, `dedup`)
```bash
qsv sort -s klient dane.csv | qsv dedup -s klient -
```
Sprawdzono: `dedup` wymaga danych **posortowanych po kluczu**, dlatego najpierw `sort -s klient`; wynik to
po jednym wierszu na klienta (usunięto duplikat Kowalski/Nowak), a na stderr liczba usuniętych. `sort`
obsługuje `-N` (numerycznie), `-R` (losowo), `--reverse`. Dla plików większych niż RAM użyj `extsort`/`extdedup`.

### Przepis 7. Łączenie plików po kluczu (`join`)
```bash
qsv join miasto dane.csv miasto miasta.csv | qsv select klient,miasto,wojewodztwo -
```
Sprawdzono: `join <kol_lewa> lewy.csv <kol_prawa> prawy.csv` łączy po wartości kolumny (tu `miasto`),
dołączając `wojewodztwo` z tabeli słownikowej. Domyślnie złączenie wewnętrzne; `--left`/`--right`/`--full`
zmieniają typ. Dla dużych zbiorów i złożonych złączeń szybszy bywa `joinp` (silnik Polars).

### Przepis 8. SQL na CSV przez Polars (`sqlp`)
```bash
qsv sqlp dane.csv "SELECT miasto, SUM(kwota) AS suma FROM _t_1 GROUP BY miasto ORDER BY suma DESC"
```
Sprawdzono: `sqlp` uruchamia zapytanie SQL silnikiem Polars; pliki wejściowe to tabele `_t_1`, `_t_2`…
w kolejności podania. Wynik: Krakow 2500, Gdansk 2400, Warszawa 450. To najwygodniejszy sposób na
agregacje, złączenia i filtry znaną składnią SQL, z prędkością Polars. Można podać kilka plików i łączyć je w JOIN.

### Przepis 9. Wycinek i próbka (`slice`, `sample`)
```bash
qsv slice -s 1 -e 3 dane.csv          # wiersze o indeksach 1..2 (koniec wykluczony)
qsv sample --seed 1 1000 duzy.csv      # 1000 losowych wierszy, powtarzalnie
```
Sprawdzono: `slice -s 1 -e 3` zwraca wiersze 1 i 2 (indeksowanie od 0, koniec wykluczony). `sample`
losuje N wierszy; `--seed` czyni to powtarzalnym — kluczowe do reprodukowalnych testów na fragmencie
dużego zbioru zamiast na całości. Z indeksem oba są szybkie niezależnie od rozmiaru pliku.

### Przepis 10. Walidacja poprawności i schematu (`validate`, `schema`)
```bash
qsv validate dane.csv                       # zgodność z RFC4180
qsv schema dane.csv                          # generuje dane.csv.schema.json (JSON Schema)
qsv validate dane.csv dane.csv.schema.json   # walidacja względem schematu
```
Sprawdzono: `validate` bez schematu potwierdza `Valid: 4 Columns … Records: 5` (poprawny CSV); `schema`
tworzy JSON Schema z wywnioskowanymi typami i listami wartości (enum). Razem tworzą bramkę jakości danych:
wygeneruj schemat na wzorcowym pliku, potem waliduj nim kolejne dostawy danych — niezgodność kończy się kodem błędu.

### Przepis 11. Eksport do Excela, Parquet, SQLite (`to`, `excel`)
```bash
qsv to xlsx wynik.xlsx dane.csv       # arkusz Excela
qsv to parquet dane.parquet dane.csv  # kolumnowy Parquet (do analityki)
qsv excel arkusz.xlsx -o dane.csv      # ODWROTNIE: arkusz Excela -> CSV
```
Sprawdzono: `to xlsx` utworzył `wynik.xlsx` (5648 B, arkusz `dane`, 5 wierszy). `to` konwertuje też do
Parquet, SQLite i PostgreSQL (jednym poleceniem ładuje CSV do bazy). `excel` idzie w drugą stronę —
wyciąga arkusz z pliku `.xlsx` do CSV. To most między światem arkuszy a potokiem CSV.

### Przepis 12. Konwersje z/do JSON (`json`, `jsonl`, `tojsonl`)
```bash
qsv tojsonl dane.csv                  # CSV -> JSON Lines (jeden obiekt na wiersz)
qsv json tablica.json                 # JSON (tablica obiektów) -> CSV
```
Sprawdzono kierunki: `tojsonl` zamienia CSV na JSON Lines (do `jq`, ładowania do baz dokumentowych),
`json`/`jsonl` czytają JSON i produkują CSV. To pomost do `jq` (skill `jq`) i narzędzi oczekujących JSON —
qsv robi konwersję strukturalną, jq operuje na samej strukturze JSON.

### Przepis 13. Podmiana i transformacja wartości (`replace`, `apply`)
```bash
qsv replace 'Gdansk' 'Gdańsk' -s miasto dane.csv            # regex podmiana w kolumnie
qsv apply operations upper klient dane.csv                   # transformacje (upper/trim/…)
```
`replace` podmienia wzorzec regex (w wybranej kolumnie lub wszędzie), `apply` stosuje łańcuch operacji
(zmiana wielkości, trim, obliczenia, parsowanie dat) do kolumny. Do jednorazowej korekty danych bez
wychodzenia do sed/awk, z zachowaniem struktury CSV (poprawne cytowanie pól).

### Przepis 14. Różnica między dwoma CSV (`diff`)
```bash
qsv diff stary.csv nowy.csv
```
`diff` porównuje dwa pliki CSV po kluczu/strukturze i pokazuje dodane, usunięte i zmienione wiersze — do
audytu, co zmieniło się między dwiema wersjami zbioru danych (np. przed i po imporcie). W odróżnieniu od
tekstowego `diff`/`difft` rozumie strukturę CSV, więc przetasowanie kolejności wierszy nie generuje szumu.

### Przepis 15. Indeks dla szybkiego dostępu (`index`)
```bash
qsv index duzy.csv                    # tworzy duzy.csv.idx
qsv count duzy.csv                     # teraz natychmiastowy
```
`index` buduje plik `.idx` umożliwiający dostęp swobodny — `count`, `slice`, `sample`, `stats` działają
wtedy w stałym czasie zamiast skanować cały plik. Przy wielokrotnych operacjach na tym samym dużym pliku
zbuduj indeks raz. Pamiętaj: po edycji pliku indeks jest nieaktualny (qsv to wykrywa) — przebuduj albo `qsv clean`.

### Przepis 16. Dzielenie i partycjonowanie (`split`, `partition`)
```bash
qsv split -s 100000 czesci/ duzy.csv          # pliki po 100000 wierszy
qsv partition miasto podzial/ dane.csv         # osobny plik na każdą wartość kolumny
```
`split` tnie zbiór na kawałki o zadanej liczbie wierszy (do przetwarzania równoległego albo limitów
narzędzi), `partition` rozdziela wiersze do plików według wartości kolumny (np. osobny CSV na miasto).
Oba tworzą katalog wyjściowy — kieruj go do `$TMPDIR` przy próbach.

### Przepis 17. Sniff i bezpieczne nazwy (`sniff`, `safenames`)
```bash
qsv sniff nieznany.csv                 # wykryj delimiter, kodowanie, typy
qsv safenames dane.csv                 # nazwy kolumn bezpieczne dla baz danych
```
`sniff` szybko wykrywa metadane pliku (delimiter, liczba kolumn, typy) — pierwszy krok dla pliku z
nieznanego źródła, zanim założysz przecinek i UTF-8. `safenames` normalizuje nagłówki do formy zdatnej dla
kolumn bazy (bez spacji/znaków specjalnych) — przydatne przed `to sqlite`/`to postgres`.

### Przepis 18. Tabela czytelna dla człowieka (`table`, `color`, `flatten`)
```bash
qsv stats dane.csv | qsv table            # wyrównane kolumny
qsv slice -e 1 dane.csv | qsv flatten      # jedno pole na linię (szeroki rekord)
```
`table` wyrównuje CSV do kolumn (czytelny podgląd w terminalu), `color` dodaje kolory, `flatten` pokazuje
jeden rekord jako listę `pole: wartość` (do oglądania szerokich tabel bez przewijania w bok). To narzędzia
prezentacji na końcu potoku, nie do dalszego przetwarzania maszynowego.

### Przepis 19. Wsad: pętla po pliku i szablony (`foreach`, `template`)
```bash
qsv foreach klient 'echo "klient: {}"' dane.csv          # polecenie powłoki per wiersz
qsv template --template 'Faktura dla {{klient}} na {{kwota}} zł' dane.csv
```
`foreach` wykonuje polecenie powłoki dla każdego wiersza (podstawiając kolumny), `template` renderuje
szablon tekstowy z danych (do generowania plików, e-maili, poleceń). To sposób na przejście od danych CSV
do zmaterializowanych artefaktów bez pisania osobnego skryptu.

### Przepis 20. Wydajność na dużym zbiorze
```bash
/usr/bin/time -v qsv stats big.csv | grep Elapsed
```
Sprawdzono: `stats` na **500 000 wierszy** zajął **0,26 s**. qsv wykorzystuje wiele rdzeni i jemalloc, więc
skaluje się dobrze. Dla plików większych niż RAM przełącz się na `extsort`/`extdedup` (dysk) i przetwarzanie
strumieniowe — qsv nie ładuje całości do pamięci przy większości podkomend.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `jq` | `qsv tojsonl \| jq` — CSV do JSON Lines i obróbka struktury; w drugą stronę `jq … \| qsv json` |
| `xlsx`/arkusze | `qsv to xlsx` / `qsv excel` — most między CSV a Excelem (dane, nie formuły) |
| `python-narzedzia` | złożona analiza (pandas/polars, wykresy, ML); qsv do szybkiego wstępnego przygotowania |
| `to sqlite`/`to postgres` | załadowanie CSV do bazy jednym poleceniem |
| `sqlp` (Polars) | agregacje/złączenia SQL bez bazy — na plikach |
| `duckdb` | alternatywa do analitycznego SQL na plikach; qsv `sqlp` gdy wolisz potok CSV |
| `parquet`/analityka | `qsv to parquet` do kolumnowego formatu dla dalszych narzędzi |

`bramka` nie dotyczy qsv (to narzędzie danych, nie projekt kodu); jego naturalnym partnerem w potoku jest `jq`.

## 7. Wydajność

- Rust + jemalloc + równoległość: `stats` 500 000 wierszy w **0,26 s**. Dla typowych zbiorów qsv jest
  natychmiastowy; wąskim gardłem bywa dysk, nie CPU.
- **Indeks** (`qsv index`) zamienia `count`/`slice`/`sample` w operacje stałoczasowe — buduj go raz przy
  wielokrotnej pracy na tym samym dużym pliku.
- **Pliki większe niż RAM:** większość podkomend przetwarza strumieniowo; do sortowania/deduplikacji
  ogromnych plików `extsort`/`extdedup` (używają dysku). `snappy` kompresuje pośrednie dane.
- `sqlp`/`joinp` (Polars) są zwykle szybsze od odpowiedników `sort`+`join` na dużych, złożonych operacjach,
  bo Polars optymalizuje plan i zrównolegla.
- Potok kilku podkomend przez `|` jest efektywny (strumień), ale każda podkomenda parsuje CSV od nowa —
  przy wielu krokach na dużym pliku rozważ `sqlp` (jeden przebieg) zamiast długiego łańcucha.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwszy wiersz danych ginie/liczony błędnie | plik bez nagłówka | `--no-headers` |
| `dedup` zostawia duplikaty | dane nieposortowane po kluczu | najpierw `sort -s klucz` (przepis 6) |
| zły podział kolumn | inny delimiter (`;`, tab) | `-d ';'` / `-d '\t'`; `qsv sniff` wykryje |
| `sqlp` nie widzi tabeli | zła nazwa (`_t_1`, `_t_2` wg kolejności plików) | użyj `_t_1` dla pierwszego pliku (przepis 8) |
| wyniki nieaktualne po edycji pliku | stary indeks `.idx` | `qsv clean` albo przebuduj `index` |
| polskie znaki „krzaczą się" | wejście nie w UTF-8 | `qsv input --encoding …` / przekoduj; `sniff` pokaże kodowanie |
| brak pamięci na ogromnym pliku | podkomenda ładująca całość | `extsort`/`extdedup`, `sqlp` streaming, indeks |
| `to xlsx` bez formuł/stylów | qsv przenosi dane, nie formatowanie | do arkuszy z formułami narzędzia Excela/`xlsx` |

## 9. Checklista

- [ ] Plik bez nagłówka → `--no-headers`; nietypowy delimiter → `-d` (albo `qsv sniff` najpierw).
- [ ] `dedup`/porównania wymagające porządku → poprzedź `sort -s klucz`.
- [ ] Wielokrotna praca na dużym pliku → `qsv index` raz; po edycji `qsv clean`/przebuduj.
- [ ] Agregacje/złączenia → `sqlp`/`joinp` (Polars) zamiast długiego łańcucha podkomend.
- [ ] Pliki większe niż RAM → `extsort`/`extdedup`, przetwarzanie strumieniowe.
- [ ] Walidacja dostaw danych → `schema` na wzorcu + `validate` na kolejnych plikach.
- [ ] Powtarzalna próbka → `sample --seed`.
- [ ] Próby, indeksy i pliki generowane (`*.idx`, `*.stats.csv`) w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–3: `count`, `stats`+`table`, `headers`/`select`.
2. **Filtr i podsumowanie.** Przepisy 4–6: `search`, `frequency`, `sort`+`dedup`; potoki z `-`.
3. **Łączenie i SQL.** Przepisy 7–8: `join`/`joinp`, `sqlp` (agregacje Polars).
4. **Próbkowanie i jakość.** Przepisy 9–10: `slice`/`sample --seed`, `validate`/`schema` jako bramka danych.
5. **Konwersje.** Przepisy 11–12: `to`/`excel` (Excel/Parquet/SQLite), `tojsonl`/`json` (most do `jq`).
6. **Skala i automatyzacja.** Przepisy 13–20, sekcja 6–7: `replace`/`apply`, `diff`, `index`, `split`/
   `partition`, `sniff`/`safenames`, `foreach`/`template`, wydajność i `extsort`; integracja z `jq`,
   `python-narzedzia`, bazami przez `to`.

## 11. Licencja

qsv — do wyboru **MIT** albo **Unlicense** (dziedzictwo `xsv`): bez ograniczeń użycia komercyjnego,
dowolna modyfikacja i redystrybucja. Wersja 23.0.1 na tym serwerze zawiera silnik Polars (`sqlp`/`joinp`/
`pivotp`), Luau i konwersje do Parquet/XLSX/SQLite/PostgreSQL użyte w przepisach powyżej.
