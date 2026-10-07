---
skill: qsv
danaco-id: danaco-id-0204
program: qsv
plik: references/statystyki-sql-i-laczenie.md
temat: "qsv: stats i typy kolumn, frequency, search i select, sort i dedup, join i joinp, sqlp (SQL Polars), slice i sample, polskie znaki i separator średnik"
---

# Statystyki, filtrowanie, łączenie i SQL w qsv

**Kiedy czytać ten plik.** Sięgnij po niego, gdy liczysz statystyki kolumn, tabelę częstości, filtrujesz wiersze wyrażeniem regularnym, deduplikujesz po kluczu, łączysz dwa pliki albo piszesz zapytanie SQL do CSV. Wyniki sprawdzono na pliku próbnym o kolumnach `id,klient,kwota,miasto` (5 wierszy, suma kwot 5350) w qsv 23.0.1.

## `count`: liczba rekordów

- `qsv count dane.csv` daje liczbę rekordów bez nagłówka (dla pliku próbnego `5`).
- Z indeksem (`qsv index`) działa w stałym czasie niezależnie od rozmiaru pliku.
- Dla plików bez nagłówka dodaj `--no-headers`, inaczej pierwszy wiersz nie jest liczony jako dane.

## `stats`: typy i miary kolumn

```
qsv stats dane.csv | qsv table
```

- `stats` wnioskuje typ każdej kolumny (na przykład Integer, String) i liczy sumę, minimum, maksimum, średnią, odchylenie standardowe, wariancję, liczbę pustych i więcej.
- Dla kolumny `kwota` w pliku próbnym: suma 5350, średnia 1070, odchylenie około 860.
- `qsv table` wyrównuje wynik do czytelnych kolumn.
- `--everything` włącza dodatkowe miary (mediana, kwartyle, mody) kosztem czasu.
- Pułapka: `stats` zapisuje obok wejścia plik pamięci podręcznej `<nazwa>.stats.csv`. W katalogu tylko do odczytu albo cudzym skopiuj CSV do katalogu roboczego.

## `headers` i `select`

| Wywołanie | Efekt |
|---|---|
| `qsv headers dane.csv` | ponumerowana lista kolumn |
| `qsv select klient,kwota dane.csv` | tylko wybrane kolumny, w podanej kolejności |
| `qsv select '!id' dane.csv` | wszystkie kolumny poza `id` |
| `qsv select 1-3 dane.csv` | kolumny po zakresie indeksów |

`select` przyjmuje nazwy, indeksy i zakresy; zmienia kolejność i może duplikować kolumny.

## `search`: filtrowanie wyrażeniem regularnym

```
qsv search -s klient Kowalski dane.csv | qsv select id,kwota -
```

- Przepuszcza tylko wiersze, w których kolumna `klient` pasuje do wzorca (w pliku próbnym id 1 i 3).
- Myślnik `-` oznacza standardowe wejście.
- `search` bez `-s` szuka we wszystkich kolumnach; `--invert-match` odwraca wybór.
- `searchset` filtruje po zbiorze wzorców z pliku.

## `frequency`: tabela częstości

```
qsv frequency -s miasto dane.csv
```

- Wynik ma kolumny `field,value,count,percentage,rank`.
- Dla pliku próbnego: Gdansk 2 (40%), Warszawa 2 (40%), Krakow 1 (20%).
- `--limit N` ogranicza wynik do najczęstszych wartości, przydatne przy kolumnach o wielu unikalnych wartościach.

## `sort` i `dedup`

```
qsv sort -s klient dane.csv | qsv dedup -s klient -
```

- `dedup` wymaga danych posortowanych po kluczu, dlatego najpierw `sort -s klient`.
- Wynik to po jednym wierszu na klienta; liczba usuniętych wierszy pojawia się na stderr.
- `sort` obsługuje `-N` (numerycznie), `-R` (losowo) i `--reverse`.
- Dla plików większych niż pamięć użyj `extsort` i `extdedup`.
- Pułapka: `qsv sort` porządkuje bajtowo, więc litery Ł, Ś i Ż trafiają na koniec, po Z. Polski porządek słownikowy daje `sort` pod `pl_PL`.

## `join`: łączenie po kluczu

```
qsv join miasto dane.csv miasto miasta.csv | qsv select klient,miasto,wojewodztwo -
```

- Składnia: `join KOLUMNA_LEWA lewy.csv KOLUMNA_PRAWA prawy.csv`.
- Domyślnie złączenie wewnętrzne; `--left`, `--right` i `--full` zmieniają jego rodzaj.
- Dla dużych zbiorów i złożonych złączeń szybszy bywa `joinp` (silnik Polars).

## `sqlp`: SQL na CSV przez Polars

```
qsv sqlp dane.csv "SELECT miasto, SUM(kwota) AS suma FROM _t_1 GROUP BY miasto ORDER BY suma DESC"
```

- Pliki wejściowe są tabelami `_t_1`, `_t_2` i dalej, w kolejności podania.
- Wynik dla pliku próbnego: Krakow 2500, Gdansk 2400, Warszawa 450.
- Można podać kilka plików i łączyć je zapytaniem JOIN.
- Pułapka: `sqlp` wypisuje na stderr kształt wyniku, na przykład `(1, 1)`. W potokach czytaj tylko stdout.
- Zapytania z agregacją w jednym przebiegu są zwykle szybsze niż długi łańcuch podpoleceń.

## `slice` i `sample`

| Wywołanie | Efekt |
|---|---|
| `qsv slice -s 1 -e 3 dane.csv` | wiersze o indeksach 1 i 2 (indeksowanie od 0, koniec wykluczony) |
| `qsv sample --seed 1 1000 duzy.csv` | 1000 losowych wierszy, powtarzalnie dzięki `--seed` |

Powtarzalna próbka jest kluczowa do testów na fragmencie dużego zbioru zamiast na całości.

## Polskie CSV: separator średnik

- Polskie pliki CSV często używają średnika. Bez `-d ';'` (albo `QSV_DEFAULT_DELIMITER`) cały wiersz jest jedną kolumną.
- `qsv sniff` wykrywa separator, kodowanie i typy w pliku z nieznanego źródła.
- Nagłówki do bazy: `qsv safenames dane.csv` normalizuje nazwy kolumn (bez spacji i znaków specjalnych).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qsv` · danaco-id-0204 · plik `references/statystyki-sql-i-laczenie.md`
