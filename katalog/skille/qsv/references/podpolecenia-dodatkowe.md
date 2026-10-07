---
skill: qsv
danaco-id: danaco-id-0204
program: qsv
plik: references/podpolecenia-dodatkowe.md
temat: "Dodatkowe podpolecenia qsv: apply, select z wykluczeniem, schema, stats --everything, index, raport jakości, porównanie z alternatywami, kolejność kroków potoku"
---

# Dodatkowe podpolecenia qsv

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz czyszczenia tekstu w kolumnie bez skryptu (`apply`), wykluczenia kolumn (`select '!kolumna'`), pełnej statystyki rozkładu (`stats --everything`), automatycznego schematu (`schema`), indeksu dla dużego pliku albo gdy decydujesz, czy zadanie pasuje do `qsv`, czy do innego narzędzia. Wyniki sprawdzono na tym serwerze (qsv 23.0.1).

## `apply`: transformacje wartości kolumny

```
qsv apply operations upper miasto klienci.csv
```

- Wynik: kolumna `miasto` zamieniona na wielkie litery (`WARSZAWA`, `KRAKOW`, `GDANSK`) we wszystkich wierszach.
- `apply operations` przyjmuje listę operacji stosowanych po kolei: `upper`, `lower`, `trim`, `titlecase`, `replace`, `regex_replace`, `round` i inne.
- Służy do prostego czyszczenia i normalizacji tekstu w kolumnie bez pisania skryptu.

## `select` z wykluczeniem kolumn (`!`)

```
qsv select '!wartosc' klienci.csv
```

- Wynik: wszystkie kolumny poza `wartosc` (`id,imie,miasto`).
- To odwrotność zwykłego `select kolumna1,kolumna2`.
- Wygodne, gdy tabela ma wiele kolumn i łatwiej wskazać te kilka do usunięcia niż wymieniać wszystkie do zachowania.
- Wykrzyknik ujmij w apostrofy, żeby powłoka go nie interpretowała.

## `schema`: JSON Schema z rzeczywistych danych

```
qsv schema klienci.csv
```

Powstaje plik `klienci.csv.schema.json` ze schematem JSON Schema (draft 2020-12).

- Dla kolumny `id` (liczba całkowita, 6 unikalnych wartości) automatycznie powstaje `"enum": [1,2,3,4,5,6]` oraz `"minimum": 1, "maximum": 6`.
- Analogicznie dla `imie` (5 unikalnych wartości) i `miasto` (3 unikalne).
- Dla kolumn z małą liczbą unikalnych wartości `qsv` agresywnie generuje `enum`. To ma sens dla `miasto`, ale może być niepożądane dla kolumny, która przypadkiem ma mało wartości w małej próbce.
- Zawsze przejrzyj wygenerowany schemat przed użyciem produkcyjnym.
- Schemat nadaje się jako wejście do `qsv validate`, który sprawdza strukturę i wartości, a nie tylko liczbę kolumn.

## `stats --everything`: pełen zestaw miar

```
qsv stats --everything klienci.csv
```

Dodatkowe kolumny względem zwykłego `stats`:

| Miara | Znaczenie |
|---|---|
| `q1`, `q2_median`, `q3`, `iqr` | kwartyle i rozstęp międzykwartylowy |
| `skewness` | skośność rozkładu |
| `mode`, `mode_count`, `antimode` | wartość najczęstsza i najrzadsza |
| `percentiles` | rozkład procentylowy w jednym polu |
| `cardinality`, `uniqueness_ratio` | liczba i udział unikalnych wartości |

Przydatne przy pierwszym, dogłębnym audycie nieznanego zbioru. Wysoka skośność i wąskie `iqr` względem `range` sygnalizują wartości odstające.

## `index`: dostęp swobodny w dużym pliku

```
qsv index klienci.csv
```

- Powstaje plik `klienci.csv.idx` obok oryginału.
- `slice`, `sample` i `count` działają wtedy natychmiast na dowolnym wierszu, bez skanowania pliku od początku.
- Dla pliku sześciowierszowego nie ma to znaczenia, dla milionów wierszy ma ogromne.
- Po zmianie pliku źródłowego przebuduj indeks (`qsv index`) albo usuń go przez `qsv clean`.

## Raport jakości danych przed przekazaniem klientowi

Skrypt `scripts/raport-jakosci.sh` łączy kilka podpoleceń w jeden raport:

1. nagłówki i liczba wierszy;
2. zgodność z RFC4180 (`validate`);
3. statystyki rozszerzone (`stats --everything`);
4. liczba wierszy przed i po usunięciu duplikatów całych wierszy.

Użycie: `sh scripts/raport-jakosci.sh plik.csv`. To standardowy pierwszy krok przy otrzymaniu nowego pliku CSV od klienta, zanim dane trafią do importu.

## Porównanie z alternatywami na serwerze

| Potrzeba | `qsv` | Alternatywa |
|---|---|---|
| szybka statystyka, filtr, sortowanie pojedynczego CSV | pierwszy wybór | `python-dane` z biblioteką do ramek danych: wolniejszy start, większa elastyczność |
| trwała baza z wieloma powiązanymi tabelami | nie, plik płaski za każdym razem | `sqlite-utils`, `datasette`: import raz, potem zapytania SQL |
| złożone złączenia i agregacje na wielu plikach | częściowo (`sqlp`, `joinp`) | `duckdb` |
| przekształcenia rekordów w strumieniu | częściowo | `mlr` |
| dane w JSON | konwersje `json`, `jsonl`, `tojsonl` | `jq` |
| arkusze z formułami i stylami | tylko dane | narzędzia Excela |
| wykres z danych | ograniczone | skrypt Pythona z biblioteką do wykresów |

## Kolejność kroków w potoku

- Filtruj i zawężaj (`select`, `search`) najpierw, sortuj i agreguj (`sort`, `frequency`, `sqlp`) później, na zawężonym zbiorze.
- Odwrotna kolejność marnuje czas na przetwarzanie danych, które i tak zostaną odrzucone.
- To ta sama zasada co przy zapytaniach SQL i potokach powłoki (`grep` przed `sort`).
- Każda podkomenda parsuje CSV od nowa, więc przy wielu krokach na dużym pliku rozważ `sqlp`, który robi to w jednym przebiegu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qsv` · danaco-id-0204 · plik `references/podpolecenia-dodatkowe.md`
