---
name: duckdb
description: "duckdb: DuckDB 1.5.5 z wiersza poleceń, analityczny SQL wprost na plikach CSV, Parquet, JSON, Excel i bazach SQLite oraz PostgreSQL bez importu: agregacje, złączenia między formatami, funkcje okienkowe, PIVOT, SUMMARIZE, zapis do Parquet, eksport bazy. Uczy wczytywać brudne dane (polski CSV, daty, odrzucone wiersze), pilnować poprawności wyniku (rozmnożenie wierszy po JOIN, NULL w NOT IN) i dobierać format oraz zasoby. Sięgaj, gdy pada: analiza dużego pliku CSV lub Parquet, raport z danych klienta, zapytanie SQL na pliku, konwersja CSV do Parquet, złączenie plików."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie duckdb; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0130
  program: duckdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.5.5"
---

# duckdb — SQL analityczny na plikach

`duckdb` to wbudowana, kolumnowa baza analityczna. Jedno polecenie czyta pliki jak tabele
(`FROM 'sprzedaz.csv'`, `FROM 'dane/*.parquet'`), liczy wielowątkowo i zapisuje wynik do pliku. Nie
ma serwera ani importu danych. Polecenie `duckdb` wykonuje SQL z wiersza poleceń, z pliku `.sql` albo
w interaktywnej powłoce.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `duckdb`, jak go uruchamiać, jak pilnować
poprawności wyniku, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne i skrypty są
wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `duckdb`

- Analiza dużego pliku CSV albo Parquet (agregacje, okna, złączenia).
- Raport z danych klienta: wynik do `-markdown`, `-csv`, `-json` albo `COPY` do pliku.
- Zapytanie SQL wprost na pliku, bez importu do bazy.
- Złączenie plików różnych formatów w jednym zapytaniu (CSV z JSON, Parquet z SQLite).
- Konwersja CSV do Parquet i eksport całej bazy.
- Wczytanie brudnych danych z kontrolą tego, co odrzucono.

## 2. Kiedy inny program zamiast `duckdb`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Szybkie filtrowanie i podgląd CSV w potoku powłoki | `qsv`, `mlr` | lżejsze i prostsze |
| Przekształcenia rekord po rekordzie w potoku bez SQL | `mlr` | inny model pracy |
| Baza aplikacji z wieloma zapisami równocześnie | PostgreSQL (`initdb`, `psql`) | DuckDB ma jednego pisarza |
| Plik bazy jednej aplikacji | `sqlite3` | natywna baza aplikacji |
| Analiza w Pythonie z wykresami i modelami | `python-dane` | ten sam silnik: `import duckdb` |
| Testy statystyczne | `rscript` na wyniku z `duckdb` | specjalistyczne metody |
| Raporty WWW na zapytaniach | narzędzie Evidence | gotowa warstwa raportowa |

Wybierz `duckdb`, gdy dane leżą w plikach, a zadanie wymaga agregacji, złączeń lub okien.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `duckdb`, nakładka `/danaco-nexus/danaco-programs/bin/duckdb` |
| Wersja | 1.5.5 (`duckdb -version` wypisuje `v1.5.5`) |
| Katalog rozszerzeń | `$XDG_CACHE_HOME/duckdb/extensions` (ustawia nakładka) |
| Dział | dane |
| Wywołanie | `duckdb -json -c "select * from 'plik.csv'"` |
| Sprawdzenie działania | `duckdb -version` |
| Powiązane | `mlr`, `qsv`, `sqlite3`, `psql` |
| Serwer | tylko danaco-nexus |

Katalog domowy konta jest zamknięty do zapisu, dlatego nakładka przenosi rozszerzenia do pamięci
podręcznej. Wyniki i pliki baz zapisuj w katalogu projektu albo w `$TMPDIR`. Rozszerzenia
`parquet`, `json`, `icu` są wbudowane; `httpfs` i `sqlite_scanner` zainstalowane; `excel`, `spatial`
i `postgres` nie są zainstalowane (`INSTALL` wymaga sieci). Szczegóły:
`references/srodowisko-i-rozszerzenia.md`.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC"
duckdb -markdown -c "SELECT * FROM 'sprzedaz.csv'"
```

Pierwszy wiersz tworzy pliki przykładowe. Drugi liczy sumy po miastach, trzeci wypisuje tabelę do
raportu.

## 5. Tryby uruchamiania i formaty wyjścia

| Wywołanie | Zastosowanie |
|---|---|
| `duckdb -c "SQL"` | baza w pamięci, nic nie zapisuje |
| `duckdb baza.duckdb -c "SQL"` | trwała baza w pliku |
| `duckdb -readonly baza.duckdb -c "SQL"` | odczyt bazy otwartej przez inny proces |
| `duckdb -f skrypt.sql` | wykonanie zapytań z pliku |
| `-csv`, `-json`, `-markdown`, `-line`, `-noheader` | formaty wyjścia |

Wyjście tabelaryczne (domyślne) zawiera kody ANSI nawet w potoku. W skryptach używaj `-csv` albo
`-json`. Błąd SQL kończy polecenie kodem 1.

## 6. Co odróżnia poprawny wynik od przypadkowego

1. Typy sprawdzone przed liczeniem (`DESCRIBE`, `SUMMARIZE`).
2. Liczność kontrolowana na każdym etapie (przed i po `JOIN`, filtrze, deduplikacji).
3. Świadoma obsługa NULL i odrzuconych wierszy: ich liczba w raporcie.
4. Sumy kontrolne: suma po grupach równa sumie całości; zgodność z niezależnym źródłem.
5. Powtarzalność: zapytanie w pliku `.sql`, dane wejściowe nienadpisane, wynik do pliku.

Szczegóły i przykłady: `references/analiza-i-poprawnosc.md`.

## 7. Wczytywanie danych w skrócie

- Autodetekcja typów z próbki pliku: sprawdź `DESCRIBE` i `SUMMARIZE`.
- Tekst w kolumnie liczbowej: `CREATE TABLE t AS FROM read_csv(..., types={...}, store_rejects=true)` i
  odczyt `reject_errors` w tej samej sesji.
- Polski CSV: `delim=';'`, `decimal_separator=','`, `dateformat='%d.%m.%Y'`.
- Daty niejednoznaczne są zgadywane po cichu; zawsze podawaj `dateformat`.
- Kodowanie: `encoding='CP1250'` w `read_csv` (nie `windows-1250`, nie `latin-1`).
- Wiele plików: wzorzec `'dir/*.csv'`, kolumna `filename`, `UNION ALL BY NAME`.
- SQLite: `ATTACH ... (TYPE sqlite, READ_ONLY)`; kolumna bez typu przychodzi jako BLOB, naprawa
  `SET sqlite_all_varchar=true`.

Szczegóły: `references/wczytywanie-danych.md`.

## 8. Dane przykładowe i skrypty paczki

| Skrypt | Działanie |
|---|---|
| `scripts/dane-przykladowe.sh` | tworzy `sprzedaz.csv` (6 wierszy), `klienci.json`, `opiekunowie.csv` (dwóch opiekunów Warszawy) |
| `scripts/brudny-csv.sh LICZBA [PLIK]` | tworzy plik z `LICZBA` poprawnych wierszy i jednym błędnym na końcu |
| `scripts/kontrola-joinu.sql` | powtórzony klucz słownika, suma przed i po `JOIN`, liczba wierszy |
| `scripts/szereg-czasowy.sql` | sprzedaż miesięczna bez luk i zmiana miesiąc do miesiąca |

Dane z `dane-przykladowe.sh`: sumy po miastach to Warszawa 33600, Krakow 12000, Wroclaw 9500,
Gdansk 3800 (razem 58900).

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki.

### Przepis 1: wersja

```bash przepis
duckdb -version
# oczekiwane: v1.5.5
```

### Przepis 2: agregacja na pliku CSV

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC"
# oczekiwane: Warszawa,33600
# oczekiwane: Gdansk,3800
```

### Przepis 3: suma jako napis w JSON i po rzutowaniu

W trybie `-json` suma całkowita (`HUGEINT`) jest napisem. Rzutowanie `::BIGINT` daje liczbę.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -json -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' WHERE miasto = 'Krakow' GROUP BY 1"
duckdb -json -c "SELECT miasto, sum(kwota)::BIGINT AS suma FROM 'sprzedaz.csv' WHERE miasto = 'Krakow' GROUP BY 1"
# oczekiwane: "suma":"12000"
# oczekiwane: "suma":12000
```

### Przepis 4: suma narastająca w oknie

Dla `Strona WWW` sumy narastające to 4500, 8300, 12400.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT produkt, data, kwota, sum(kwota) OVER (PARTITION BY produkt ORDER BY data) AS narastajaco FROM 'sprzedaz.csv' ORDER BY produkt, data"
# oczekiwane: Strona WWW,2026-02-28,4100,12400
```

### Przepis 5: najlepsza sprzedaż każdego produktu

`QUALIFY` filtruje po funkcji okna bez podzapytania.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT * FROM 'sprzedaz.csv' QUALIFY row_number() OVER (PARTITION BY produkt ORDER BY kwota DESC) = 1 ORDER BY produkt"
# oczekiwane: 2026-01-05,Strona WWW,Warszawa,4500
# oczekiwane: 2026-02-02,System AI,Warszawa,25000
```

### Przepis 6: PIVOT

Wartości miast stają się kolumnami. `PIVOT` grupuje po wszystkich pozostałych kolumnach źródła, więc
z całym plikiem dałby wiersz na każdą datę i produkt; jeden wiersz sum wymaga podzapytania z samymi
kolumnami `miasto` i `kwota`.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "PIVOT (SELECT miasto, kwota FROM 'sprzedaz.csv') ON miasto USING sum(kwota)"
# oczekiwane: Gdansk,Krakow,Warszawa,Wroclaw
# oczekiwane: 3800,12000,33600,9500
```

### Przepis 7: złączenie CSV z JSON

W JSON nie ma Wroclawia, więc `JOIN` zwraca 5 z 6 wierszy.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT k.nazwa, s.kwota FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto) ORDER BY 1, 2"
duckdb -csv -c "SELECT count(*) AS wiersze FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto)"
# oczekiwane: Firma Alfa,25000
# oczekiwane: Firma Gamma,3800
```

### Przepis 8: konwersja CSV do Parquet

Parquet jest 8,6 raza mniejszy od CSV i około 10 razy szybszy w zapytaniach.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -c "COPY (SELECT * FROM 'sprzedaz.csv') TO 'sprzedaz.parquet' (FORMAT PARQUET, COMPRESSION zstd)"
duckdb -csv -c "SELECT count(*) AS wiersze, sum(kwota) AS suma FROM 'sprzedaz.parquet'"
# oczekiwane: 6,58900
```

### Przepis 9: polski CSV

Średnik, przecinek dziesiętny i data w formacie dzień.miesiąc.rok.

```bash przepis
printf 'data;kwota\n05.03.2026;1,5\n' > polski.csv
duckdb -csv -c "SELECT * FROM read_csv('polski.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y')"
# oczekiwane: 2026-03-05,1.5
```

### Przepis 10: odrzucone wiersze

Plik ma 20 poprawnych wierszy i jeden z tekstem w kolumnie liczbowej. Zapytania wykonuje jedna sesja,
bo `reject_errors` istnieje tylko w niej. Wczytaj całe wiersze (`CREATE TABLE ... AS FROM read_csv`):
samo `count(*)` nie czyta kolumny `kwota`, więc nie wykrywa błędu konwersji i zwraca 21 wierszy przy
pustej tabeli odrzuconych.

```bash przepis
bash $SKILL_DIR/scripts/brudny-csv.sh 20 brudne.csv
duckdb -csv -c "CREATE TABLE t AS FROM read_csv('brudne.csv', types={'kwota':'DOUBLE'}, store_rejects=true); SELECT count(*) AS wczytane FROM t; SELECT line, error_type FROM reject_errors ORDER BY line"
# oczekiwane: 20
# oczekiwane: 22,CAST
```

### Przepis 11: rozmnożenie wierszy po JOIN

Warszawa ma dwóch opiekunów, więc suma po złączeniu rośnie z 45600 do 79200, a wierszy jest 7.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -f $SKILL_DIR/scripts/kontrola-joinu.sql
# oczekiwane: Warszawa,2
# oczekiwane: 45600,79200,7
```

### Przepis 12: NULL w NOT IN

Warunek `3 NOT IN (1, 2, NULL)` daje NULL, nie `true`.

```bash przepis
duckdb -csv -c "SELECT (3 NOT IN (1, 2, NULL)) IS NULL AS jest_null"
# oczekiwane: true
```

### Przepis 13: szereg czasowy bez luk

Marzec nie ma sprzedaży, ale dzięki kalendarzowi jest w wyniku z sumą 0.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -f $SKILL_DIR/scripts/szereg-czasowy.sql
# oczekiwane: 2026-01-01,20300
# oczekiwane: 2026-02-01,38600,90.1
# oczekiwane: 2026-03-01,0
```

### Przepis 14: SQLite, kolumna bez typu jako BLOB

Plik SQLite z kolumną bez typu zwraca polski tekst jako bajty.

```bash przepis
sqlite3 aplikacja.sqlite "CREATE TABLE kontakty(id, nazwa); INSERT INTO kontakty VALUES (1, 'Żółw');"
duckdb -csv -c "ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY); SELECT * FROM s.kontakty"
# oczekiwane: \xC5\xBB
```

### Przepis 15: SQLite, naprawa przez sqlite_all_varchar

Ustawienie przed `ATTACH` zwraca poprawny tekst.

```bash przepis
sqlite3 aplikacja.sqlite "CREATE TABLE kontakty(id, nazwa); INSERT INTO kontakty VALUES (1, 'Żółw');"
duckdb -csv -c "SET sqlite_all_varchar=true; ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY); SELECT * FROM s.kontakty"
# oczekiwane: Żółw
```

### Przepis 16: eksport bazy do Parquet

`EXPORT DATABASE` zapisuje schemat, skrypt ładowania i pliki danych.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb baza.duckdb -c "CREATE TABLE sprzedaz AS SELECT * FROM 'sprzedaz.csv'"
duckdb baza.duckdb -c "EXPORT DATABASE 'eksport' (FORMAT PARQUET)"
test -s eksport/schema.sql && test -s eksport/load.sql && echo eksport-zapisany
# oczekiwane: eksport-zapisany
```

### Przepis 17: rozszerzenie Excel

```bash przepis-bez-uruchomienia
# powód: INSTALL pobiera rozszerzenie z sieci do katalogu pamięci podręcznej
duckdb -c "INSTALL excel; LOAD excel;"
```

## 10. Wydajność w skrócie

- Plik czytany więcej niż raz zamień na Parquet (około 10 razy szybciej niż CSV; 8,6 razy mniejszy).
- Na serwerze współdzielonym ustaw `SET threads=8;` i `SET memory_limit='4GB';`; domyślnie DuckDB
  bierze wszystkie rdzenie (zmierzono 32) i 80% pamięci.
- Przy dużych sortowaniach i złączeniach ustaw `SET temp_directory='...';` w katalogu roboczym.
- `EXPLAIN ANALYZE` pokazuje czas i liczbę wierszy na operatorze.
- Plik `.duckdb` ma stały narzut ok. 800 KB; do małych wyników używaj zwykłych plików.

Pomiary i szczegóły: `references/wydajnosc-i-zasoby.md`. Zapis wyników: `references/zapis-i-formaty-wyjscia.md`.

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Conversion Error: CSV Error on Line: N` | tekst w kolumnie wykrytej jako liczba | `types=` i `store_rejects` |
| `reject_errors` pusta, a błędny wiersz policzony | `count(*)` nie czyta kolumn, konwersja się nie wykonuje | wczytaj całe wiersze: `CREATE TABLE t AS FROM read_csv(...)` |
| `not possible to automatically detect the CSV parsing dialect` | wiersze o różnej liczbie pól | `delim`, `quote`, `header` jawnie; `ignore_errors` |
| Jedna kolumna zamiast kilku, liczby jako tekst | polski CSV | `delim=';'`, `decimal_separator=','` |
| Zamienione dni i miesiące | zgadnięty format daty | `dateformat='%d.%m.%Y'` |
| Suma po złączeniu za duża | powtórzony klucz w słowniku | `kontrola-joinu.sql` |
| `NOT IN` nic nie zwraca | NULL na liście | `NOT EXISTS` albo `ANTI JOIN` |
| Liczby jako napisy w JSON | `HUGEINT` z `sum()` | `::BIGINT` albo `::DOUBLE` |
| `\xC5\xBB...` zamiast polskich liter z SQLite | kolumna bez typu jako BLOB | `SET sqlite_all_varchar=true` |
| Kolumny pomieszane po `UNION ALL` | łączenie po pozycji | `UNION ALL BY NAME` |
| Kody `^[[90m` w pliku wyniku | tryb tabelaryczny | `-csv` albo `-json` |
| `Out of Memory Error` | duże złączenie bez limitu | `memory_limit`, `temp_directory`, mniej kolumn |
| Drugi proces nie otwiera pliku bazy | blokada jednego pisarza | `-readonly` |
| `INSTALL` kończy się błędem | brak sieci | instalacja z siecią albo inne rozwiązanie |
| `Catalog Error: Table ... does not exist` | literówka w nazwie | podpowiedź w komunikacie, kod wyjścia 1 |
| Polskie litery zniekształcone przy `encoding='latin-1'` | CP1250 nie jest obsługiwane | `iconv -f CP1250 -t UTF-8` |

## 12. Weryfikacja przed oddaniem

- `DESCRIBE` po wczytaniu: każda kolumna ma oczekiwany typ (daty `DATE`, kwoty `DECIMAL` lub `DOUBLE`).
- Liczba wierszy wejścia, odrzuconych i wyniku zapisana w raporcie.
- Po każdym `JOIN` porównane liczba wierszy i suma kontrolna ze stanem sprzed.
- Suma po grupach równa sumie całości; wynik porównany z niezależnym źródłem, jeśli istnieje.
- Zapytanie w pliku `.sql`, wynik w pliku (`COPY`), kod wyjścia sprawdzony.
- Dane wejściowe nienadpisane; pliki pośrednie usunięte przez `rm`; nic w `~` ani w `/danaco-nexus/danaco-programs`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Policz sprzedaż po miastach z tego CSV” | `duckdb -csv` z `GROUP BY ALL`, sprawdzenie typów |
| „Plik jest brudny, część wierszy ma błędy” | `store_rejects`, liczba odrzuconych w raporcie |
| „Połącz eksport z systemu z listą klientów” | `JOIN`, wcześniej kontrola unikalności klucza |
| „Zrób raport miesięczny” | `szereg-czasowy.sql` jako wzór, kalendarz bez luk |
| „Dane z Excela po polsku” | `delim`, `decimal_separator`, `dateformat`, kodowanie |
| „Zmniejsz i przyspiesz dane” | `COPY ... TO 'x.parquet' (FORMAT PARQUET, COMPRESSION zstd)` |
| „Wynik dla programu” | `-json` z rzutowaniem sum |
| „Wynik dla Excela” | `COPY` z `DELIMITER ';'` i przecinkiem w kolumnie tekstowej |
| „Zapytanie jest wolne” | Parquet, `threads`, `memory_limit`, `EXPLAIN ANALYZE` |

## 14. Raport z analizy

Raport dla właściciela zawiera:

1. dane wejściowe (pliki, liczba wierszy, kodowanie, wykryte typy);
2. wiersze odrzucone i ich przyczyny;
3. zapytania (pliki `.sql`) i polecenia, którymi wynik można powtórzyć;
4. wynik z ścieżką pliku i formatem;
5. kontrole: liczności po `JOIN`, sumy kontrolne, zgodność z niezależnym źródłem;
6. zastrzeżenia: założenia o formatach dat, obsługa NULL, pominięte dane;
7. wersję `duckdb` (1.5.5);
8. następny krok.

## 15. Ściągawka SQL

| Potrzeba | Zapis |
|---|---|
| typy kolumn pliku | `DESCRIBE SELECT * FROM 'plik.csv'` |
| statystyki kolumn | `SUMMARIZE SELECT * FROM 'plik.csv'` |
| grupowanie po wszystkim, co niezagregowane | `GROUP BY ALL` |
| filtr po funkcji okna | `QUALIFY row_number() OVER (...) = 1` |
| kolumny z wartości | `PIVOT (SELECT kolumna, kwota FROM 'plik.csv') ON kolumna USING sum(kwota)` |
| wiele plików jako jedna tabela | `FROM 'dane/*.csv'` |
| skąd pochodzi wiersz | `read_csv('dane/*.csv', filename=true)` |
| łączenie po nazwach kolumn | `UNION ALL BY NAME` |
| odrzucenie wierszy z NULL w anty-złączeniu | `ANTI JOIN b USING (klucz)` |
| kalendarz miesięcy | `generate_series(DATE '2026-01-01', DATE '2026-12-01', INTERVAL 1 MONTH)` |
| kwota z przecinkiem jako tekst | `replace(replace(x, ' ', ''), ',', '.')::DECIMAL(12,2)` |
| zapis do Parquet | `COPY (SELECT ...) TO 'x.parquet' (FORMAT PARQUET, COMPRESSION zstd)` |
| zapis do CSV po polsku | `COPY (SELECT ...) TO 'x.csv' (HEADER, DELIMITER ';')` |
| plan z czasami | `EXPLAIN ANALYZE SELECT ...` |

## 16. Przykładowy przebieg zlecenia

Zlecenie: „policz sprzedaż miesięczną z eksportu klienta i oddaj plik do Excela”.

1. Wczytaj próbkę i sprawdź typy: `DESCRIBE` i `SUMMARIZE`.
2. Sprawdź format dat i separatory; dla polskiego pliku podaj `delim`, `decimal_separator`,
   `dateformat`.
3. Wczytaj z `store_rejects` i zapisz liczbę odrzuconych wierszy.
4. Policz sumy miesięczne z kalendarzem bez luk (`szereg-czasowy.sql` jako wzór).
5. Sprawdź sumę kontrolną: suma miesięcy równa sumie całości.
6. Zapisz wynik: `COPY ... TO 'wynik.csv' (HEADER, DELIMITER ';')`, a kwoty sformatuj z przecinkiem
   dziesiętnym w ostatnim kroku zapytania.
7. W raporcie podaj ścieżkę wyniku, liczbę wierszy, liczbę odrzuconych i zapytanie.

## 17. Pytania i odpowiedzi

**Czy `duckdb` zmienia pliki wejściowe?** Nie. Czyta je jak tabele, a wynik zapisuje do nowego pliku
poleceniem `COPY`.

**Czy trzeba importować CSV do bazy?** Nie. Zapytanie działa wprost na pliku; import ma sens dla
danych wielokrotnie odczytywanych, najlepiej do Parquet.

**Dlaczego suma po złączeniu jest za duża?** Klucz w słowniku się powtarza. Sprawdź unikalność
klucza (`kontrola-joinu.sql`).

**Dlaczego `NOT IN` nic nie zwraca?** Na liście jest NULL. Użyj `NOT EXISTS` albo `ANTI JOIN`.

**Czy mogę użyć bazy `.duckdb` z dwóch procesów?** Zapisywać może jeden proces; drugi otwiera plik z
`-readonly`.

**Czy `duckdb` czyta Excela?** Przez rozszerzenie `excel`, które nie jest zainstalowane; instalacja
wymaga sieci. Prościej wyeksportować arkusz do CSV.

**Skąd wiem, że wynik jest dobry?** Z kontroli w sekcji 12: typy, liczności, sumy kontrolne,
niezależne źródło.

## 18. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wczytywanie-danych.md](references/wczytywanie-danych.md) | gdy dane są brudne lub nietypowe: polski CSV, daty, kodowanie, SQLite, wiele plików |
| [references/analiza-i-poprawnosc.md](references/analiza-i-poprawnosc.md) | gdy piszesz zapytania analityczne i musisz mieć pewność, że wynik jest poprawny |
| [references/zapis-i-formaty-wyjscia.md](references/zapis-i-formaty-wyjscia.md) | gdy zapisujesz wynik do CSV, Parquet, JSON albo eksportujesz bazę |
| [references/wydajnosc-i-zasoby.md](references/wydajnosc-i-zasoby.md) | gdy zapytanie jest wolne, brakuje pamięci albo ustawiasz limity |
| [references/srodowisko-i-rozszerzenia.md](references/srodowisko-i-rozszerzenia.md) | gdy potrzebujesz rozszerzenia, trybu uruchamiania albo łączysz się z inną bazą |
| [scripts/dane-przykladowe.sh](scripts/dane-przykladowe.sh) | gdy potrzebujesz danych do próby zapytań |
| [scripts/brudny-csv.sh](scripts/brudny-csv.sh) | gdy chcesz sprawdzić odrzucanie błędnych wierszy |
| [scripts/kontrola-joinu.sql](scripts/kontrola-joinu.sql) | gdy kontrolujesz złączenie ze słownikiem |
| [scripts/szereg-czasowy.sql](scripts/szereg-czasowy.sql) | gdy budujesz szereg czasowy bez luk |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `SKILL.md`
