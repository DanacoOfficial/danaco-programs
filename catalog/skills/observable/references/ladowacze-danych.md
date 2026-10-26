---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/ladowacze-danych.md
temat: "Ładowarki danych: DuckDB z powłoki, Python, SQL w przeglądarce, agregacja i bezpieczeństwo danych w dist"
---

# Ładowarki danych

## Kiedy czytać ten plik

Gdy dane do raportu przychodzą z plików, baz lub API i trzeba je przygotować przy budowie. Ładowarki powłokowe z
DuckDB sprawdzono na 24 810 wierszach zamówień: agregacja do 21 wierszy miesięcznych, 8 miast i siatki 7×24 trwa
ułamek sekundy, a do przeglądarki trafia kilkaset bajtów zamiast 888 kB. Zapytania i polskie dane omawia paczka
`duckdb`.

## 1. Ładowarka powłokowa z DuckDB (pierwszy wybór)

`src/data/miesiace.csv.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
katalog="$(cd "$(dirname "$0")" && pwd)"
duckdb -csv -c "
  SELECT strftime(date_trunc('month', data), '%Y-%m-%d') AS miesiac, year(data) AS rok, month(data) AS nr_miesiaca,
         round(sum(kwota), 2) AS przychod, count(*) AS zamowien
  FROM read_csv('$katalog/zamowienia.csv', header = true, types = {'data': 'DATE'})
  GROUP BY 1, 2, 3 ORDER BY 1"
```

Pliki `.sh` muszą być wykonywalne (`chmod +x`). Sprawdź ładowarkę ręcznie: `bash src/data/miesiace.csv.sh | head`.
Typy kolumn podawaj jawnie (`types = {…}`), jak uczy `duckdb`: autodetekcja psuje NIP-y i daty `dd.mm.rrrr`.
`set -euo pipefail` sprawia, że błąd zapytania zatrzymuje budowę zamiast zapisać pusty plik.

Dlaczego CSV, a nie Parquet: dla kilkuset wierszy CSV jest czytelny i wystarcza. Dla dziesiątek tysięcy wierszy
agregatów używaj `*.parquet.sh` z `COPY (…) TO '/dev/stdout' (FORMAT parquet)` i `FileAttachment(…).parquet()`.

## 2. Ładowarka Pythona

Gdy potrzebna jest logika ponad SQL (walidacja, API, `pandas`): `src/data/miasta.csv.py` z `assets/miasta.csv.py`.
Wynik na `sys.stdout`, błąd przez `sys.exit("komunikat")` z kodem różnym od zera. Dla `pandas` shebang
`#!/usr/bin/env python-dane` i `chmod +x`.

## 3. Walidacja przed wypisaniem

Ładowarka, która po cichu zwraca dane niepełne, produkuje raport z błędną liczbą. Minimalny zestaw: kolumny wymagane
obecne; liczby parsują się; wynik niepusty; suma kontrolna zgodna z wejściem (np. `sum(przychod)` równa sumie kwot z
pliku). Szablon `assets/miasta.csv.py` robi pierwsze trzy.

## 4. DuckDB-WASM i bloki `sql`

Gdy odbiorca ma filtrować i przeliczać w przeglądarce:

````markdown
---
sql:
  zam: data/zamowienia.csv
---
```sql id=top
SELECT kategoria, round(sum(kwota)) AS przychod FROM zam GROUP BY 1 ORDER BY 2 DESC
```
```js
display(Plot.plot({marks: [Plot.barY(top, {x: "kategoria", y: (d) => Number(d.przychod)})]}))
```
````

Sprawdzone: strona zbudowana i wyrenderowana w Chromium, wykres z wynikiem zapytania, bez błędów konsoli; koszt: do
`dist/` trafia silnik (ok. 0,9 MB) i cały plik `zamowienia.csv` (u nas 888 kB). Zasady:

- `BigInt`: sumy całkowite wracają jako `BigInt`; owijaj `Number(…)` przed Plot.
- Cały plik źródłowy jest do pobrania przez każdego. Tylko dane, które odbiorca może zobaczyć w całości.
- Wynik bloku `sql id=nazwa` to zmienna w kolejnych blokach `js`.

Wybór: stały raport z kilkoma wykresami to ładowarka; eksploracyjny pulpit z filtrami to `sql`; raport z SQL i gotowymi
komponentami to `evidence-nowy`.

## 5. Co trafia do `dist/`

Plik trafia do `dist/_file` wyłącznie wtedy, gdy strona odwołuje się do niego (`FileAttachment`, `sql:`). Surowe
`zamowienia.csv` użyte tylko przez ładowarkę zostaje poza `dist/`; wynik ładowarki jest w `dist/`. Kontrola:
`ls dist/_file/data` i `grep -l` po kolumnach osobowych (PESEL, e-mail, imię) przed oddaniem.

## 6. Odświeżanie i pamięć podręczna ładowarek (pułapka zmierzona)

Framework ponownie uruchamia ładowarkę tylko wtedy, gdy zmienił się **plik ładowarki**. Nie śledzi plików, które
ładowarka czyta. Próba: po usunięciu dwóch wierszy z `zamowienia.csv` i ponownej budowie log pokazał
`load /data/miesiace.csv → [using stale]`, a wynik miał starą sumę (231 525,53 zamiast 231 073,24 dla stycznia 2025).
Raport z nieaktualnymi liczbami buduje się bez ostrzeżenia.

Naprawa: przed każdą budową po zmianie danych wejściowych usuń cache ładowarek,
`rm -r /pelna/sciezka/projektu/src/.observablehq/cache/data` (nie cały cache: importy npm zostają i budowa nie
potrzebuje sieci). W harmonogramie odświeżania to pierwszy krok. Po budowie porównaj sumę kontrolną z wejściem
(sekcja 3). Hasła do baz podawaj zmienną środowiskową, nigdy w pliku ładowarki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/ladowacze-danych.md`
