---
name: csvwdescribe
description: "Tworzy szkic metadanych CSVW (W3C CSV on the Web) dla plików CSV (csvw 4.1): grupa tabel w JSON z kolumnami i typami zgadniętymi z danych (integer, number, string, date), sekcja dialect przy separatorze innym niż przecinek. Sięgaj po ten skill, gdy trzeba opisać zbiór CSV standardowymi metadanymi do publikacji otwartych danych, przygotować wejście dla csvwvalidate, csvw2json, csvw2sqlite, csvw2datasette lub csvw2markdown albo szybko zobaczyć, jakie typy mają kolumny. Schemat z regułami i raportem błędów w formacie Data Package daje frictionless, profil kolumn qsv stats."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0123
  program: csvwdescribe
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvwdescribe

Polecenie pakietu `csvw` 4.1.0 ze środowiska `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`
(pakiet przyszedł tam jako zależność; przy przebudowie środowiska sprawdź, czy polecenie jest).
Wypisuje na stdout grupę tabel CSVW; zapisz ją jako `<plik>.csv-metadata.json` obok danych.

## Kiedy csvwdescribe, a kiedy inny program

- Metadane W3C CSVW do publikacji zbioru i do narzędzi `csvw*`: `csvwdescribe`.
- Schemat z regułami (`required`, `pattern`, zakresy) i raport błędów: `frictionless describe` + `validate`.
- Profil kolumn (min, max, liczba pustych): `qsv stats`, `duckdb` z `SUMMARIZE`.

## Składnia

```bash
csvwdescribe [--delimiter ZNAK] PLIK.csv [PLIK2.csv …] > zbior-metadata.json
```

Kilka plików daje jedną grupę `tables[]`. Typy powstają przez `frictionless describe` uruchomione
w środku — stąd w wyniku pola `dc:conformsTo: data-package` i `dc:replaces` z całym opisem Data
Package jako napisem; nie przeszkadzają narzędziom `csvw*`, ale przed publikacją możesz je usunąć.

## Przepisy

### Szkic metadanych i typy kolumn

```bash przepis
printf 'id,imie,wiek,miasto\n1,Anna,31,Łódź\n2,Jan,25,Kraków\n' > ludzie.csv
csvwdescribe ludzie.csv > ludzie.csv-metadata.json
jq -r '.tables[0].tableSchema.columns[] | "\(.name) \(.datatype)"' ludzie.csv-metadata.json
# oczekiwane: id integer
# oczekiwane: miasto string
```

### Separator średnik: sekcja dialect

```bash przepis
printf 'id;imie\n1;Anna\n' > excel.csv; printf 'id,imie\n1,Anna\n' > ludzie.csv
csvwdescribe --delimiter ';' excel.csv | jq -c '.tables[0].dialect'
csvwdescribe --delimiter ',' ludzie.csv | jq -c '.tables[0].dialect'
# oczekiwane: {"delimiter":";"}
# oczekiwane: null
```

Dla przecinka `dialect` nie powstaje, a `csvw2markdown` bez niej kończy się `AttributeError`.
Dopisz ją sam: `jq '.tables[].dialect = {"delimiter": ",", "header": true}'`.

### Poprawka typu identyfikatora przed walidacją

```bash przepis
printf 'nip,firma\n0123456789,Alfa\n5260001246,Beta\n' > firmy.csv
csvwdescribe firmy.csv | jq '.tables[0].tableSchema.columns[0].datatype = "string" | .tables[0].dialect = {"delimiter": ",", "header": true}' > firmy.csv-metadata.json
csvwvalidate firmy.csv-metadata.json
csvw2json firmy.csv-metadata.json | jq -r '.tables[0].row[0].describes[0].nip'
# oczekiwane: OK
# oczekiwane: 0123456789
```

Szkic zgaduje typy z danych: NIP, PESEL, kody i numery z zerem na początku popraw na `string`,
bo inaczej konwersje zgubią zera wiodące.

### Szkic dwóch powiązanych plików doprowadzony do postaci kompletnej

```bash przepis
printf 'id,nazwa\n1,Alfa\n2,Beta\n' > klienci.csv
printf 'nr,klient,kwota\nZ1,1,120.50\nZ2,2,99.99\n' > zamowienia.csv
csvwdescribe klienci.csv zamowienia.csv > szkic.json
python3 -I "$SKILL_DIR/scripts/popraw-szkic.py" szkic.json zbior-metadata.json --typ zamowienia.csv.kwota=decimal --klucz klienci.csv=id --obcy zamowienia.csv.klient=klienci.csv.id
csvwvalidate zbior-metadata.json
jq -r '.tables[1].tableSchema.foreignKeys[0].reference.resource' zbior-metadata.json
# oczekiwane: zapisano zbior-metadata.json: tabel 2
# oczekiwane: OK
# oczekiwane: klienci.csv
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `csvw2markdown`: `'NoneType' object has no attribute 'asdict'` | brak `dialect` (separator przecinek) | dopisz `dialect` przez `jq` |
| narzędzia nie widzą pliku | `url` w metadanych jest względny wobec pliku JSON | trzymaj metadane obok CSV albo popraw `url` |
| typ `integer` dla identyfikatora | zgadywanie z próbki | `datatype: string` |
| brak reguł (`minimum`, `required`) | szkic opisuje tylko typy | dopisz ograniczenia w `datatype` i `required` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/metadane-do-uzupelnienia.md` | gdy szkic ma trafić do walidacji lub konwersji: braki szkicu, skutki typu `number`, zapisy ograniczeń i kluczy, diagnoza błędów |
| `scripts/popraw-szkic.py` | gdy trzeba jednym poleceniem usunąć pola Data Package, dopisać `dialect`, zmienić typy, ustawić klucz główny, klucze obce i `required` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvwdescribe` · danaco-id-0123 · plik `SKILL.md`
