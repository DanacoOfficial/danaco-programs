---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/zapis-i-formaty-wyjscia.md
temat: "Wyniki z DuckDB: tryby wyjścia, JSON i HUGEINT, COPY do Parquet i CSV, partycjonowanie, EXPORT DATABASE, Excel"
---

# Zapis wyników i formaty wyjścia DuckDB

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik zapytania ma trafić do człowieka (raport, Excel) albo do programu
(`jq`, skrypt), gdy zapisujesz dane do Parquet, gdy tworzysz partycje albo eksportujesz całą bazę.

## Spis treści

1. Tryby wyjścia
2. JSON i liczby jako napisy
3. COPY do pliku
4. Parquet
5. Partycjonowanie
6. EXPORT i IMPORT bazy
7. Polski Excel
8. Zasady zapisu na serwerze

## 1. Tryby wyjścia

| Opcja | Zastosowanie |
|---|---|
| `-csv` | dalsze przetwarzanie w skryptach i potokach |
| `-json` | wynik dla programu (tablica obiektów) |
| `-markdown` | tabela do raportu, liczby wyrównane do prawej |
| `-line` | jeden wiersz na pole, do podglądu szerokich rekordów |
| `-noheader` | bez nagłówka kolumn |

Wyjście tabelaryczne (domyślne) zawiera kody ANSI nawet w potoku. Do plików i skryptów zawsze
używaj `-csv` albo `-json`.

## 2. JSON i liczby jako napisy

`sum()` z liczb całkowitych zwraca `HUGEINT` (128 bitów), a w `-json` taka liczba jest napisem:

```
duckdb -json -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY 1"
[{"miasto":"Warszawa","suma":"33600"}, ...]
```

Gdy wynik idzie do `jq` lub programu, rzutuj w zapytaniu: `sum(kwota)::BIGINT` albo `::DOUBLE`.
Wtedy liczba jest liczbą (`"suma":33600`).

## 3. COPY do pliku

```sql
COPY (SELECT ...) TO 'wynik.parquet' (FORMAT PARQUET, COMPRESSION zstd);
COPY (SELECT ...) TO 'wynik.csv' (HEADER, DELIMITER ';');
```

Wynik zapisuj poleceniem `COPY`, a nie przekierowaniem wyjścia terminala: plik jest wtedy
w pełni poprawny, bez nagłówków i kodów formatowania.

## 4. Parquet

Parquet jest najlepszym formatem pośrednim. Zmierzone na 10 milionach wierszy: CSV 389 MB, Parquet
(zstd) 45 MB, czyli 8,6 razy mniej; konwersja trwała 0,66 s. Zapytania na Parquet są około 10 razy
szybsze niż na CSV (szczegóły: `references/wydajnosc-i-zasoby.md`). Plik czytany więcej niż raz
zamień najpierw na Parquet:

```
duckdb -c "COPY (SELECT * FROM 'sprzedaz.csv') TO 'sprzedaz.parquet' (FORMAT PARQUET, COMPRESSION zstd)"
duckdb -c "SELECT count(*) FROM 'sprzedaz.parquet'"
```

## 5. Partycjonowanie

```sql
COPY (SELECT ...) TO 'raport' (FORMAT PARQUET, PARTITION_BY (miasto));
```

Zapis tworzy katalogi `miasto=...` z plikami Parquet. Partycje przyspieszają odczyt, gdy
zapytania filtrują po kolumnie partycjonującej.

## 6. EXPORT i IMPORT bazy

```sql
EXPORT DATABASE 'eksport' (FORMAT PARQUET);
IMPORT DATABASE 'eksport';
```

`EXPORT DATABASE` tworzy katalog z `schema.sql`, `load.sql` i plikami danych; `IMPORT DATABASE`
odtwarza bazę. Plik bazy `.duckdb` ma stały narzut (około 800 KB dla sześciu wierszy), więc do małych
wyników używaj zwykłych plików.

## 7. Polski Excel

Dla Excela najlepszy jest zapis wprost do XLSX (`LOAD excel; COPY (...) TO 'raport.xlsx' (FORMAT xlsx, HEADER true, SHEET 'Raport')`): typy liczb i dat zostają, polskie litery nie wymagają BOM. Zapis CSV dla polskiego Excela: użyj średnika jako separatora: `(HEADER, DELIMITER ';')`. Zapis nie obsługuje
przecinka dziesiętnego (`Option "DECIMAL_SEPARATOR" is not supported for writing - only for reading`),
więc sformatuj kolumnę w zapytaniu:

```sql
replace(round(kwota, 2)::VARCHAR, '.', ',') AS kwota
```

Kolumna staje się tekstem, więc zrób to dopiero w ostatnim kroku, tuż przed zapisem.

## 8. Zasady zapisu na serwerze

- Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`, nie w `~`.
- Nie nadpisuj danych wejściowych; wynik zapisuj do nowego pliku.
- Pliki pośrednie po pracy usuń przez `rm`.
- W raporcie podaj ścieżkę wyniku, format i liczbę wierszy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/zapis-i-formaty-wyjscia.md`
