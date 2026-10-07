---
name: duckdb
description: "DuckDB 1.5.5 z wiersza poleceń — analityczny SQL wprost na plikach CSV, Parquet, JSON i bazach SQLite bez importu: agregacje, złączenia między formatami, funkcje okienkowe, PIVOT, SUMMARIZE, zapis do Parquet, eksport całej bazy. Uczy wczytywać brudne dane (autodetekcja typów i dat, polski CSV, odrzucone wiersze store_rejects), pilnować poprawności wyniku (rozmnożenie wierszy po JOIN, NULL w NOT IN, kontrola liczności), dobierać format i zasoby (Parquet 10× szybszy od CSV, threads, memory_limit). Sięgaj, gdy pada: zapytanie SQL na pliku CSV, analiza dużego CSV, konwersja CSV do Parquet, złączenie plików, raport z danych, duckdb."
license: "DuckDB — MIT; rozszerzenia (parquet, json, httpfs, sqlite_scanner) — MIT."
---

# DuckDB — SQL analityczny na plikach

## 1. Do czego służy i kiedy sięgać

DuckDB to wbudowana, kolumnowa baza analityczna: jedno polecenie czyta pliki jak tabele
(`FROM 'sprzedaz.csv'`, `FROM 'dane/*.parquet'`), liczy wielowątkowo i zapisuje wynik do pliku.
Nie ma serwera ani importu.

| Zadanie | Wybór |
|---|---|
| agregacje, złączenia, okna na plikach do kilkudziesięciu GB | **duckdb** |
| szybkie filtrowanie i podgląd CSV w potoku powłoki | `qsv`, `mlr` |
| baza aplikacji z wieloma zapisami równolegle | `postgresql`; plik jednej aplikacji — `sqlite3` |
| analiza w Pythonie (wykresy, modele) | `python-dane` (ten sam silnik: `import duckdb`) |
| testy statystyczne | `rscript` na wyniku z duckdb |

## 2. Na serwerze (sprawdzone 02.10.2026)

- `duckdb -version` → `v1.5.5 (Variegata)`; nakładka `/danaco/programy/bin/duckdb` ustawia
  `extension_directory` na `$XDG_CACHE_HOME/duckdb/extensions` (dom konta jest zamknięty).
- Rozszerzenia: `parquet`, `json`, `icu` wbudowane i załadowane; `httpfs`, `sqlite_scanner`
  zainstalowane (ładują się same przy użyciu); `excel`, `spatial` — niezainstalowane
  (`INSTALL` pobrałby je z sieci do katalogu konta).
- Tryb: `duckdb -c "SQL"` (w pamięci, nic nie zapisuje), `duckdb baza.duckdb -c …` (plik
  bazy), `-readonly`, `-f skrypt.sql`; formaty `-csv`, `-json`, `-markdown`, `-line`, `-noheader`.
- Wyjście tabelaryczne zawiera kody ANSI nawet w potoku — do skryptów zawsze `-csv` lub `-json`.

## 3. Co odróżnia poprawny wynik od przypadkowego

1. **Typy sprawdzone przed liczeniem** (`DESCRIBE`, `SUMMARIZE`): kwota jako `VARCHAR`, data jako
   tekst albo daty z zamienionym dniem i miesiącem dają wynik „poprawny składniowo”, ale błędny.
2. **Liczność kontrolowana na każdym etapie**: liczba wierszy przed i po `JOIN`, po filtrze,
   po deduplikacji. Złączenie z tabelą, w której klucz się powtarza, mnoży wiersze (§5.4).
3. **Świadoma obsługa NULL i odrzuconych wierszy**: ile wierszy pominięto i dlaczego — liczba
   w raporcie, nie cisza.
4. **Sumy kontrolne**: suma po grupach = suma całości; wynik zgodny z niezależnym źródłem
   (np. sumą z systemu księgowego).
5. **Powtarzalność**: zapytanie w pliku `.sql`, dane wejściowe nienadpisane, wynik do pliku.

## 4. Wczytywanie danych

### 4.1 Autodetekcja i jej granice

```bash
duckdb -c "DESCRIBE SELECT * FROM 'plik.csv'" -csv          # typy wykryte z próbki
duckdb -c "SUMMARIZE SELECT * FROM 'plik.csv'"               # min, max, unikalne, średnia, kwartyle, % NULL
```

Sniffer ogląda próbkę pliku (domyślnie ok. 20 tys. wierszy). Sprawdzone na 100 000 wierszy
liczbowych z tekstem „brak danych” w wierszu 100 001:

```
Conversion Error: CSV Error on Line: 100002
Original Line: 100000,brak danych
Error when converting column "kwota". Could not convert string "brak danych" to 'DOUBLE'
```

Błąd jest dobry — gorsze byłoby ciche obcięcie. Trzy wyjścia, wybierz świadomie:

```sql
-- a) jawne typy + odrzucone wiersze do przejrzenia (zalecane)
SELECT count(*), sum(kwota) FROM read_csv('brudne.csv', types={'kwota':'DOUBLE'},
       store_rejects=true, ignore_errors=true);                  -- 100000 wierszy
SELECT line, error_type, csv_line FROM reject_errors ORDER BY line;
-- 100002 | CAST             | 100000,brak danych
-- 100003 | CAST             | 100001,1 234,50
-- 100003 | TOO MANY COLUMNS | 100001,1 234,50
-- b) wszystko jako tekst i rzutowanie z kontrolą
SELECT count(*) AS wszystkie, count(TRY_CAST(kwota AS DOUBLE)) AS liczbowe
FROM read_csv('brudne.csv', columns={'id':'VARCHAR','kwota':'VARCHAR'}, header=true, ignore_errors=true);
-- 100001 | 100000
```

`sample_size=-1` (cały plik) nie zawsze pomaga — na tym pliku sniffer w ogóle nie ustalił
dialektu („It was not possible to automatically detect the CSV parsing dialect”), bo ostatni
wiersz ma inną liczbę pól. `reject_errors` istnieje tylko w tej samej sesji — odczytaj go w tym
samym `-c`. W raporcie podaj liczbę odrzuconych wierszy i przyczyny.

### 4.2 Polski CSV i daty

```sql
SELECT * FROM read_csv('eksport.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y');
```

- Bez `delim`/`decimal_separator` plik `produkt;cena` z `150,50` wczyta się jako jedna kolumna
  tekstowa albo z liczbami jako tekst.
- **Daty niejednoznaczne są zgadywane po cichu.** Sprawdzone: `03/05/2026` i `02/04/2026` →
  `2026-05-03`, `2026-04-02` (dzień/miesiąc), `05.03.2026` → `2026-03-05`. Dla pliku z USA ten sam
  wynik byłby błędny. Zawsze podawaj `dateformat` (lub `timestampformat`), gdy żaden dzień w
  danych nie przekracza 12.
- Kodowanie: DuckDB oczekuje UTF-8; CP1250 z Excela przekoduj wcześniej
  (`iconv -f CP1250 -t UTF-8 we.csv > wy.csv`). Sprawdzone: plik CP1250 → wiersz w `reject_errors`
  z `INVALID ENCODING`; `encoding='latin-1'` wczytuje, ale psuje litery (`Za¿ó³æ`) — CP1250 nie jest obsługiwane.
- Kwoty z separatorem tysięcy (`1 234,50`) — wczytaj jako tekst i
  `replace(replace(x,' ',''),',','.')::DECIMAL(12,2)`. Pieniądze w `DECIMAL`, nie `DOUBLE`.

### 4.3 Wiele plików, JSON, SQLite

```sql
SELECT count(*), sum(kwota) FROM 'wielo/*.csv';                        -- pliki okresowe jako jedna tabela
SELECT *, filename FROM read_csv('wielo/*.csv', filename=true);         -- skąd pochodzi wiersz
SELECT * FROM 'a.csv' UNION ALL BY NAME SELECT * FROM 'b.csv';          -- łączenie po nazwach kolumn
SELECT k.nazwa, s.kwota FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto);
ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY); SELECT * FROM s.kontakty;
```

Pułapka SQLite (sprawdzone): kolumna bez zadeklarowanego typu (`CREATE TABLE kontakty(id, nazwa)`)
przychodzi jako **BLOB** — `Żółw` wypisało się jako `\xC5\xBB\xC3\xB3\xC5\x82w`. Naprawa:
`SET sqlite_all_varchar=true;` przed `ATTACH` (tekst poprawny) albo typy w schemacie SQLite.
`UNION ALL` bez `BY NAME` łączy po pozycji — przy plikach z różnych eksportów pomiesza kolumny.

## 5. Przepisy analityczne (sprawdzone)

Dane próbne: `duze.parquet` — 10 mln wierszy (id, data, produkt P0–P499, miasto, kwota).

### 5.1 Agregacja, okna, przestawienie

```sql
SELECT miasto, count(*) AS n, round(sum(kwota),2) AS suma FROM 'duze.parquet' GROUP BY ALL ORDER BY suma DESC;
SELECT produkt, data, kwota, sum(kwota) OVER (PARTITION BY produkt ORDER BY data) AS narastajaco FROM 'sprzedaz.csv';
SELECT * FROM 'sprzedaz.csv' QUALIFY row_number() OVER (PARTITION BY produkt ORDER BY kwota DESC) = 1;  -- najlepsza sprzedaż per produkt
PIVOT 'sprzedaz.csv' ON miasto USING sum(kwota);                       -- kolumny z wartości miasta
```

`GROUP BY ALL` grupuje po wszystkich kolumnach niezagregowanych — mniej pomyłek przy zmianie
listy kolumn. `QUALIFY` filtruje po funkcji okna bez podzapytania.

### 5.2 Wyniki dla ludzi i dla programów

```bash
duckdb -markdown -c "SELECT …"      # tabela do raportu (liczby wyrównane do prawej)
duckdb -json -c "SELECT miasto, sum(id) AS s …"   # [{"miasto":"Gdańsk","s":"11"}]
```

`sum()` z liczb całkowitych zwraca `HUGEINT` (128 bit), a w `-json` taka liczba jest **napisem**
(`"s":"11"`). Rzutuj w zapytaniu (`sum(x)::BIGINT`) albo po stronie odbiorcy.

### 5.3 Zapis wyników

```sql
COPY (SELECT …) TO 'wynik.parquet' (FORMAT PARQUET, COMPRESSION zstd);
COPY (SELECT …) TO 'wynik.csv' (HEADER, DELIMITER ';');               -- średnik dla polskiego Excela
COPY (SELECT …) TO 'raport' (FORMAT PARQUET, PARTITION_BY (miasto));  -- katalogi miasto=…/
EXPORT DATABASE 'kopia' (FORMAT PARQUET);   -- schema.sql + load.sql + pliki; odtworzenie: IMPORT DATABASE 'kopia'
```

Przecinka dziesiętnego zapis nie obsługuje (`Option "DECIMAL_SEPARATOR" is not supported for writing
- only for reading`); dla Excela sformatuj kolumnę: `replace(round(kwota,2)::VARCHAR, '.', ',') AS kwota`.

### 5.4 Kontrola poprawności: rozmnożenie wierszy po JOIN

Słownik opiekunów miast miał przypadkiem dwóch opiekunów Warszawy:

```sql
SELECT (SELECT round(sum(kwota)) FROM 'duze.parquet' WHERE miasto IN ('Warszawa','Kraków')) AS przed,
       round(sum(s.kwota)) AS po_join, count(*) AS wierszy
FROM 'duze.parquet' s JOIN 'opiekunowie.csv' o USING (miasto);
-- przed 1 999 386 365 | po_join 2 999 379 760 | wierszy 6 000 000 (zamiast 4 000 000)
SELECT miasto, count(*) FROM 'opiekunowie.csv' GROUP BY 1 HAVING count(*) > 1;   -- Warszawa | 2
```

Suma urosła o 50% bez żadnego błędu. Przed każdym złączeniem ze słownikiem sprawdź unikalność
klucza (zapytanie wyżej); po złączeniu porównaj liczbę wierszy i sumę kontrolną z wartością sprzed.

### 5.5 NULL w `NOT IN`

```sql
SELECT 3 NOT IN (1, 2, NULL) AS wynik;    -- NULL (nie true!)
```

Jeśli lista z podzapytania zawiera choć jeden NULL, `WHERE x NOT IN (SELECT …)` nie zwraca żadnego
wiersza. Używaj `NOT EXISTS` albo `anti join`: `SELECT * FROM a ANTI JOIN b USING (klucz)`.

### 5.6 Szereg czasowy bez luk i zmiana miesiąc do miesiąca

```sql
WITH m AS (SELECT date_trunc('month', data) AS miesiac, sum(kwota) AS suma
           FROM 'duze.parquet' WHERE miasto = 'Łódź' GROUP BY 1),
     k AS (SELECT unnest(generate_series(DATE '2025-01-01', DATE '2025-12-01', INTERVAL 1 MONTH))::DATE AS miesiac)
SELECT k.miesiac, coalesce(round(m.suma), 0) AS suma,
       round(100 * (m.suma / lag(m.suma) OVER (ORDER BY k.miesiac) - 1), 1) AS zmiana_proc
FROM k LEFT JOIN m USING (miesiac) ORDER BY 1;
-- 2025-01-01 | 82308300 | NULL
-- 2025-02-01 | 82247892 | -0.1 …
```

Kalendarz z `generate_series` i `LEFT JOIN` pokazuje miesiące bez sprzedaży jako 0 — sam
`GROUP BY` po cichu je pomija, a wykres i średnie wychodzą zawyżone. Kontrola duplikatów
klucza: `SELECT count(*), count(DISTINCT id) FROM …` — różnica = zdublowane wiersze (np. ten
sam plik wczytany dwa razy przez wzorzec `*.csv`).

## 6. Wydajność

| Pomiar (10 mln wierszy, `threads=8`, hyperfine) | Wynik |
|---|---|
| rozmiar CSV / Parquet zstd | 389 MB / 45 MB (8,6×) |
| konwersja CSV → Parquet | 0,66 s |
| `GROUP BY miasto` na CSV | 211 ms ± 53 ms |
| to samo na Parquet | 20,8 ms ± 0,8 ms (10×) |
| filtr `miasto` + `data` na Parquet | 12,6 ms |
| sortowanie 10 mln wierszy do Parquet przy `memory_limit='300MB'` | 0,9 s (przelewa na dysk do `temp_directory`) |

Zasady:
- Plik czytany więcej niż raz → najpierw `COPY … TO '….parquet'`; Parquet czyta tylko potrzebne
  kolumny i pomija bloki po statystykach min/max.
- Na współdzielonym serwerze `SET threads=8;` i `SET memory_limit='4GB';` — domyślnie DuckDB bierze
  wszystkie rdzenie i 80% RAM (sprawdzone: `threads` = 32, `memory_limit` = 100.3 GiB). Przy dużych sortowaniach/złączeniach ustaw
  `SET temp_directory='…/tmp';` w katalogu roboczym.
- `EXPLAIN ANALYZE SELECT …` — czas i liczność na każdym operatorze; szukaj operatora, który
  produkuje więcej wierszy, niż się spodziewasz (ślad złego złączenia).
- Plik bazy `.duckdb` ma stały narzut (ok. 800 KB dla 6 wierszy) — do małych wyników używaj plików.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Conversion Error: CSV Error on Line: N` | tekst w kolumnie wykrytej jako liczba | `types=…` + `store_rejects` (§4.1) |
| `not possible to automatically detect the CSV parsing dialect` | wiersze o różnej liczbie pól, dziwny separator | `delim`, `quote`, `header` jawnie; `ignore_errors` + `reject_errors` |
| jedna kolumna zamiast kilku, liczby jako tekst | polski CSV (`;`, przecinek dziesiętny) | `delim=';', decimal_separator=','` |
| zamienione dni i miesiące | zgadnięty format daty | `dateformat='%d.%m.%Y'` |
| suma po złączeniu za duża | powtórzony klucz w słowniku | §5.4 |
| `NOT IN` nic nie zwraca | NULL na liście | `NOT EXISTS` / `ANTI JOIN` |
| liczby jako napisy w JSON | `HUGEINT` z `sum()` | `::BIGINT` / `::DOUBLE` |
| `\xC5\xBB…` zamiast polskich liter z SQLite | kolumna bez typu → BLOB | `SET sqlite_all_varchar=true` |
| kolumny pomieszane po `UNION ALL` | łączenie po pozycji | `UNION ALL BY NAME` |
| kody `^[[90m` w pliku wyniku | tryb tabelaryczny | `-csv` / `-json` |
| `Out of Memory Error` | duże złączenie bez limitu i miejsca na dysku | `memory_limit`, `temp_directory`, mniej kolumn |
| `Catalog Error: Table … does not exist! Did you mean …` | literówka w nazwie | podpowiedź w komunikacie; kod wyjścia 1 |

## 8. Weryfikacja przed oddaniem

- [ ] `DESCRIBE` po wczytaniu: każda kolumna ma oczekiwany typ (daty `DATE`, kwoty `DECIMAL`/`DOUBLE`).
- [ ] Liczba wierszy wejścia, odrzuconych (`reject_errors`) i wyniku zapisana w raporcie.
- [ ] Po każdym `JOIN`: liczba wierszy i suma kontrolna porównane ze stanem sprzed.
- [ ] Suma po grupach równa sumie całości; wynik porównany z niezależnym źródłem, jeśli istnieje.
- [ ] Zapytanie w pliku `.sql`, wynik w pliku (`COPY`), kod wyjścia sprawdzony (błąd SQL → 1).

## 9. Łączenie z innymi programami

- `qsv`/`mlr` — szybki podgląd i czyszczenie przed DuckDB; `iconv` — kodowanie.
- `python-dane` — `duckdb.sql("…").df()` do pandas/polars, wykresy; ten sam SQL.
- `sqlite3` — baza aplikacji źródłowej; DuckDB czyta ją przez `ATTACH … READ_ONLY`.
- `rscript` — testy statystyczne na agregatach z DuckDB.
- `raporty-danych-statyczne` (Evidence) — raporty WWW na zapytaniach DuckDB.
- `hyperfine` — porównanie wariantów zapytań i formatów (§6).
