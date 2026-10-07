# Dodatkowe podpolecenia qsv (przetestowane)

## apply — transformacje wartości kolumny bez pisania skryptu

```
qsv apply operations upper miasto klienci.csv
```
**Wynik potwierdzony testem:** kolumna `miasto` zamieniona na wielkie litery (`WARSZAWA`,
`KRAKOW`, `GDANSK`) we wszystkich wierszach. `apply operations` przyjmuje listę operacji do
zastosowania po kolei (`upper`, `lower`, `trim`, `titlecase`, `replace`, `regex_replace`, `round` i
inne) — do prostego czyszczenia/normalizacji tekstu w kolumnie bez pisania skryptu Python, jedno
polecenie zamiast otwierania danych w edytorze/arkuszu.

## select z wykluczeniem kolumn (`!`)

```
qsv select '!wartosc' klienci.csv
```
**Wynik potwierdzony testem:** wszystkie kolumny **poza** `wartosc` (`id,imie,miasto`) — odwrotność
zwykłego `select kolumna1,kolumna2` (wymienianie kolumn do zachowania); przydatne, gdy tabela ma
wiele kolumn i wygodniej wskazać te **kilka**, które trzeba usunąć, niż wymieniać wszystkie
pozostałe do zachowania.

## schema — automatyczne wygenerowanie JSON Schema z rzeczywistych danych

```
qsv schema klienci.csv
cat klienci.csv.schema.json
```
**Wynik potwierdzony testem:** plik `klienci.csv.schema.json` z pełnym schematem JSON Schema
(draft 2020-12) — dla kolumny `id` (liczba całkowita, 6 unikalnych wartości) automatycznie
wygenerowany `"enum": [1,2,3,4,5,6]` oraz `"minimum": 1, "maximum": 6`; analogicznie dla `imie`
(5 unikalnych wartości) i `miasto` (3 unikalne). **Zawsze przejrzyj wygenerowany schemat przed
użyciem produkcyjnym** — dla kolumn z małą liczbą unikalnych wartości `qsv` agresywnie generuje
`enum` (co ma sens dla `miasto`, ale może być niepożądane dla kolumny, która **przypadkiem** ma
mało unikalnych wartości w małej próbce, a w pełnym zbiorze danych będzie ich znacznie więcej).
Wygenerowany schemat nadaje się bezpośrednio jako wejście do `qsv validate --schema
klienci.csv.schema.json inny_plik.csv` — walidacja **struktury i wartości**, nie tylko liczby
kolumn (mocniejsza forma niż podstawowe `validate` bez schematu, przepis 10 głównego pliku).

## stats --everything — pełen zestaw miar statystycznych (kwartyle, skośność, moda)

```
qsv stats --everything klienci.csv
```
**Wynik potwierdzony testem:** dodatkowe kolumny wyniku względem zwykłego `stats` (przepis 2
głównego pliku): `q1`/`q2_median`/`q3`/`iqr` (kwartyle i rozstęp międzykwartylowy), `skewness`
(skośność rozkładu), `mode`/`mode_count`/`antimode` (wartość najczęstsza/najrzadsza),
`percentiles` (rozkład procentylowy w jednym polu: `5: 1|10: 1|40: 3|...`), `cardinality`/
`uniqueness_ratio`. Pełna analiza rozkładu danych jednym poleceniem — przydatna przy pierwszym,
dogłębnym audycie nieznanego zbioru danych klienta, kiedy podstawowy `stats` nie wystarcza do
oceny, czy dane mają wartości odstające (`skewness` wysokie, `iqr` wąskie względem `range`).

## index — przyspieszenie kolejnych operacji na dużym pliku

```
qsv index klienci.csv
ls klienci.csv.idx
```
**Wynik potwierdzony testem:** utworzony plik `klienci.csv.idx` obok oryginału. Indeks pozwala
podpoleceniom takim jak `slice`/`sample`/`count` na **natychmiastowy** dostęp swobodny do dowolnego
wiersza bez skanowania całego pliku od początku — bez znaczenia dla pliku 6-wierszowego z tego
testu, ale istotne dla plików rzędu milionów wierszy, gdzie bez indeksu każde `qsv slice --start
500000` musiałoby przeczytać wszystkie poprzedzające wiersze. Indeks trzeba **odświeżyć** ręcznie
(`qsv index` ponownie) po każdej zmianie zawartości pliku źródłowego — `qsv` nie robi tego
automatycznie i nie ostrzega, jeśli indeks jest nieaktualny względem zmienionego pliku.

## Wzorzec: pełny raport jakości danych przed przekazaniem klientowi

```bash
#!/bin/sh
PLIK="$1"
echo "=== Struktura ==="
qsv headers "$PLIK"
qsv count "$PLIK"
echo "=== Spojnosc ==="
qsv validate "$PLIK"
echo "=== Statystyki ==="
qsv stats --everything "$PLIK"
echo "=== Duplikaty ==="
ORYG=$(qsv count "$PLIK")
BEZ_DUP=$(qsv dedup "$PLIK" | qsv count -)
echo "Wierszy oryginalnie: $ORYG, po deduplikacji: $BEZ_DUP"
```

Prosty skrypt łączący kilka podpoleceń `qsv` w jeden raport diagnostyczny — przydatny jako
standardowy pierwszy krok przy otrzymaniu nowego pliku CSV od klienta, zanim dane trafią do
dalszego przetwarzania/importu.

## Porównanie z alternatywami dostępnymi na serwerze Nexusa

| Potrzeba | qsv | Alternatywa na serwerze |
|---|---|---|
| Szybka statystyka/filtr/sort pojedynczego pliku CSV | **Tak, pierwszy wybór** | `python (dane)` + pandas — wolniejsze do uruchomienia, ale elastyczniejsze dla nietypowych przekształceń |
| Trwała baza z wieloma powiązanymi tabelami, wielokrotne różnorodne zapytania | Nie (płaski plik za każdym razem) | `sqlite-utils`/`datasette` (skill `datasette`) — import raz, potem szybkie zapytania SQL na indeksowanej bazie |
| Dane w formacie innym niż CSV/TSV (JSON, Parquet, Excel) | Częściowo (niektóre kompilacje mają `qsv excel`/`qsv json`) — sprawdź `qsv --list` na tej instalacji | `jq` (JSON), `python (dane)` z bibliotekami `openpyxl`/`pyarrow` dla Excel/Parquet |
| Wizualizacja/wykres z danych | Ograniczone (`qsv viz`, jeśli wkompilowane — potwierdzone obecne we fladze wersji tej instalacji, ale nie testowane w tym skillu) | Skrypt Python z `matplotlib`, albo dataviz w artefakcie |
| Dane przestrzenne (współrzędne, geokodowanie) | Częściowo (`qsv geocode`, potwierdzone obecne we fladze wersji) | `qgis_process`/narzędzia geoprzestrzenne dedykowane (poza zakresem tego skilla) |

Ta tabela pomaga agentowi szybko zdecydować, czy zadanie w ogóle pasuje do `qsv`, zanim zacznie
sprawdzać dokładną składnię konkretnego podpolecenia.

## Kolejność łączenia podpoleceń w typowym potoku analitycznym

Sprawdzony w przepisie 12 głównego pliku wzorzec (`select` → `sort` → `slice`) uogólnia się na
dłuższe łańcuchy — kolejność ma znaczenie dla wydajności: filtruj/zawężaj (`select`, `search`)
**najpierw**, sortuj/agreguj (`sort`, `frequency`, `sqlp`) **później**, na już zawężonym zbiorze.
Odwrotna kolejność (sortowanie całego, dużego pliku przed zawężeniem kolumn) marnuje czas na
przetwarzanie danych, które i tak zostaną odrzucone w kolejnym kroku potoku — zasada ogólna, znana
z optymalizacji zapytań SQL i potoków powłoki (`grep` przed `sort`), zastosowana identycznie do
łańcuchów podpoleceń `qsv`.
