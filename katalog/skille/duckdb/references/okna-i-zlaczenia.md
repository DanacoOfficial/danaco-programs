---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/okna-i-zlaczenia.md
temat: "Okna, złączenia i wzorce analityczne: ASOF, ANTI, QUALIFY, ROLLUP, FILTER, rank, średnia krocząca, deduplikacja"
---

# Okna, złączenia i wzorce analityczne

## Kiedy czytać ten plik

Gdy zlecenie brzmi „ranking”, „narastająco”, „zmiana do poprzedniego okresu”, „kto nie ma płatności”,
„kurs z dnia faktury”, „suma częściowa i ogółem”. Zamiast pętli w Pythonie to są pojedyncze zapytania.
Dane: `scripts/dane-przykladowe.sh`.

## Okna

```sql
SELECT produkt, kwota,
       rank() OVER w AS miejsce,
       round(avg(kwota) OVER (PARTITION BY produkt ORDER BY data ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 0) AS srednia_2,
       round(100 * kwota / sum(kwota) OVER (), 1) AS udzial_proc
FROM 'sprzedaz.csv'
WINDOW w AS (PARTITION BY produkt ORDER BY kwota DESC);
```

| Potrzeba | Zapis |
|---|---|
| poprzednia wartość, różnica | `lag(x) OVER (ORDER BY data)` |
| numer w grupie, pierwszy lub najlepszy wiersz | `QUALIFY row_number() OVER (PARTITION BY g ORDER BY x DESC) = 1` |
| ranking z remisami | `rank()`; bez luk `dense_rank()` |
| narastająco | `sum(x) OVER (PARTITION BY g ORDER BY data)` |
| średnia krocząca z N okresów | `avg(x) OVER (ORDER BY data ROWS BETWEEN N-1 PRECEDING AND CURRENT ROW)` |
| udział w całości | `x / sum(x) OVER ()` |
| kwartyle | `ntile(4) OVER (ORDER BY x)` |

`ORDER BY` w oknie bez `ROWS` ma ramkę „do bieżącego wiersza włącznie z remisami”: przy powtórzonych datach
suma narastająca skacze od razu o wszystkie wiersze z tą datą. Gdy potrzebujesz sumy wiersz po wierszu,
dodaj `ROWS UNBOUNDED PRECEDING` i jednoznaczny klucz sortowania.

## Złączenia

| Potrzeba | Zapis |
|---|---|
| wiersze bez odpowiednika (anty) | `FROM a ANTI JOIN b USING (klucz)` |
| wiersze z odpowiednikiem bez rozmnażania | `FROM a SEMI JOIN b USING (klucz)` |
| wartość obowiązująca w dniu zdarzenia (kurs, cennik) | `FROM zdarzenia z ASOF LEFT JOIN kursy k ON z.ts >= k.od` |
| jeden wiersz słownika na klucz | `QUALIFY row_number() OVER (PARTITION BY klucz ORDER BY od DESC) = 1` |
| różnica zbiorów | `EXCEPT`, `INTERSECT` |

`ASOF JOIN` zastępuje podzapytanie „ostatni kurs sprzed daty” i jest szybki na milionach wierszy. Wynik na
danych próbnych: zdarzenie z 5 marca dostało kurs z 1 marca (4,30), zdarzenie z 20 marca kurs z 10 marca
(4,25). Kontrola liczności po `JOIN` (przed raportem): `scripts/kontrola-joinu.sql`.

## Sumy częściowe i warunkowe

```sql
SELECT miasto,
       sum(kwota) FILTER (WHERE data <  '2026-02-01') AS styczen,
       sum(kwota) FILTER (WHERE data >= '2026-02-01') AS luty
FROM 'sprzedaz.csv' GROUP BY ROLLUP (miasto) ORDER BY 1;
```

`ROLLUP` dodaje wiersz sum ogółem (miasto = NULL); `FILTER` zastępuje `CASE WHEN` w agregacji. Nazwij
wiersz ogółem: `coalesce(miasto, 'RAZEM')`.

## Deduplikacja

```sql
SELECT count(*) - count(DISTINCT (data, produkt, miasto)) AS duplikaty FROM 'sprzedaz.csv';
SELECT * FROM 'sprzedaz.csv' QUALIFY row_number() OVER (PARTITION BY data, produkt, miasto ORDER BY kwota DESC) = 1;
```

Najpierw policz duplikaty i opisz w raporcie, który wiersz zostaje i dlaczego; potem usuń.

## Próbka do szybkiej oceny

`FROM 'duzy.parquet' USING SAMPLE 1000 ROWS` albo `USING SAMPLE 1%` daje losową próbkę do kształtu danych;
nie do sum, które zgłaszasz jako wynik.

## Przepisy

Kurs z dnia zdarzenia (`ASOF`) i różnica czasu do poprzedniego zdarzenia:

```bash przepis
cat > t.sql <<'SQL'
CREATE TABLE zdarzenia AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-03-05 10:00'), (2, TIMESTAMP '2026-03-20 12:00')) t(id, ts);
CREATE TABLE kursy AS SELECT * FROM (VALUES (TIMESTAMP '2026-03-01', 4.30), (TIMESTAMP '2026-03-10', 4.25)) t(od, kurs);
SELECT z.id, k.kurs FROM zdarzenia z ASOF LEFT JOIN kursy k ON z.ts >= k.od ORDER BY 1;
SQL
duckdb -csv -f t.sql
# oczekiwane: 1,4.30
# oczekiwane: 2,4.25
```

Anty-złączenie, `ROLLUP` z sumą ogółem i ranking z oknem nazwanym:

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT s.miasto, s.kwota FROM 'sprzedaz.csv' s ANTI JOIN read_json_auto('klienci.json') k USING (miasto)"
duckdb -csv -c "SELECT coalesce(miasto, 'RAZEM') AS miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ROLLUP (miasto) ORDER BY suma DESC LIMIT 1"
duckdb -csv -c "SELECT produkt, kwota, rank() OVER w AS miejsce FROM 'sprzedaz.csv' WINDOW w AS (PARTITION BY produkt ORDER BY kwota DESC) QUALIFY miejsce = 1 ORDER BY produkt"
# oczekiwane: Wroclaw,9500
# oczekiwane: RAZEM,58900
# oczekiwane: System AI,25000,1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/okna-i-zlaczenia.md`
