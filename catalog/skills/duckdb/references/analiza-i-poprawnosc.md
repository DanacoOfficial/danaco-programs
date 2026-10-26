---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/analiza-i-poprawnosc.md
temat: "Analiza w DuckDB i kontrola poprawności: agregacje, okna, PIVOT, QUALIFY, rozmnożenie JOIN, NULL w NOT IN, szereg czasowy"
---

# Analiza i kontrola poprawności wyniku

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz zapytania analityczne na danych klienta i musisz mieć pewność, że
wynik jest poprawny, a nie tylko poprawny składniowo: sumy po złączeniach, NULL w warunkach,
miesiące bez sprzedaży, zdublowane wiersze.

## Spis treści

1. Co odróżnia poprawny wynik od przypadkowego
2. Agregacje, okna, przestawienie
3. Rozmnożenie wierszy po JOIN
4. NULL w NOT IN
5. Szereg czasowy bez luk
6. Duplikaty
7. Zapytania w plikach
8. Lista kontrolna

## 1. Co odróżnia poprawny wynik od przypadkowego

1. **Typy sprawdzone przed liczeniem** (`DESCRIBE`, `SUMMARIZE`).
2. **Liczność kontrolowana na każdym etapie**: liczba wierszy przed i po `JOIN`, po filtrze, po
   deduplikacji.
3. **Świadoma obsługa NULL i odrzuconych wierszy**: ile pominięto i dlaczego, liczba w raporcie.
4. **Sumy kontrolne**: suma po grupach równa sumie całości; wynik zgodny z niezależnym źródłem
   (na przykład sumą z systemu księgowego).
5. **Powtarzalność**: zapytanie w pliku `.sql`, dane wejściowe nienadpisane, wynik do pliku.

## 2. Agregacje, okna, przestawienie

```sql
SELECT miasto, count(*) AS n, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC;
SELECT produkt, data, kwota, sum(kwota) OVER (PARTITION BY produkt ORDER BY data) AS narastajaco FROM 'sprzedaz.csv';
SELECT * FROM 'sprzedaz.csv' QUALIFY row_number() OVER (PARTITION BY produkt ORDER BY kwota DESC) = 1;
PIVOT (SELECT miasto, kwota FROM 'sprzedaz.csv') ON miasto USING sum(kwota);
```

- `GROUP BY ALL` grupuje po wszystkich kolumnach niezagregowanych, więc zmiana listy kolumn nie
  wymaga poprawiania grupowania.
- `QUALIFY` filtruje po funkcji okna bez podzapytania; przykład wybiera najlepszą sprzedaż każdego
  produktu.
- `PIVOT ... ON miasto USING sum(kwota)` robi z wartości miasta osobne kolumny i grupuje po wszystkich
  pozostałych kolumnach źródła; dla jednego wiersza sum podaj podzapytanie z samymi `miasto` i `kwota`.

Dla danych próbnych z `dane-przykladowe.sh`: suma `Warszawa` to 33600, `Krakow` 12000, `Gdansk`
3800, `Wroclaw` 9500, razem 58900. Sumy narastające `Strona WWW`: 4500, 8300, 12400.

## 3. Rozmnożenie wierszy po JOIN

Słownik opiekunów miast miał przypadkiem dwóch opiekunów jednego miasta. Złączenie z nim mnoży wiersze
sprzedaży tego miasta, a suma rośnie bez żadnego błędu. Zmierzone na 10 milionach wierszy: suma
wzrosła o 50% (z 1 999 386 365 do 2 999 379 760, wierszy 6 000 000 zamiast 4 000 000).

Kontrola z paczki: `$SKILL_DIR/scripts/kontrola-joinu.sql`. Na danych próbnych daje:

| Kontrola | Wynik |
|---|---|
| powtórzony klucz w słowniku | `Warszawa`, 2 powtórzenia |
| suma przed JOIN dla miast słownika | 45600 |
| suma po JOIN | 79200 |
| liczba wierszy po JOIN | 7 (powinno być 4) |

Zasada: przed złączeniem ze słownikiem sprawdź unikalność klucza, po złączeniu porównaj liczbę
wierszy i sumę kontrolną z wartościami sprzed.

## 4. NULL w NOT IN

```sql
SELECT 3 NOT IN (1, 2, NULL) AS wynik;
```

Wynik to NULL, a nie `true`. Jeśli lista z podzapytania zawiera choć jeden NULL, warunek
`WHERE x NOT IN (SELECT ...)` nie zwraca żadnego wiersza. Używaj `NOT EXISTS` albo złączenia
anty: `SELECT * FROM a ANTI JOIN b USING (klucz)`.

## 5. Szereg czasowy bez luk

Sam `GROUP BY` po miesiącu po cichu pomija miesiące bez sprzedaży, a wykresy i średnie wychodzą
zawyżone. Kalendarz z `generate_series` i `LEFT JOIN` pokazuje je jako 0. Skrypt
`$SKILL_DIR/scripts/szereg-czasowy.sql` robi to dla danych próbnych i liczy zmianę miesiąc do miesiąca:

| miesiąc | suma | zmiana w procentach |
|---|---|---|
| 2026-01-01 | 20300 | NULL |
| 2026-02-01 | 38600 | 90.1 |
| 2026-03-01 | 0 | NULL |

Marzec nie ma sprzedaży i dzięki kalendarzowi jest w wyniku.

## 6. Duplikaty

```sql
SELECT count(*), count(DISTINCT id) FROM 'dane.csv';
```

Różnica oznacza zdublowane wiersze, na przykład ten sam plik wczytany dwa razy przez wzorzec `*.csv`.
Do deduplikacji użyj `QUALIFY row_number() OVER (PARTITION BY klucz ORDER BY data DESC) = 1`.

## 7. Zapytania w plikach

Zapytania zapisuj w plikach `.sql` i uruchamiaj `duckdb -f plik.sql` (opcjonalnie z `-csv`). Plik
daje powtarzalność i można go dołączyć do raportu. Błąd SQL kończy się kodem wyjścia 1, więc skrypt
automatyzacji widzi porażkę.

## 8. Lista kontrolna

- `DESCRIBE` po wczytaniu: kolumny mają oczekiwane typy.
- Liczba wierszy wejścia, odrzuconych i wyniku zapisana w raporcie.
- Po każdym `JOIN` porównane liczba wierszy i suma kontrolna.
- Suma po grupach równa sumie całości.
- Wynik porównany z niezależnym źródłem, jeśli istnieje.
- Zapytanie w pliku `.sql`, wynik w pliku, kod wyjścia sprawdzony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/analiza-i-poprawnosc.md`
