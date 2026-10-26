---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/duze-dane.md
temat: "Dane w gigabajtach: pomiary czasu i pamięci CSV, Parquet, okna i sortowanie; kiedy konwertować, jak limitować zasoby"
---

# Dane liczone w gigabajtach: pomiar zamiast przypuszczeń

## Kiedy czytać ten plik

Gdy plik ma ponad ok. 200 MB, zapytanie ma być uruchamiane wielokrotnie albo trzeba odpowiedzieć „ile to
potrwa i ile pamięci zajmie”. Odpowiedź daje pomiar na danych zbliżonych do prawdziwych, a nie zgadywanie.

## Pomiar wykonany 10.10.2026 (60 mln wierszy, 5,5 GB CSV, 4 wątki, `memory_limit='6GB'`, serwer 32 rdzenie)

| Operacja | Czas | Szczyt pamięci |
|---|---|---|
| generacja CSV (`COPY` z `range`) | 44 s | niewielki |
| CSV, `GROUP BY` po 6 miastach | 5,4 s | 0,28 GB |
| CSV do Parquet (zstd, grupy po 1 mln wierszy) | 25 s | 2,7 GB |
| Parquet (628 MB, 8,8 razy mniej niż CSV), `GROUP BY` | 0,37 s | 0,09 GB |
| Parquet, filtr po dacie i mieście | 0,11 s | 0,04 GB |
| Parquet, suma narastająca w oknie (60 mln wierszy) | 9,7 s | 4,9 GB |
| Parquet, `count(DISTINCT opis)` (wartości tekstowe) | 7,1 s | 5,8 GB |
| sortowanie całości do Parquet przy `memory_limit='1GB'` | 48 s | 1,45 GB (reszta na dysk w `temp_directory`) |

Wnioski liczbowe:

- Parquet przyspiesza powtarzane zapytania **około 15 do 20 razy** (5,4 s do 0,37 s) i zmniejsza plik 8 do 9
  razy. Konwersja (25 s) zwraca się po 5 zapytaniach.
- Zapytania z oknem na całości i `DISTINCT` po kolumnie tekstowej są kosztowne pamięciowo: kilka GB przy
  60 mln wierszy. Wybieraj kolumny (`SELECT id, kwota`, nie `*`), a limitem pamięci wymuś zrzut na dysk.
- Pętla w Pythonie (`csv.DictReader`, słownik sum) na 5 mln wierszy: 8,75 s wobec 0,45 s w `duckdb`
  (19 razy wolniej, i rośnie liniowo).
- Dla porównania na 3 mln wierszy tego samego pliku: `duckdb` 0,45 s, `qsv count` 1,3 s, `mlr stats1` 8,5 s
  (645 MB pamięci). Do prostego zliczenia `qsv` wystarczy; do agregacji `duckdb` jest wyraźnie szybszy.

## Powtórz pomiar na własnych danych

`scripts/pomiar-duzych-danych.sh LICZBA WATKI` generuje dane i wypisuje czas oraz szczyt pamięci dla pięciu
zapytań. Domyślnie 2 mln wierszy (kilka sekund). 60 mln wierszy to ok. 3 minuty i 5,5 GB na dysku w katalogu
roboczym; usuń pliki po pomiarze. Własny plik mierz tak:

```bash
nice -n 10 /usr/bin/time -f "%e s, szczyt pamieci %M KB" duckdb -c "SET threads=4; SELECT ... FROM 'plik.parquet'"
```

`/usr/bin/time` musi stać bezpośrednio przed `duckdb` (po `nice`), inaczej mierzy powłokę. Dla wielu
powtórzeń: `hyperfine --warmup 1 'duckdb -c "..."'`.

## Zasoby na serwerze współdzielonym

```sql
SET threads=4;                 -- domyślnie wszystkie rdzenie (32)
SET memory_limit='6GB';        -- domyślnie 80% pamięci
SET temp_directory='/ścieżka/katalogu/roboczego';   -- zrzut przy sortowaniu i złączeniach
SET preserve_insertion_order=false;   -- mniej pamięci przy zapisie dużych wyników bez ORDER BY
```

Próby powyżej 4 wątków albo 16 GB pamięci to ciężkie próby wg zasad serwera i idą przez ich kolejkę.
`Out of Memory Error` oznacza: za mało `memory_limit` dla operatora, który nie umie zrzucić na dysk (na
przykład wiele dużych `DISTINCT`); zmniejsz liczbę kolumn, rozbij zapytanie na partie po kluczu albo
podnieś limit.

## Jak czytać `EXPLAIN ANALYZE`

```sql
EXPLAIN ANALYZE SELECT miasto, sum(kwota) FROM 'pomiar.parquet' GROUP BY 1;
```

Szukaj operatora z największym czasem (`Total Time` na górze, czas przy każdym operatorze) i liczby wierszy
wchodzących do `HASH_JOIN` i `HASH_GROUP_BY`. Skan CSV z `Projections` pokazuje, które kolumny są czytane:
przy `SELECT *` czytane są wszystkie. Wynik w JSON do dalszej analizy:
`PRAGMA enable_profiling='json'; PRAGMA profiling_output='prof.json';` (pola `latency`, `cpu_time`).

## Przepis

Pomiar na 1 mln wierszy (kilka sekund): skrypt wypisuje czas i szczyt pamięci pięciu zapytań.

```bash przepis
bash $SKILL_DIR/scripts/pomiar-duzych-danych.sh 1000000 2
# oczekiwane: Parquet, grupowanie:
# oczekiwane: szczyt pamieci
```

Profil pliku przed analizą:

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
bash $SKILL_DIR/scripts/profil-pliku.sh sprzedaz.csv
# oczekiwane: wiersze
# oczekiwane: Gdansk
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/duze-dane.md`
