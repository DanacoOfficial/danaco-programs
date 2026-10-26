---
skill: csvw2json
danaco-id: danaco-id-0120
program: csvw2json
plik: references/ksztalt-wyniku.md
temat: "Kształt wyniku csvw2json, mapowanie typów i wartości pustych, zachowanie przy błędach oraz gotowe wzorce jq"
---

# Kształt wyniku csvw2json

## Kiedy czytać ten plik

Czytaj go, gdy wynik `csvw2json` ma zasilić inny program (API, baza, raport), gdy typy lub brakujące
wartości w JSON wyglądają inaczej, niż zakładano, albo gdy trzeba przekształcić dokument w płaską listę
rekordów. Zapisy sprawdzono na serwerze (csvw 4.1.0).

## Struktura dokumentu

Dokument ma jeden klucz najwyższego poziomu, `tables`. Każda tabela ma `url` i `row`, a każdy element
`row` ma `url` (`klienci.csv#row=2`), `rownum` (numer wiersza danych od 1) i `describes` — listę z jednym
obiektem, w którym kluczami są nazwy kolumn. Wynik jest wcięty czterema spacjami, a znaki spoza ASCII
są zapisane jako `\uXXXX` (np. `Łódź` jako `\u0141\u00f3d\u017a`); odczyt parserem JSON przywraca litery.

Gdy metadane podano ze ścieżką bezwzględną, `url` tabel w wyniku jest ścieżką bezwzględną pliku CSV.
Gdy uruchomiono polecenie w katalogu z metadanymi, `url` pozostaje względny.

## Typy i wartości puste

| Metadane | Wartość w CSV | W JSON |
|---|---|---|
| `integer` | `1` | `1` |
| `decimal` albo `number` | `20`, `120.50` | `20.0`, `120.5` (liczba zmiennoprzecinkowa) |
| `boolean` | `true`, `false` | `true`, `false` |
| `string`, `date` | `2026-01-05` | napis `"2026-01-05"` |
| kolumna z `"separator": ";"` | `a;b` | lista `["a", "b"]`; jedna wartość daje listę jednoelementową |
| pusta komórka | puste | klucz pomijany w obiekcie |
| wartość z listy `"null"` w metadanych | `brak` | klucz pomijany |
| wartość niezgodna z typem | `abc` w kolumnie `integer` | napis `"abc"` zostaje w wyniku, a na stderr pojawia się `UserWarning: Invalid column value: abc …` |

Kod wyjścia dla niezgodnych wartości to 0, więc sam kod nie wykrywa błędnych danych; walidację robi
`csvwvalidate`. Brak pliku metadanych albo CSV kończy się śladem stosu i kodem 1. Kolumna bez opisu w
metadanych (sam plik CSV bez pliku `.csv-metadata.json`) dostaje nazwę `_col.N`; plik z separatorem
średnika bez metadanych daje jedną kolumnę `_col.1` z całym wierszem (`"1;2"`).

## Wzorce jq

| Cel | Polecenie |
|---|---|
| jeden rekord na wiersz z nazwą tabeli | `bash "$SKILL_DIR/scripts/rekordy-jsonl.sh" metadane.json` |
| lista rekordów jednej tabeli | `csvw2json m.json 2>/dev/null \| jq '[.tables[1].row[].describes[0]]'` |
| suma kolumny | `csvw2json m.json 2>/dev/null \| jq '[.tables[1].row[].describes[0].kwota] \| add'` |
| polskie litery czytelnie | `csvw2json m.json \| jq .` |

Ostrzeżenia idą na stderr, więc przekierowanie `2>/dev/null` zostawia czysty JSON; nie ukrywaj ich
jednak w raporcie, jeśli dane nie były wcześniej walidowane.

## Decyzje wyboru

- Zbiór ma metadane CSVW, a odbiorca potrzebuje typów: `csvw2json`.
- Odbiorca potrzebuje płaskich rekordów bez struktury CSVW: `rekordy-jsonl.sh` albo `mlr --icsv --ojson cat`.
- Dane mają trafić do bazy z kluczami: `csvw2sqlite`, nie JSON.
- Zbiór nie był sprawdzany: najpierw `csvwvalidate`, bo konwersja przepuszcza złe wartości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2json` · danaco-id-0120 · plik `references/ksztalt-wyniku.md`
