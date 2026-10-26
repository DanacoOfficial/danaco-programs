---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/wydajnosc-i-zasoby.md
temat: "Wydajność DuckDB: pomiary CSV i Parquet, wątki, limit pamięci, katalog tymczasowy, EXPLAIN ANALYZE, blokada pliku bazy"
---

# Wydajność i zasoby DuckDB

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zapytanie jest wolne, gdy zabrakło pamięci, gdy wybierasz format plików
dla wielokrotnych zapytań albo gdy uruchamiasz DuckDB na serwerze współdzielonym z innymi
zadaniami.

## Spis treści

1. Pomiary
2. Format plików
3. Wątki i pamięć
4. Katalog tymczasowy
5. EXPLAIN ANALYZE
6. Plik bazy i blokada
7. Błąd Out of Memory

## 1. Pomiary

Dane: 10 milionów wierszy (id, data, produkt, miasto, kwota), `threads=8`, pomiar `hyperfine`.

| Pomiar | Wynik |
|---|---|
| rozmiar CSV / Parquet zstd | 389 MB / 45 MB (8,6 razy mniej) |
| konwersja CSV do Parquet | 0,66 s |
| `GROUP BY miasto` na CSV | 211 ms ± 53 ms |
| to samo na Parquet | 20,8 ms ± 0,8 ms (około 10 razy szybciej) |
| filtr po mieście i dacie na Parquet | 12,6 ms |
| sortowanie 10 mln wierszy do Parquet przy `memory_limit='300MB'` | 0,9 s (zrzut na dysk do `temp_directory`) |

## 2. Format plików

Plik czytany więcej niż jeden raz zamień najpierw na Parquet poleceniem `COPY ... TO '....parquet'`.
Parquet czyta tylko potrzebne kolumny i pomija bloki po statystykach minimum/maksimum. Dla jednorazowego
zapytania na małym pliku konwersja się nie opłaca.

## 3. Wątki i pamięć

Domyślnie DuckDB bierze wszystkie rdzenie i 80% pamięci RAM. Zmierzone na serwerze: `threads` = 32,
`memory_limit` = 100,3 GiB. Na serwerze współdzielonym ustaw jawne limity na początku sesji:

```sql
SET threads=8;
SET memory_limit='4GB';
```

Limity dobierz do zadania i do tego, ile zasobów może zająć jedno zlecenie. Ciężkie zapytania
uruchamiaj kolejkowo przez `flock`, z niskim priorytetem (`nice -n 19 ionice -c3`) i limitem czasu
(`timeout`).

## 4. Katalog tymczasowy

Przy dużych sortowaniach i złączeniach DuckDB zrzuca dane pośrednie na dysk. Ustaw katalog w projekcie
albo w `$TMPDIR`:

```sql
SET temp_directory='/ścieżka/do/katalogu/roboczego/tmp';
```

Katalog musi istnieć i mieć miejsce. Nie wskazuj dysku systemowego `/`.

## 5. EXPLAIN ANALYZE

```sql
EXPLAIN ANALYZE SELECT miasto, sum(kwota) FROM 'duze.parquet' GROUP BY 1;
```

Plan pokazuje czas i liczbę wierszy na każdym operatorze. Szukaj operatora, który produkuje
więcej wierszy, niż się spodziewasz: to ślad złego złączenia (zob. rozmnożenie wierszy w
`references/analiza-i-poprawnosc.md`).

## 6. Plik bazy i blokada

Plik bazy `.duckdb` może otworzyć do zapisu jeden proces. Drugi proces otworzy go wyłącznie z
opcją `-readonly`:

```
duckdb -readonly baza.duckdb -c "SELECT count(*) FROM tabela"
```

Plik ma stały narzut (około 800 KB dla sześciu wierszy). Do małych wyników używaj zwykłych plików,
a bazy `.duckdb` do danych, które są wielokrotnie odczytywane i uzupełniane.

## 7. Błąd Out of Memory

Przyczyna: duże złączenie bez limitu i bez miejsca na dysk. Naprawa:

1. ustaw `memory_limit` i `temp_directory`;
2. wybierz tylko potrzebne kolumny (`SELECT a, b`, a nie `*`);
3. odfiltruj dane przed złączeniem;
4. zamień CSV na Parquet;
5. sprawdź `EXPLAIN ANALYZE`, czy złączenie nie mnoży wierszy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/wydajnosc-i-zasoby.md`
