---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/wczytywanie-danych.md
temat: "Wczytywanie danych do DuckDB: autodetekcja CSV, odrzucone wiersze, polski CSV, daty, kodowanie, wiele plików, JSON, SQLite"
---

# Wczytywanie danych w DuckDB

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy plik wejściowy jest brudny albo nietypowy: CSV z polskimi separatorami,
daty o niejednoznacznym formacie, tekst w kolumnie liczbowej, kodowanie z Excela, wiele plików
okresowych, JSON albo baza SQLite z kolumnami bez typu. Zasady analizy i kontroli wyniku są w
`references/analiza-i-poprawnosc.md`.

## Spis treści

1. Autodetekcja i jej granice
2. Odrzucone wiersze
3. Polski CSV i separatory
4. Daty
5. Kodowanie
6. Kwoty z separatorem tysięcy
7. Wiele plików i łączenie po nazwach
8. JSON
9. SQLite i kolumny bez typu
10. Generator brudnego pliku

## 1. Autodetekcja i jej granice

DuckDB wykrywa dialekt i typy CSV z próbki pliku (domyślnie około 20 tysięcy wierszy). Typy sprawdzaj
przed liczeniem:

```
duckdb -c "DESCRIBE SELECT * FROM 'plik.csv'" -csv
duckdb -c "SUMMARIZE SELECT * FROM 'plik.csv'"
```

`SUMMARIZE` pokazuje minimum, maksimum, liczbę unikalnych, średnią, kwartyle i odsetek NULL dla
każdej kolumny. Kwota wykryta jako `VARCHAR` albo data jako tekst dają wynik poprawny składniowo, ale
błędny.

Sprawdzony przypadek: 100 000 wierszy liczbowych i tekst „brak danych” w wierszu 100 001, poza
próbką. Wynik:

```
Conversion Error: CSV Error on Line: 100002
Error when converting column "kwota". Could not convert string "brak danych" to 'DOUBLE'
```

Taki błąd jest korzystny, bo gorsze byłoby ciche obcięcie danych. Opcja `sample_size=-1` (cały plik)
nie zawsze pomaga: na tym pliku sniffer w ogóle nie ustalił dialektu, bo ostatni wiersz miał inną
liczbę pól.

## 2. Odrzucone wiersze

Trzy wyjścia z błędu konwersji, wybierz świadomie:

**a) Jawne typy i zapis odrzuconych wierszy (zalecane):**

```sql
CREATE TABLE t AS FROM read_csv('brudne.csv', types={'kwota':'DOUBLE'}, store_rejects=true);
SELECT line, error_type, csv_line FROM reject_errors ORDER BY line;
```

Samo `SELECT count(*) FROM read_csv(...)` nie czyta kolumn, więc konwersja się nie wykonuje, błędny
wiersz jest liczony, a `reject_errors` zostaje pusta (sprawdzone w DuckDB 1.5.5).

Tabela `reject_errors` istnieje tylko w tej samej sesji, więc oba zapytania wykonaj w jednym
wywołaniu `duckdb -c "...; ..."`. Typowe typy błędów to `CAST` (zła konwersja) i `TOO MANY COLUMNS`
(zbyt wiele pól).

**b) Wszystko jako tekst i rzutowanie z kontrolą:**

```sql
SELECT count(*) AS wszystkie, count(TRY_CAST(kwota AS DOUBLE)) AS liczbowe
FROM read_csv('brudne.csv', columns={'id':'VARCHAR','kwota':'VARCHAR'}, header=true, ignore_errors=true);
```

Różnica między liczbą wszystkich a liczbowych to liczba wierszy do przeglądu.

**c) Naprawa pliku przed wczytaniem**, gdy błąd jest systematyczny.

W raporcie podawaj liczbę odrzuconych wierszy i przyczyny. Cisza o pominiętych wierszach to błąd
w wyniku.

## 3. Polski CSV i separatory

```sql
SELECT * FROM read_csv('eksport.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y');
```

Bez `delim` i `decimal_separator` plik `produkt;cena` z wartością `150,50` wczyta się jako jedna
kolumna tekstowa albo z liczbami jako tekst. CSV z średnikiem i polem `"x;y"` w cudzysłowie wczytuje
się bez dodatkowych opcji.

## 4. Daty

Daty niejednoznaczne są zgadywane po cichu. Zmierzone: `03/05/2026` i `02/04/2026` wczytały się
jako `2026-05-03` i `2026-04-02` (dzień/miesiąc), a `05.03.2026` jako `2026-03-05`. Dla pliku z USA ten sam
wynik byłby błędny. Zasada: gdy żaden dzień w danych nie przekracza 12, podaj `dateformat` (lub
`timestampformat`) jawnie.

## 5. Kodowanie

Bez opcji `encoding` DuckDB oczekuje UTF-8. Plik CP1250 (eksport ze starszych programów księgowych i
Excela) wczytaj z `encoding='CP1250'` (rozszerzenie `encodings`, zainstalowane na serwerze); nazwa
`windows-1250` nie jest rozpoznawana, `latin-1` kończy się błędem `File is not latin-1 encoded`. Bez opcji
plik CP1250 trafia do `reject_errors` z błędem `INVALID ENCODING`. Pełny przepis z kwotami i datami:
`references/polskie-dane.md`.

## 6. Kwoty z separatorem tysięcy

Kwoty w rodzaju `1 234,50` wczytaj jako tekst i przekonwertuj:

```sql
replace(replace(kwota, ' ', ''), ',', '.')::DECIMAL(12,2)
```

Pieniądze trzymaj w `DECIMAL`, nie w `DOUBLE`.

## 7. Wiele plików i łączenie po nazwach

```sql
SELECT count(*), sum(kwota) FROM 'wielo/*.csv';
SELECT *, filename FROM read_csv('wielo/*.csv', filename=true);
SELECT * FROM 'a.csv' UNION ALL BY NAME SELECT * FROM 'b.csv';
```

Wzorzec `*.csv` czyta pliki okresowe jako jedną tabelę. Kolumna `filename` pokazuje, skąd pochodzi
wiersz. `UNION ALL` bez `BY NAME` łączy po pozycji: przy plikach z różnych eksportów pomiesza
kolumny. Ten sam plik wczytany dwa razy przez wzorzec daje zdublowane wiersze; sprawdź
`count(*)` wobec `count(DISTINCT id)`.

## 8. JSON

```sql
SELECT k.nazwa, s.kwota
FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto);
```

`read_json_auto` wykrywa strukturę tablicy obiektów i pozwala łączyć JSON z CSV w jednym
zapytaniu.

## 9. SQLite i kolumny bez typu

```sql
ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY);
SELECT * FROM s.kontakty;
```

Pułapka: kolumna bez zadeklarowanego typu w SQLite (`CREATE TABLE kontakty(id, nazwa)`) przychodzi
jako BLOB i polski tekst wypisuje się bajtami (`Żółw` jako `\xC5\xBB\xC3\xB3\xC5\x82w`). Naprawa:
`SET sqlite_all_varchar=true;` przed `ATTACH` albo typy w schemacie SQLite.

## 10. Generator brudnego pliku

```
bash $SKILL_DIR/scripts/brudny-csv.sh 1000 brudne.csv
```

Skrypt tworzy plik z kolumnami `id` i `kwota` oraz jednym błędnym wierszem na końcu (tekst w
kolumnie liczbowej). Służy do ćwiczenia powyższych wyjść i do sprawdzenia, ile wierszy odrzucono.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/wczytywanie-danych.md`
