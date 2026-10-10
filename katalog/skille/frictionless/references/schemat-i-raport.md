---
skill: frictionless
danaco-id: danaco-id-0135
program: frictionless
plik: references/schemat-i-raport.md
temat: "Table Schema w praktyce: typy pól, ograniczenia, dialekt CSV, wybór błędów, walidacja w Pythonie, wydajność"
---

# Schemat, dialekt i raport walidacji

## Kiedy czytać ten plik

Gdy piszesz schemat z regułami dla konkretnego zbioru, przetwarzasz raport walidacji w skrypcie
albo walidujesz duży plik. Podstawowe przepisy są w `SKILL.md`.

## Typy pól i ograniczenia

| Element | Wartości |
|---|---|
| `type` | `string`, `integer`, `number`, `boolean`, `date`, `datetime`, `time`, `year`, `geopoint`, `array`, `object`, `any` |
| `format` daty | wzorzec strftime: `'%d.%m.%Y'` dla `31.12.2026`; bez `format` tylko ISO `2026-12-31` |
| liczby polskie | `decimalChar: ','`, `groupChar: ' '` (odstęp tysięcy) |
| `constraints` | `required`, `unique`, `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, `enum` |
| klucz | `primaryKey: [id]`, `foreignKeys` do innego zasobu pakietu |
| braki | `missingValues: ['', 'brak', '-']` na poziomie schematu |

`pattern` dopasowuje całą komórkę (bez `^` i `$`). Identyfikatory z zerem wiodącym (NIP, PESEL,
kody) zawsze jako `string` z `pattern`, np. `'\d{11}'` dla PESEL.

## Dialekt CSV

W zasobie: `dialect: {csv: {delimiter: ';'}}`. W wierszu poleceń bez pliku zasobu:
`frictionless validate plik.csv --dialect '{"delimiter": ";"}'`. Kodowanie inne niż UTF-8:
`--encoding cp1250` albo `encoding: cp1250` w zasobie — bez konwersji pliku.

## Wybór błędów i limity

| Opcja | Działanie (sprawdzone 10.10.2026) |
|---|---|
| `--pick-errors constraint-error` | tylko wskazane typy błędów |
| `--skip-errors primary-key,unique-error` | pomija wskazane typy |
| `--limit-errors N` | przerywa po N błędach |
| `--limit-rows N` | sprawdza N pierwszych wierszy |
| `--schema PLIK` | schemat z osobnego pliku (`describe --type schema`) |

Typy błędów w raporcie: `type-error` (wartość nie pasuje do typu lub formatu), `constraint-error`,
`unique-error`, `primary-key`, `missing-cell`, `extra-cell`, `blank-row`, `duplicate-label`,
`blank-label`.

## Raport w JSON

`validate --json` zwraca `valid` i `tasks[].errors[]` z polami `type`, `rowNumber`, `fieldName`,
`fieldNumber`, `cell`, `note`, `message`; `tasks[].stats` ma `rows`, `fields`, `bytes`, `md5`,
`sha256`. Raport dla klienta: `scripts/bledy.py` albo własna obróbka `jq`.

## Walidacja w Pythonie

```python
# /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
from frictionless import validate
raport = validate("zasob.yaml")
print(raport.valid, raport.flatten(["rowNumber", "fieldName", "type"]))
```

Wynik na `assets/ludzie.yaml` i pliku z przepisu: `False` i pięć trójek (wiersz, pole, typ).

## Wydajność

Plik 200 000 wierszy × 2 kolumny bez schematu: około 1,2 s. Walidacja jest w Pythonie, więc na
plikach liczonych w milionach wierszy sprawdź reguły próbką (`--limit-rows`), a pełne zliczenia
naruszeń zapytaniem `duckdb` (`SELECT count(*) FROM 'plik.csv' WHERE wiek < 0`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `frictionless` · danaco-id-0135 · plik `references/schemat-i-raport.md`
