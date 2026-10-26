---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/wiele-plikow-i-xlsx.md
temat: "Wiele plików jednym zapytaniem (wzorzec, filename, hive, UNION BY NAME), JSON zagnieżdżony, odczyt i zapis XLSX"
---

# Wiele plików, JSON i Excel

## Kiedy czytać ten plik

Gdy dane leżą w katalogu miesięcznych eksportów, w plikach o zmieniającym się układzie kolumn, w
zagnieżdżonym JSON albo w arkuszu Excela.

## Wiele plików jako jedna tabela

```sql
SELECT * FROM read_csv('dane/*.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y',
                       union_by_name=true, filename=true);
```

- `union_by_name=true`: kolumny łączone po nazwie, brakujące są NULL (plik z kwietnia miał kolumny w innej
  kolejności i dodatkową kolumnę `nowa`; wynik był poprawny). Bez tej opcji ważna jest kolejność i liczba.
- `filename=true`: kolumna `filename` mówi, z którego pliku jest wiersz; konieczna do znalezienia wadliwego
  eksportu i do wyprowadzenia miesiąca z nazwy (`regexp_extract(filename, 's-(\d+)', 1)`).
- Wzorce: `'dane/*.csv'`, `'dane/**/*.parquet'` (rekurencyjnie), lista `['a.csv', 'b.csv']`.
- Katalog z podkatalogami `rok=2026/m=1/` czytasz z `hive_partitioning=true`: `rok` i `m` stają się kolumnami,
  a filtr po nich pomija całe pliki.
- Rozbieżne typy w tej samej kolumnie różnych plików: wymuś `types={'kwota':'DECIMAL(18,2)'}` dla wszystkich.

Zapis partycjonowany: `COPY (...) TO 'katalog' (FORMAT parquet, PARTITION_BY (rok, miesiac), OVERWRITE_OR_IGNORE)`
tworzy `rok=2026/miesiac=3/`. Wybieraj kolumny o małej liczbie wartości; tysiące drobnych plików spowalniają.

## JSON

| Plik | Odczyt |
|---|---|
| tablica obiektów albo jeden obiekt na wiersz | `read_json_auto('plik.json')` |
| NDJSON (wiersz = obiekt) | `read_json('plik.ndjson')` |
| struktura zagnieżdżona | kropka: `k.n`; tablica: `unnest(k.t)` (jeden wiersz na element) |
| pole o zmiennej budowie | `columns={id:'INT', k:'JSON'}` i `k->>'n'` |

`unnest` rozmnaża wiersze (obiekt z 2 elementami tablicy daje 2 wiersze); sumy z pól obiektu nadrzędnego po
`unnest` liczysz podwójnie. Przed `unnest` zagreguj albo policz sumę na poziomie obiektu.
`SELECT * FROM read_json('plik.json', maximum_object_size=104857600)` przy bardzo dużych obiektach.

## Excel (XLSX)

Rozszerzenie `excel` jest zainstalowane; w każdej sesji `LOAD excel;`.

```sql
LOAD excel;
SELECT * FROM read_xlsx('raport.xlsx', sheet='Arkusz1');
SELECT * FROM read_xlsx('raport.xlsx', range='A3:F200', header=true);
SELECT * FROM read_xlsx('raport.xlsx', all_varchar=true);
COPY (SELECT ...) TO 'wynik.xlsx' (FORMAT xlsx, HEADER true, SHEET 'Raport');
```

- Tytuł lub scalone komórki nad nagłówkiem: `range='A3:F200'`, inaczej nagłówek będzie złym wierszem.
- Kolumny z identyfikatorami (NIP) czytaj `all_varchar=true`; liczby w Excelu tracą zera wiodące.
- Wiersze podsumowań na dole arkusza: ogranicz zakres albo odfiltruj (`WHERE data IS NOT NULL`).
- Zapis tworzy jeden arkusz bez formatowania (szerokości kolumn, style). Raport z formatowaniem dla klienta
  to praca innego programu (`libreoffice`, `xlsx`); `duckdb` dostarcza liczby.
- Odczyt wielu plików XLSX nie ma wzorca: pętla po plikach w powłoce i `UNION ALL BY NAME` w jednym `.sql`.

## Przepisy

Cztery pliki, ostatni z innym układem kolumn i dodatkową kolumną; wynik ma 4 wiersze i kolumnę `nowa`.

```bash przepis
mkdir dane
for m in 01 02 03; do printf 'data;kwota\n05.%s.2026;1,5\n' $m > dane/s-$m.csv; done
printf 'kwota;data;nowa\n2,5;05.04.2026;x\n' > dane/s-04.csv
duckdb -csv -c "SELECT filename, data, kwota, nowa FROM read_csv('dane/*.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y', union_by_name=true, filename=true) ORDER BY filename"
# oczekiwane: dane/s-04.csv,2026-04-05,2.5,x
# oczekiwane: dane/s-01.csv,2026-01-05,1.5,NULL
```

Zapis i odczyt XLSX z polskimi literami:

```bash przepis
duckdb -csv -c "LOAD excel; COPY (SELECT 'Łódź' AS miasto, 1234.5 AS kwota, DATE '2026-03-05' AS data) TO 'w.xlsx' (FORMAT xlsx, HEADER true, SHEET 'Raport'); SELECT * FROM read_xlsx('w.xlsx', sheet='Raport')"
# oczekiwane: "Łódź",1234.5,2026-03-05
```

Partycje w stylu Hive: `rok` i `m` pochodzą z nazw katalogów.

```bash przepis
mkdir -p hp/rok=2026/m=1 hp/rok=2026/m=2
duckdb -c "COPY (SELECT 1 AS a) TO 'hp/rok=2026/m=1/x.parquet'; COPY (SELECT 2 AS a) TO 'hp/rok=2026/m=2/x.parquet'"
duckdb -csv -c "SELECT a, m, rok FROM read_parquet('hp/**/*.parquet', hive_partitioning=true) ORDER BY a"
# oczekiwane: 2,2,2026
```

`unnest` rozmnaża wiersze nadrzędnego obiektu:

```bash przepis
printf '{"id":1,"k":{"n":"A","t":[1,2]}}\n{"id":2,"k":{"n":"B","t":[]}}\n' > j.ndjson
duckdb -csv -c "SELECT id, k.n AS n, unnest(k.t) AS t FROM read_json('j.ndjson')"
# oczekiwane: 1,A,2
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/wiele-plikow-i-xlsx.md`
