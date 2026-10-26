---
skill: csvwdescribe
danaco-id: danaco-id-0123
program: csvwdescribe
plik: references/metadane-do-uzupelnienia.md
temat: "Co szkic z csvwdescribe zawiera, a czego brakuje: typy, ograniczenia, klucze, dialect; sposób uzupełnienia i skutki w narzędziach csvw"
---

# Metadane CSVW po szkicu: co uzupełnić przed użyciem

## Kiedy czytać ten plik

Czytaj go, gdy szkic z `csvwdescribe` ma trafić do `csvwvalidate`, `csvw2sqlite`, `csvw2json`,
`csvw2markdown` albo `csvw2datasette`, gdy trzeba dopisać ograniczenia i klucze albo gdy konwersja daje
inny typ, niż zakładał zlecający. Wszystkie zapisy poniżej sprawdzono na serwerze (csvw 4.1.0).

## Co zawiera szkic

Dla dwóch plików CSV (`klienci.csv`, `zamowienia.csv`) szkic ma trzy klucze najwyższego poziomu:
`@context`, `dc:replaces` (opis Data Package jako napis) i `tables`. Przy jednym pliku dochodzi
`dc:conformsTo: data-package`. Każda tabela ma `url` i `tableSchema.columns` z polami `name` i `datatype`.
W sprawdzonych danych szkic przypisał typy `integer`, `number`, `string` i `date`; kwota `120.50`
dostała typ `number`, a nie `decimal`. Nie powstają: `dialect` dla przecinka, `primaryKey`, `foreignKeys`,
`required`, ograniczenia (`minimum`, `maximum`, `format`, `minLength`, `maxLength`) ani opisy kolumn.

Plik CSV, który nie istnieje, kończy polecenie błędem `CalledProcessError`: ostatni wiersz pokazuje
wywołane `frictionless describe --json --format csv <plik>` i kod wyjścia 1 (przyczynę trzeba odczytać
z nazwy pliku w poleceniu).

## Skutki typu `number` w dalszym łańcuchu

| Narzędzie | `number` | `decimal` |
|---|---|---|
| `csvw2sqlite` | kolumna `TEXT`, wartość zapisana jako `7.0` | kolumna `REAL` |
| `csvw2json` | liczba zmiennoprzecinkowa (`5` → `5.0`) | liczba zmiennoprzecinkowa (`20` → `20.0`) |

Kwoty, które mają być sumowane w SQL, popraw więc na `decimal`. Typy `double`, `datetime`, `anyURI`
i `gYear` `csvw2sqlite` zapisuje jako `TEXT`; `date` jako `TEXT` w postaci `2026-01-02T00:00:00`,
`boolean` jako `INTEGER` (`1`), `integer` jako `INTEGER`.

## Co dopisać ręcznie

| Potrzeba | Zapis w metadanych | Sprawdzone zachowanie |
|---|---|---|
| zakres liczby | `"datatype": {"base": "decimal", "minimum": "0", "maximum": "1000"}` | `csvwvalidate`: `value must be <= 1000`, kod 1 |
| wzorzec napisu | `"datatype": {"base": "string", "format": "^[A-Z]{2}[0-9]{3}$"}` | wartość `ab123` odrzucona |
| długość napisu | `"minLength": 2, "maxLength": 5` | `a` i `abcdef` odrzucone |
| format daty | `"datatype": {"base": "date", "format": "yyyy-MM-dd"}` | `02.01.2026` i `2026-13-45` odrzucone |
| pole wymagane | `"required": true` | pusta komórka: `required column value is missing`, kod 1 |
| wartość pusta | `"null": ["", "brak"]` | komórka `brak` jest pomijana w `csvw2json` |
| lista w komórce | `"separator": ";"` | `a;b` daje w JSON listę `["a", "b"]` |
| klucz główny | `"primaryKey": "id"` w `tableSchema` | powtórzenie: kod 2 |
| klucz obcy | `"foreignKeys": [{"columnReference": "klient", "reference": {"resource": "klienci.csv", "columnReference": "id"}}]` | brak klienta: kod 2 |

Tabela wskazywana kluczem obcym musi mieć `primaryKey`. Bez niego `csvw2sqlite` kończy się błędem
`foreign key mismatch - "zamowienia.csv" referencing "klienci.csv"`.

## Procedura

1. `csvwdescribe plik1.csv plik2.csv > szkic.json`.
2. `python3 -I "$SKILL_DIR/scripts/popraw-szkic.py" szkic.json zbior-metadata.json --typ zamowienia.csv.kwota=decimal --klucz klienci.csv=id --klucz zamowienia.csv=nr --obcy zamowienia.csv.klient=klienci.csv.id --tytul "Sklep" --opis "Klienci i zamówienia"`.
   Skrypt usuwa `dc:conformsTo` i `dc:replaces`, dopisuje `dialect` tabelom bez niego i zmienia typy,
   klucze i pola `required` według opcji.
3. Ograniczenia z tabeli wyżej (`minimum`, `format`, `minLength`) dopisz przez `jq` albo w edytorze.
4. `csvwvalidate -v zbior-metadata.json`, potem właściwa konwersja.

## Diagnoza

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FAIL` bez numeru wiersza przy złej wartości | komunikat o wartości zawiera wartość i opis typu, ale nie wiersz | wyszukaj wartość w pliku CSV; numer wiersza podają tylko błędy kluczy (`zamowienia.csv:2 Key 7 not found …`) |
| `foreign key mismatch` | brak `primaryKey` w tabeli docelowej | dopisz `primaryKey` |
| kwoty jako tekst w SQLite | typ `number` | zmień na `decimal` |
| `FileNotFoundError: 'klienci.csv'` | `url` względny wobec katalogu roboczego | uruchamiaj z katalogu z plikami CSV |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvwdescribe` · danaco-id-0123 · plik `references/metadane-do-uzupelnienia.md`
