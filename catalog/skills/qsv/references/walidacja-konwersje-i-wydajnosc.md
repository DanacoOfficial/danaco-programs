---
skill: qsv
danaco-id: danaco-id-0204
program: qsv
plik: references/walidacja-konwersje-i-wydajnosc.md
temat: "qsv: walidacja i schemat jako kontrola danych, konwersje do Excela, Parquet, SQLite i JSON, replace i apply, diff, split i partition, pliki pomocnicze, wydajność i duże pliki"
---

# Walidacja, konwersje i wydajność w qsv

**Kiedy czytać ten plik.** Sięgnij po niego, gdy budujesz kontrolę jakości dla powtarzalnych dostaw CSV, konwertujesz CSV do innych formatów, poprawiasz wartości w kolumnach, porównujesz dwie wersje pliku, dzielisz duży plik albo planujesz pracę na pliku większym niż pamięć. Wyniki sprawdzono w qsv 23.0.1; zbudowanym z jemalloc, Polars 0.55 i rozszerzeniami (76 podkomend).

## Walidacja i schemat jako kontrola danych

```
qsv validate dane.csv
qsv schema dane.csv
qsv validate dane.csv dane.csv.schema.json
```

- `validate` bez schematu potwierdza zgodność z RFC4180: wynik zawiera `Valid` oraz liczbę kolumn i rekordów.
- `schema` tworzy plik JSON Schema z wywnioskowanymi typami i listami wartości (enum).
- `validate` ze schematem sprawdza strukturę i wartości kolejnych plików.
- Niezgodność (nowa kolumna, zły typ) kończy się kodem błędu, zanim dane trafią dalej.
- Obieg dla powtarzalnej dostawy: wygeneruj schemat na pliku wzorcowym, przejrzyj go i waliduj nim kolejne dostawy.

## Konwersje

| Wywołanie | Efekt |
|---|---|
| `qsv to xlsx wynik.xlsx dane.csv` | arkusz Excela (arkusz `dane`) |
| `qsv to parquet dane.parquet dane.csv` | kolumnowy Parquet do analityki |
| `qsv to sqlite baza.db dane.csv` | tabela w bazie SQLite |
| `qsv excel arkusz.xlsx -o dane.csv` | odwrotnie: arkusz Excela do CSV |
| `qsv tojsonl dane.csv` | JSON Lines, jeden obiekt na wiersz |
| `qsv json tablica.json` | tablica obiektów JSON do CSV |

- `to xlsx` przenosi dane, nie formuły ani style. Arkusze z formułami wymagają narzędzi Excela.
- `to` ładuje CSV także do PostgreSQL jednym poleceniem.
- Konwersja do JSON Lines to pomost do `jq`: qsv robi konwersję strukturalną, `jq` operuje na strukturze JSON.
- `qsv safenames` przed `to sqlite` normalizuje nagłówki do postaci zdatnej dla kolumn bazy.

## Poprawianie wartości: `replace` i `apply`

```
qsv replace 'Gdansk' 'Gdańsk' -s miasto dane.csv
qsv apply operations upper miasto dane.csv
```

- `replace` podmienia wzorzec regex w wybranej kolumnie albo wszędzie.
- `apply operations` stosuje łańcuch operacji (zmiana wielkości, `trim`, obliczenia, parsowanie dat) do kolumny.
- Obie zachowują strukturę CSV, w tym poprawne cytowanie pól.

## Porównanie dwóch wersji pliku: `diff`

```
qsv diff stary.csv nowy.csv
```

- Pokazuje dodane, usunięte i zmienione wiersze.
- W odróżnieniu od tekstowego `diff` rozumie strukturę CSV, więc przetasowanie kolejności wierszy nie generuje szumu.
- Przydatne do audytu zmian między wersjami zbioru, na przykład przed i po imporcie.

## Dzielenie i partycjonowanie

```
qsv split -s 100000 czesci/ duzy.csv
qsv partition miasto podzial/ dane.csv
```

- `split` tnie zbiór na kawałki o zadanej liczbie wierszy, do przetwarzania równoległego lub limitów narzędzi.
- `partition` rozdziela wiersze do plików według wartości kolumny (osobny CSV na miasto).
- Oba tworzą katalog wyjściowy; przy próbach kieruj go do `$TMPDIR`.

## Prezentacja na końcu potoku

| Podkomenda | Efekt |
|---|---|
| `table` | wyrównuje CSV do kolumn, czytelny podgląd w terminalu |
| `color` | dodaje kolory |
| `flatten` | jeden rekord jako lista `pole: wartość`, dla szerokich tabel |

To narzędzia prezentacji, nie do dalszego przetwarzania maszynowego.

## Wsad: `foreach` i `template`

```
qsv foreach klient 'echo "klient: {}"' dane.csv
qsv template --template 'Faktura dla {{klient}} na {{kwota}} zł' dane.csv
```

- `foreach` wykonuje polecenie powłoki dla każdego wiersza, podstawiając kolumny.
- `template` renderuje szablon tekstowy z danych, do generowania plików, e-maili lub poleceń.

## Pliki pomocnicze i indeksy

- Indeks (`qsv index plik.csv`) tworzy `plik.csv.idx` obok danych i przyspiesza `count`, `slice`, `sample` oraz `stats`.
- Indeks jest nieaktualny po zmianie pliku; `qsv clean` usuwa pliki generowane przez qsv.
- `stats`, `frequency` i `schema` zapisują pliki pomocnicze obok danych (`*.stats.csv`, `*.schema.json`).
- Przy pracy na plikach projektu kieruj wejście i wyjście do `$TMPDIR`.
- `extsort` i `extdedup` używają dysku zamiast pamięci; ich pliki tymczasowe kieruj do `$TMPDIR`.

## Wydajność

- `stats` na 500 000 wierszy zajął 0,26 s dzięki równoległości i jemalloc.
- Większość podkomend przetwarza plik strumieniowo, więc radzi sobie z plikami większymi niż pamięć.
- Do sortowania i deduplikacji ogromnych plików służą `extsort` i `extdedup`; `snappy` kompresuje dane pośrednie.
- `sqlp` i `joinp` (Polars) są zwykle szybsze od `sort` z `join` przy dużych, złożonych operacjach.
- Potok kilku podpoleceń jest efektywny, ale każda parsuje CSV od nowa; przy wielu krokach rozważ `sqlp`.
- Wąskim gardłem bywa dysk, nie procesor.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qsv` · danaco-id-0204 · plik `references/walidacja-konwersje-i-wydajnosc.md`
