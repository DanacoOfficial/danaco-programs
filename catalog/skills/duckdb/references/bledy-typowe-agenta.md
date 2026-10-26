---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle przy analizie plików w DuckDB, ze wzorami złe i dobre"
---

# Błędy typowe agenta przy duckdb

## Kiedy czytać ten plik

Przed pierwszym zapytaniem i przed oddaniem wyniku. Każdy punkt to błąd, który model popełnia, bo
wynik wygląda wiarygodnie. Zmierzone na `duckdb` 1.5.5.

## 1. Zaufanie autodetekcji

Złe:
```sql
SELECT sum(kwota) FROM 'eksport.csv';   -- kwota wykryta jako VARCHAR, albo daty zgadnięte po cichu
```
Dobre:
```sql
DESCRIBE SELECT * FROM read_csv('eksport.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y');
```
Autodetekcja czyta próbkę (domyślnie 20 480 wierszy). Błędny wiersz dalej w pliku wywala zapytanie albo
zmienia typ całej kolumny. Daty `03/05/2026` wczytają się jako 3 maja bez ostrzeżenia.

## 2. Pętla w Pythonie zamiast SQL

Złe: `csv.DictReader` i słownik sum. Dobre: `GROUP BY`. Zmierzone na 5 mln wierszy: Python 8,75 s,
`duckdb` 0,45 s (4 wątki). Na 60 mln wierszy (5,5 GB) `duckdb` grupuje CSV w 5,4 s, Python potrzebowałby
ponad 100 s i kodu do obsługi błędów.

## 3. `count(*)` jako dowód, że wczytało się wszystko

`SELECT count(*) FROM read_csv(...)` nie czyta kolumn, więc nie wykrywa błędów konwersji; tabela
odrzuconych jest pusta, a w danych jest zły wiersz. Wczytaj pełne wiersze (`CREATE TABLE t AS FROM
read_csv(..., store_rejects=true)`) i dopiero potem czytaj `reject_errors`.

## 4. `JOIN` bez kontroli klucza

Słownik z dwoma wierszami dla Warszawy zmienia sumę z 45 600 na 79 200 (przepis 11 w `SKILL.md`). Przed
złączeniem: `SELECT klucz, count(*) FROM slownik GROUP BY 1 HAVING count(*) > 1`. Gdy duplikaty są
zamierzone, wybierz jeden wiersz (`QUALIFY row_number() OVER (PARTITION BY klucz ORDER BY ...) = 1`).

## 5. `NOT IN` z NULL

`3 NOT IN (1, 2, NULL)` daje NULL, więc filtr odrzuca wszystko. Użyj `ANTI JOIN`:
`FROM faktury f ANTI JOIN platnosci p USING (id)`.

## 6. Sumy w `-json` jako napisy

`sum()` z liczb całkowitych to `HUGEINT`, w JSON wychodzi `"12000"`. Rzutuj `::BIGINT` albo `::DOUBLE`; dla
pieniędzy `::DECIMAL(18,2)` i w odbiorcy czytaj jako liczbę dziesiętną.

## 7. Pieniądze w `DOUBLE`

`0.1 + 0.2` w `DOUBLE` to 0.30000000000000004; suma 10 mln pozycji rozjeżdża się o grosze względem
księgi. Kwoty wczytuj jako `DECIMAL(18,2)` (`types={'kwota':'DECIMAL(18,2)'}`), nie `DOUBLE`.

## 8. NIP, PESEL, kod pocztowy jako liczba

Autodetekcja robi z `0123456789` liczbę 123456789 i gubi zero. Identyfikatory zawsze `VARCHAR`:
`types={'NIP nabywcy':'VARCHAR'}` albo `all_varchar=true`.

## 9. `strptime` zamiast `try_strptime`

`strptime` przerywa całe zapytanie na pierwszej złej dacie (`brak`, `n/d`). Czyszczenie robisz `try_strptime`
i `try_cast`, a potem **liczysz**, ile wartości nie dało się odczytać (`scripts/czysc-polskie-faktury.sql`).
Sam `try_*` bez rozliczenia ukrywa błąd.

## 10. Kodowanie obejście przez `latin-1`

`encoding='latin-1'` na pliku CP1250 daje błąd albo `Za¿ó³æ`. Poprawnie: `encoding='CP1250'` (nie
`windows-1250`, ta nazwa nie istnieje w DuckDB).

## 11. Szereg czasowy bez luk

`GROUP BY date_trunc('month', data)` pomija miesiące bez sprzedaży, więc wykres ma „dziurę” zamiast zera
i zmiana miesiąc do miesiąca porównuje niesąsiednie okresy. Wzór: `scripts/szereg-czasowy.sql`.

## 12. Tabela w trybie domyślnym jako wynik

Domyślne wyjście zawiera ramki i kody ANSI. Do pliku lub potoku: `-csv`, `-json`, `-markdown` albo `COPY`.

## 13. Wszystkie rdzenie i cała pamięć na serwerze współdzielonym

Domyślnie 32 wątki i ok. 100 GiB. Ustaw `SET threads=4; SET memory_limit='6GB';` (ciężkie próby: zasady
serwera) i `SET temp_directory` w katalogu roboczym, gdy sortowanie nie mieści się w pamięci.

## 14. Wynik opisany bez rozliczenia

„Policzone, wyszło 58 900” bez liczby wierszy wejścia i odrzuconych. Raport zawiera trzy liczby i ścieżkę
do zapytania (`references/kryteria-jakosci.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/bledy-typowe-agenta.md`
