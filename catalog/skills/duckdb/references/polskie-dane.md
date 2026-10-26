---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/polskie-dane.md
temat: "Polskie dane w DuckDB: CP1250, średnik, przecinek dziesiętny, kwoty z zł, daty, NIP, czyszczenie z rozliczeniem"
---

# Polskie dane: kodowanie, liczby, daty, identyfikatory

## Kiedy czytać ten plik

Gdy plik pochodzi z polskiego programu księgowego, urzędu, banku albo z Excela: średnik zamiast przecinka,
przecinek dziesiętny, spacje w tysiącach, `zł` w kwocie, daty `dd.mm.rrrr`, kodowanie CP1250, NIP z zerem na
początku. Wzór wykonywalny: `scripts/polski-eksport.sh` (tworzy `faktury.csv` w CP1250) i
`scripts/czysc-polskie-faktury.sql`.

## Zasada: wczytaj jako tekst, wyczyść, rozlicz

Autodetekcja dobrze radzi sobie z czystymi plikami, a z polskim eksportem zgaduje: kwota `1 234,50 zł` zostaje
tekstem, `0123456789` staje się liczbą bez zera, `5 marca 2026` tekstem. Pewna kolejność:

1. `read_csv(..., encoding='CP1250', delim=';', all_varchar=true)` do tabeli `surowe`.
2. Tabela `czyste` z konwersją **funkcjami `try_*`** (zwracają NULL zamiast przerwać zapytanie).
3. Rozliczenie: wiersze wejścia = wyniku; liczba wartości, które miały treść, a po konwersji są NULL.

```sql
SELECT
    try_strptime("Data faktury", '%d.%m.%Y')::DATE AS data,
    try_cast(replace(regexp_replace("Kwota brutto", '[^0-9,]', '', 'g'), ',', '.') AS DECIMAL(12,2)) AS brutto
FROM read_csv('faktury.csv', encoding='CP1250', delim=';', all_varchar=true);
```

Wynik na przykładowych danych: 4 wiersze wejścia, 4 wyniku, 1 data i 1 kwota do poprawy (`brak`, `n/d`), suma
brutto 3333,50.

## Kodowanie

| Plik | Opcja |
|---|---|
| UTF-8 (z BOM lub bez) | nic; BOM jest usuwany |
| CP1250 (Windows, starsze programy księgowe) | `encoding='CP1250'` |
| ISO-8859-2 | `encoding='8859_2'` (zmierzone: poprawne litery); `ISO-8859-2` nie jest rozpoznane, a `ISO8859_2` zniekształciło `d` w „Łódź” |
| `windows-1250` | **nie działa**: „does not support the encoding” |
| `latin-1` na pliku CP1250 | błąd „File is not latin-1 encoded” albo zniekształcone litery |

Rozpoznanie kodowania: `file -i plik.csv` (CP1250 daje zwykle `charset=unknown-8bit`, ISO-8859-2 bywa
zgłaszane jako `iso-8859-1`). Po każdej zmianie kodowania obejrzyj wiersze z `ł`, `ó`, `ź`: nazwa kodowania,
która jest przyjęta, nie gwarantuje poprawnych liter. Gdy `encoding=` nie działa,
`iconv -f CP1250 -t UTF-8` zawsze zadziała.

## Liczby

| Zapis w pliku | Rozwiązanie |
|---|---|
| `1234,50` | `decimal_separator=','` w `read_csv` |
| `1 234,50` (spacja lub twarda spacja `chr(160)`) | tekst, potem `replace(replace(x, chr(160), ''), ' ', '')` i przecinek na kropkę |
| `1.234,50` (kropka tysięcy) | `thousands='.'` razem z `decimal_separator=','` |
| `1 234,50 zł`, `PLN` | `regexp_replace(x, '[^0-9,-]', '', 'g')`, potem przecinek na kropkę |
| `(120,00)` jako ujemna | `CASE WHEN x LIKE '(%)' THEN -1 ELSE 1 END * ...` |

Typ wynikowy pieniędzy: `DECIMAL(12,2)` albo `DECIMAL(18,2)`. `DOUBLE` tylko dla wielkości przybliżonych.

## Daty

`dateformat='%d.%m.%Y'` w `read_csv` albo `try_strptime(kolumna, '%d.%m.%Y')::DATE` na tekście.
`strptime` przerywa zapytanie na pierwszej złej dacie, `try_strptime` zwraca NULL, który trzeba policzyć.
Nazwy miesięcy po polsku („5 marca 2026”) nie mają formatu: zamień mapą
(`map(['stycznia', ...], [1, ...])`) albo `CASE`. Wynik `try_strptime` jest typu `TIMESTAMP`; `::DATE`.

## Identyfikatory

NIP, REGON, PESEL, kod pocztowy (`00-001`), numer konta: **zawsze `VARCHAR`** (`types={'NIP nabywcy':'VARCHAR'}`
albo `all_varchar=true`). Zero wiodące gubi się przy pierwszej konwersji do liczby i nie wróci.
Długość kontroluj zapytaniem: `SELECT count(*) FROM t WHERE length(nip) <> 10`.

## Zapis wyniku dla polskiego odbiorcy

| Odbiorca | Format |
|---|---|
| Excel dla człowieka | XLSX: `LOAD excel; COPY (...) TO 'raport.xlsx' (FORMAT xlsx, HEADER true, SHEET 'Raport')` |
| Starszy program wymagający średnika i przecinka | CSV: `COPY (...) TO 'x.csv' (HEADER, DELIMITER ';')`, kwoty `replace(kwota::VARCHAR, '.', ',')` w ostatnim kroku, ewentualnie `iconv -f UTF-8 -t CP1250` |
| Inny program, potok | Parquet albo `-json` z rzutowaniem sum |

## Przepisy

Eksport CP1250 z kwotami i brakami: czyszczenie z rozliczeniem. Kolumny wyniku: wejście, wynik, daty do
poprawy, kwoty do poprawy, suma brutto.

```bash przepis
bash $SKILL_DIR/scripts/polski-eksport.sh
duckdb -csv -f $SKILL_DIR/scripts/czysc-polskie-faktury.sql
# oczekiwane: 4,4,1,1,3333.50
```

Litery po zmianie kodowania i NIP z zerem wiodącym:

```bash przepis
bash $SKILL_DIR/scripts/polski-eksport.sh
duckdb -csv -c "SELECT \"Nabywca\", \"NIP nabywcy\" FROM read_csv('faktury.csv', encoding='CP1250', delim=';', all_varchar=true) LIMIT 1"
# oczekiwane: Zażółć Sp. z o.o.
# oczekiwane: 0123456789
```

Błędna nazwa kodowania daje czytelny błąd, nie zniekształcone litery:

```bash przepis
bash $SKILL_DIR/scripts/polski-eksport.sh
duckdb -csv -c "SELECT * FROM read_csv('faktury.csv', encoding='windows-1250', delim=';')" 2>&1 || true
# oczekiwane: does not support the encoding
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/polskie-dane.md`
