---
name: dane-tabelaryczne
description: "Przyjmowanie, sprawdzanie i opisywanie plików tabelarycznych (CSV, TSV, XLSX, JSON) na serwerze Danaco: rozpoznanie kodowania polskich plików (chardetect + iconv), opis i walidacja według schematu z regułami (frictionless: typy, wymagane pola, zakresy, wzorce, unikalność, klucz główny, raport JSON), przekształcenia wyrażeniami (petl: filtr, złączenie, agregacja, konwersja typów), wydruk tabel w Markdown/HTML/LaTeX (tabulate) oraz standard W3C CSV on the Web (csvwdescribe, csvwvalidate, csvw2json, csvw2sqlite, csvw2datasette, csvw2markdown) i zamiana CSV na RDF (csv2rdf). Użyj, gdy pada „sprawdź ten plik CSV od klienta”, „krzaki zamiast polskich liter”, „zwaliduj dane według reguł”, „opisz zbiór danych”, „zrób tabelę w Markdown”, „metadane CSVW”, „CSV do SQLite”, „CSV na RDF”. Szybkie zapytania SQL i duże pliki: duckdb, qsv, mlr (osobne skille)."
license: frictionless — MIT; petl — MIT; tabulate — MIT; chardet — LGPL-2.1; csvw — Apache-2.0; rdflib (csv2rdf) — BSD-3-Clause. Użycie komercyjne dozwolone.
---

# Dane tabelaryczne — kodowanie, schemat, walidacja, przekształcenia, CSVW

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Ten skill obejmuje jeden typowy łańcuch pracy z plikiem tabelarycznym od klienta albo z urzędu:
**rozpoznaj kodowanie → opisz → spisz reguły → zwaliduj → popraw/przekształć → oddaj w formacie
docelowym**. Polecenia (wszystkie w PATH, pochodzą ze środowiska `dzwiek/glos`, w którym biblioteki
przyszły jako zależności — działają niezależnie od przeznaczenia środowiska):

| Polecenie | Wersja | Do czego |
|---|---|---|
| `chardetect` | chardet 7.6 | rozpoznanie kodowania pliku (UTF-8, Windows-1250, ISO-8859-2…) z pewnością |
| `frictionless` | 5.19 | `describe` (schemat), `validate` (reguły), `extract`, `convert`, `list`, `query`, `index`, `explore` |
| `petl` | 1.7 | jednowierszowe przekształcenia tabel wyrażeniem Pythona |
| `tabulate` | 0.10 | wydruk tabeli: Markdown (`pipe`), `grid`, `html`, `latex`, `rst`, `mediawiki`, `tsv` |
| `csvwdescribe` | csvw 4.1 | szkic metadanych CSVW (W3C) z pliku CSV |
| `csvwvalidate` | csvw 4.1 | walidacja CSV względem metadanych CSVW (`OK`/`FAIL`) |
| `csvw2json`, `csvw2sqlite`, `csvw2datasette`, `csvw2markdown` | csvw 4.1 | konwersje według metadanych CSVW |
| `csv2rdf` | rdflib 7.6 | CSV na trójki RDF (N-Triples) |

Kiedy NIE — i czym:

| Sytuacja | Czym | Dlaczego |
|---|---|---|
| Zapytania SQL, agregaty, złączenia na dużych plikach (setki MB+) | `duckdb` | wielokrotnie szybciej, mało pamięci |
| Szybkie statystyki, wycinki, sortowanie CSV w potoku | `qsv`, `mlr` | narzędzia strumieniowe |
| Arkusze XLSX z formatowaniem, formuły | skill `python-biuro` (openpyxl), `soffice` | frictionless czyta dane, nie formatowanie |
| Analiza i wykresy | `python-analiza`, `marimo` | pandas/polars, notatniki |
| Publikacja tabeli jako strony do przeglądania | `datasette` | gotowa przeglądarka WWW |
| Dalsza praca na RDF | skill `rdflib` | `rdfpipe`, `sparqlquery` |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenia | `/danaco-nexus/danaco-programs/bin/<nazwa>` (dowiązania) → `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/` |
| Python z bibliotekami (frictionless, petl, tabulate, chardet, csvw, rdflib, networkx) | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` |
| `iconv` (zmiana kodowania) | system (`/usr/bin/iconv`) |
| `sqlite3`, `duckdb`, `datasette` | w PATH (osobne skille) |

## 3. Pliki tymczasowe i cache

Programy zapisują tylko to, co wskażesz. Pracuj w katalogu projektu albo w `$TMPDIR`
(`/danaco-nexus/danaco-cache/konta/<konto>/tmp`). Nigdy nie nadpisuj pliku klienta — wyniki do nowych plików
(`*-utf8.csv`, `*-poprawione.csv`).

## 4. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Kodowanie pliku: „krzaki” zamiast polskich liter

```bash
chardetect plik.csv                 # plik.csv: Windows-1250 with confidence 0.1747…
chardetect --minimal plik.csv       # Windows-1250
iconv -f WINDOWS-1250 -t UTF-8 plik.csv > plik-utf8.csv
head -3 plik-utf8.csv               # obejrzyj: Żółć;Łódź — litery muszą być poprawne
```

Pewność `chardetect` dla polskich plików bywa niska (0,17–0,2) mimo trafnej odpowiedzi; na kilku
słowach potrafi się pomylić (np. `cp1258` z pewnością 0,04). Zasada: wynik `chardetect` traktuj jako
podpowiedź, rozstrzyga **próbne odczytanie** i obejrzenie liter `ąćęłńóśźż`. Typowe źródła w Polsce:
eksporty z Excela pod Windows → `WINDOWS-1250`; stare systemy → `ISO-8859-2`; programy księgowe
w DOS → `CP852`. Opcje: `-i lista` zawęża kandydatów (`-i windows-1250,iso-8859-2,utf-8`), `-l`
dopisuje rozpoznany język. Przy `iconv: illegal input sequence` plik jest w innym kodowaniu, niż
zakładasz (albo mieszany) — `iconv -c` gubi znaki, używaj tylko świadomie.

Sprawdzone: `frictionless describe` sam rozpoznał plik testowy jako `cp1250` — przy walidacji
możesz podać `--encoding cp1250` zamiast konwertować.

### Przepis 2. Opis pliku: jakie kolumny, jakie typy

```bash
frictionless describe ludzie.csv --yaml > zasob.yaml
```

Wynik (fragment): `name: ludzie`, `encoding: utf-8`, `schema.fields`: `id integer`, `imie string`,
`wiek integer`, `email string`. `--stats` dopisuje liczbę wierszy, bajtów i sumę kontrolną. Opis to
punkt wyjścia do schematu z regułami (przepis 3) — typy zgadywane z próbki mogą być za wąskie
(np. kody pocztowe `30-001` rozpoznane jako tekst — dobrze; numery NIP bez kresek jako liczby — źle,
gubią zera wiodące; popraw na `string`).

### Przepis 3. Schemat z regułami i walidacja (najważniejszy przepis)

Plik `zasob.yaml`:

```yaml
name: ludzie
path: ludzie.csv
schema:
  fields:
    - {name: id, type: integer, constraints: {required: true, unique: true}}
    - {name: imie, type: string, constraints: {required: true}}
    - {name: wiek, type: integer, constraints: {required: true, minimum: 0, maximum: 130}}
    - {name: email, type: string, constraints: {pattern: '[^@]+@[^@]+\.[a-z]{2,}'}}
  primaryKey: [id]
```

```bash
frictionless validate zasob.yaml          # tabela błędów, kod wyjścia 1 przy błędach
frictionless validate zasob.yaml --json > raport.json
```

Na pliku testowym (4 wiersze) frictionless znalazł 5 błędów: `constraint-error` wiek −5 (wiersz 3),
`constraint-error` e-mail `jan@x` (wiersz 3), `constraint-error` pusty wymagany wiek (wiersz 4),
`unique-error` i `primary-key` powtórzone `id` (wiersz 5). Kod wyjścia: 1.

Raport do dalszej obróbki:

```bash
frictionless validate zasob.yaml --json 2>/dev/null | python3 -c "
import json,sys; d=json.load(sys.stdin); t=d['tasks'][0]
print('poprawny:', d['valid'])
for e in t['errors']: print(e['type'], 'wiersz', e.get('rowNumber'), 'pole', e.get('fieldName'), '-', e.get('note',''))"
```

Bez schematu `validate` sprawdza tylko strukturę (nagłówek, puste i zdublowane kolumny, długość
wierszy) — plik z wiekiem −5 jest wtedy `VALID`. Ograniczenia dostępne w `constraints`: `required`,
`unique`, `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, `enum`. Typy pól: `string`,
`integer`, `number`, `boolean`, `date`, `datetime`, `time`, `year`, `geopoint`, `array`, `object`;
format daty: `{type: date, format: '%d.%m.%Y'}` dla polskiego zapisu `31.12.2026`.

Polskie liczby z przecinkiem dziesiętnym (`12,50`): `{name: kwota, type: number, decimalChar: ',',
groupChar: ' '}`. Plik z separatorem `;` (Excel PL): w zasobie `dialect: {csv: {delimiter: ';'}}`.

### Przepis 3a. Polskie formaty: średnik, data `dd.mm.rrrr`, przecinek dziesiętny, NIP

Plik z Excela PL (`faktury.csv`, separator `;`):

```text
nip;data;kwota;miasto
0123456789;31.12.2026;1 234,50;Łódź
5260001246;01.13.2026;12,5;Kraków
7770003344;15.01.2026;abc;Gdańsk
```

Zasób `faktury.yaml`:

```yaml
name: faktury
path: faktury.csv
dialect: {csv: {delimiter: ';'}}
schema:
  fields:
    - {name: nip, type: string, constraints: {required: true, pattern: '\d{10}'}}
    - {name: data, type: date, format: '%d.%m.%Y'}
    - {name: kwota, type: number, decimalChar: ',', groupChar: ' '}
    - {name: miasto, type: string}
```

Wynik `frictionless validate faktury.yaml --json` (sprawdzone): `valid: false`, 3 wiersze, dwa
błędy — `type-error` wiersz 3 pole `data` (`01.13.2026`, nie ma 13. miesiąca) i `type-error`
wiersz 4 pole `kwota` (`abc`). Kwota `1 234,50` z odstępem tysięcy przeszła poprawnie, a NIP
z zerem na początku został napisem. Uwaga: `frictionless extract … --json` oddaje komórki w postaci
**oryginalnej** (`"1 234,50"`, `"31.12.2026"`, błędne jako `null`) — do zamiany na format ISO użyj
petl (przepis 5a) albo zapytania `duckdb`.

### Przepis 5a. Normalizacja polskich formatów do ISO (petl)

```bash
petl "tocsv(convert(convert(fromcsv('faktury.csv', delimiter=';'),
  'kwota', lambda v: v.replace(' ','').replace(',','.')),
  'data', lambda v: '-'.join(reversed(v.split('.')))), 'faktury-iso.csv')"
# nip,data,kwota,miasto
# 0123456789,2026-12-31,1234.50,Łódź
# 5260001246,2026-13-01,12.5,Kraków      ← błędna data przeszła jako tekst!
# 7770003344,2026-01-15,abc,Gdańsk
```

Pułapka (sprawdzona): `frictionless validate faktury-iso.csv` BEZ schematu zwraca `VALID` — typy
zgadnięte z próbki to `string`, więc `2026-13-01` i `abc` nie są błędami. Po każdej normalizacji
waliduj ponownie **ze schematem** (ISO: `{type: date}` bez `format`, `{type: number}` bez
`decimalChar`). Kolejność dobrej praktyki: walidacja w formacie źródłowym → raport do klienta →
normalizacja tylko poprawnych wierszy → ponowna walidacja.

### Przepis 4. Wyciąganie i konwersja formatów

```bash
frictionless extract ludzie.csv                         # podgląd wierszy (tabela terminalowa)
frictionless extract ludzie.csv --json > ludzie.json    # do skryptów
frictionless convert ludzie.csv --to-path ludzie.xlsx   # także .json, .ndjson, .parquet (jeśli dostępne)
```

Komunikat sukcesu jest w programie z literówką: „Succesefully converted to …” — nie traktuj go jako
błędu. Tabele terminalowe frictionless (biblioteka rich) **ukrywają fragmenty w nawiasach
kwadratowych** — wzorzec `[^@]+@[^@]+\.[a-z]{2,}` wyświetla się jako `[^@]+@[^@]+\.{2,}`. To tylko
wyświetlanie; prawdziwą wartość widać w `--json`.

### Przepis 4a. Arkusze XLSX — najpierw do CSV

W tym środowisku nie ma `openpyxl`, więc frictionless i petl **nie czytają ani nie zapisują XLSX**
(sprawdzone: `frictionless convert l2.csv --to-path l2.xlsx` → `[error] Please install
"frictionless[excel]"`, `petl "fromxlsx(…)"` → `ModuleNotFoundError: openpyxl`). Obejście:

```bash
# XLSX → CSV (każdy arkusz osobno), potem przepisy 1–3 na CSV
python-biuro -c "import pandas as p; [d.to_csv(f'{n}.csv', index=False) for n, d in p.read_excel('klient.xlsx', sheet_name=None).items()]"
soffice --headless --convert-to csv:"Text - txt - csv (StarCalc)":44,34,76 klient.xlsx   # tylko 1. arkusz, UTF-8 (76)
duckdb -c "INSTALL excel; LOAD excel; COPY (FROM read_xlsx('klient.xlsx')) TO 'klient.csv'"   # gdy rozszerzenie dostępne offline
# CSV → XLSX dla klienta
python-biuro -c "import pandas as p; p.read_csv('wynik.csv').to_excel('wynik.xlsx', index=False)"
```

Sprawdzone: `python-biuro` (pandas + openpyxl) zapisuje i czyta XLSX. Formatowanie, scalone komórki
i formuły — skill `python-biuro`.

### Przepis 5. Przekształcenia petl w jednym wierszu

`petl "WYRAŻENIE"` wykonuje wyrażenie Pythona z zaimportowanymi funkcjami petl. Wartości z CSV są
tekstami — liczby trzeba konwertować.

```bash
petl "look(fromcsv('ludzie.csv'))"                                   # podgląd (wartości w apostrofach)
petl "look(cut(fromcsv('ludzie.csv'), 'imie', 'wiek'))"              # wybór kolumn
petl "look(join(fromcsv('ludzie.csv'), fromcsv('dzialy.csv'), key='id'))"   # złączenie wewnętrzne
petl "tocsv(selectgt(convert(fromcsv('ludzie.csv'),'wiek',lambda v: int(v) if v else -1),'wiek',30),'starsi.csv')"
petl "look(aggregate(fromcsv('ludzie.csv'), key=None, aggregation=len))"   # liczba wierszy: 4
```

Sprawdzone: złączenie `ludzie.csv` (id 1–3) z `dzialy.csv` (id 1, 2, 4) zwraca 2 wiersze (1–IT,
2–HR); `selectgt … 30` zapisuje Annę (31) i Olę (40). Inne przydatne: `sort`, `distinct`,
`leftjoin`, `rename`, `addfield`, `fromxlsx`/`toxlsx`, `fromjson`/`tojson`, `cat` (sklejanie plików
o różnych kolumnach). Ostrzeżenie: `petl` wykonuje wyrażenie przez `eval` — nigdy nie wklejaj tekstu
od użytkownika ani z pliku bez sprawdzenia.

### Przepis 6. Tabela do raportu (Markdown, HTML, LaTeX)

```bash
tabulate -s , -1 -f pipe ludzie.csv          # Markdown; -1 = pierwszy wiersz to nagłówek
tabulate -s , -1 -f html ludzie.csv > t.html
tabulate -s , -1 -f latex_booktabs ludzie.csv
tabulate -s ';' -1 -f grid plik-excel.csv    # separator średnik
```

Domyślnym separatorem jest biały znak — bez `-s ,` cały wiersz CSV trafia do jednej kolumny. Liczby
wyrównuje do prawej. `--float FORMAT` (np. `.2f`) ustala liczbę miejsc po przecinku; `-o plik`
zapisuje wynik.

### Przepis 7. Metadane CSVW (standard W3C)

CSVW opisuje tabele w pliku JSON obok CSV — trwały, standardowy opis zbioru (dane publiczne, otwarte
dane urzędów). Plik `grupa.json`:

```json
{"@context":"http://www.w3.org/ns/csvw","tables":[{"url":"l2.csv","dc:title":"Ludzie",
 "dialect":{"delimiter":",","header":true},
 "tableSchema":{"columns":[{"name":"id","datatype":"integer"},{"name":"imie","datatype":"string"},
  {"name":"wiek","datatype":{"base":"integer","minimum":0}}],"primaryKey":"id"}}]}
```

```bash
csvwdescribe l2.csv > l2.csv-metadata.json     # szkic (typy rozpoznane) — uprość przed użyciem
csvwvalidate grupa.json                        # OK (kod 0) / FAIL (kod 1); -v szczegóły
csvw2json grupa.json > l2.json                 # tables → row → describes, liczby jako liczby
csvw2sqlite grupa.json l2.sqlite               # tabela nazywa się jak plik: "l2.csv"
sqlite3 l2.sqlite 'select count(*) from "l2.csv"'   # 3
mkdir -p ds && csvw2datasette -o ds grupa.json      # ds/datasette.db + ds/datasette-metadata.json
csvw2markdown grupa.json > README.md            # opis zbioru: tabele, kolumny, typy, klucz główny
```

Sprawdzone: wiek `-5` przy `"minimum": 0` → `FAIL`. Adresy plików w metadanych są względne wobec
pliku JSON — uruchamiaj polecenia w katalogu danych.

### Przepis 8. CSV na RDF (`csv2rdf`)

```bash
csv2rdf -b http://przyklad.pl/osoba/ -p http://przyklad.pl/wl/ -c http://przyklad.pl/Osoba -o l2.nt l2.csv
# "Took 0.00 seconds."; 3 wiersze × (3 kolumny + typ) = 12 trójek
rdfpipe -i nt -o turtle --ns=ex=http://przyklad.pl/ l2.nt   # podgląd w Turtle (skill rdflib)
```

Wiersze dostają adresy `BAZA + numer` od **0**. Opcje: `-c KLASA` (podawaj pełny IRI — `-c Osoba`
daje względne, bezużyteczne `<Osoba>`), `-l KOLUMNY` (etykiety rdfs:label), `-s N` (pomiń N wierszy),
`-d ZNAK` (separator), `-o PLIK`. Pułapki tej wersji: długie opcje `--colN` kończą się
`GetoptError: option --col2 not recognized`, a `-D 'int()'` nie nadaje typu — wszystkie wartości są
napisami (`"31"`). Typy nadaj później zapytaniem
`CONSTRUCT { ?s ex:wiek ?w2 } WHERE { ?s wl:wiek ?w BIND(xsd:integer(?w) AS ?w2) }` (skill `rdflib`)
albo użyj CSVW (`csvw2json`), który typy respektuje. Opcja `-i` (własny identyfikator) kończy się
`TypeError` — zostaw numerację automatyczną.

### Przepis 9. Pełny przyjazd pliku od klienta (łańcuch)

```bash
cd projekt/dane
chardetect --minimal wejscie.csv                         # 1. kodowanie
iconv -f WINDOWS-1250 -t UTF-8 wejscie.csv > dane.csv    # 2. do UTF-8 (jeśli trzeba)
frictionless describe dane.csv --yaml > zasob.yaml       # 3. szkic schematu
#    4. dopisz w zasob.yaml reguły (required, unique, minimum, pattern, format dat, decimalChar)
frictionless validate zasob.yaml --json > raport.json || echo "są błędy"   # 5. walidacja
#    6. błędy pokaż klientowi (przepis 3: lista wiersz/pole/opis) albo popraw petl-em
duckdb -c "COPY (SELECT * FROM read_csv_auto('dane.csv')) TO 'dane.parquet'"  # 7. format docelowy
tabulate -s , -1 -f pipe <(head -20 dane.csv) > podglad.md                  # 8. podgląd do raportu
```

Do raportu dla klienta: liczba wierszy, kodowanie wejścia, lista błędów z numerami wierszy, decyzje
(co poprawiono automatycznie, co wymaga jego decyzji).

### Przepis 10. Python: walidacja w skrypcie

```python
# /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python skrypt.py
from frictionless import Resource, validate
raport = validate("zasob.yaml")
print(raport.valid)
for blad in raport.flatten(["rowNumber", "fieldName", "type", "note"]):
    print(blad)
```

## 5. Integracja z innymi programami serwera

- `duckdb` — SQL na CSV/Parquet/JSON po walidacji; `qsv`, `mlr` — szybkie operacje strumieniowe.
- `sqlite3`, `datasette` — baza i przeglądarka WWW po `csvw2sqlite`/`csvw2datasette`.
- `rdfpipe`, `sparqlquery` — dalsza praca na wyniku `csv2rdf` (skill `rdflib`).
- `python-biuro` — arkusze z formatowaniem; `soffice --convert-to csv` — stare `.xls`.
- `iconv`, `file -i` — kodowanie; `uchardet` nie jest potrzebny, wystarcza `chardetect`.

## 6. Wydajność

- frictionless waliduje w Pythonie: dziesiątki tysięcy wierszy w kilka sekund, miliony — minuty.
  Dla bardzo dużych plików: najpierw próbka (`head -100000`), reguły sprawdź na całości w `duckdb`
  zapytaniami (`SELECT count(*) WHERE wiek < 0`).
- `petl` jest leniwy (strumieniowy) — `tocsv` przetwarza plik bez ładowania go w całości; `look`
  czyta tylko początek.
- `chardetect` czyta cały plik — przy wielogigabajtowych podaj próbkę (`head -c 1000000 plik | chardetect`).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Krzaki `Å¼`, `�` zamiast `ż` | plik w Windows-1250/ISO-8859-2 czytany jako UTF-8 | przepis 1 (`iconv`) albo `--encoding cp1250` |
| `VALID` mimo oczywiście złych wartości | brak schematu z `constraints` | przepis 3 |
| Wzorzec w tabeli błędów „bez nawiasów” | biblioteka rich ukrywa `[…]` w terminalu | `--json` |
| Cały wiersz w jednej kolumnie w `tabulate` | domyślny separator to biały znak | `-s ,` lub `-s ';'` |
| `NIP` 0123456789 zmienia się w 123456789 | typ `integer` zgadnięty dla identyfikatora | `type: string` w schemacie |
| `12,50` odrzucone jako liczba | przecinek dziesiętny | `decimalChar: ','` |
| `csvw2markdown`: `AttributeError … 'asdict'` | brak sekcji `dialect` w metadanych | dodaj `"dialect": {"delimiter": ",", "header": true}`; tylko opis grupy (`tables`) |
| `csv2rdf`: `GetoptError: option --col2 not recognized` | usterka wersji | konwersja typów po fakcie (przepis 8) |
| `csv2rdf -c Osoba` daje `<Osoba>` | klasa jako nazwa względna | pełny IRI w `-c` |
| `sqlite3: no such table: l2` | csvw2sqlite nazywa tabelę jak plik | `select * from "l2.csv"` |
| `[error] Please install "frictionless[excel]"` | brak `openpyxl` w środowisku | XLSX → CSV przez `python-biuro` (przepis 4a) |
| Po normalizacji plik nagle `VALID`, choć ma błędne daty | walidacja bez schematu zgaduje `string` | waliduj ponownie ze schematem ISO (przepis 5a) |
| `extract --json` zwraca `"1 234,50"` zamiast liczby | extract oddaje komórki źródłowe | normalizacja petl/duckdb, nie extract |
| `comm`/`join`: „not in sorted order” | sortowanie w polskiej lokalizacji | `LC_ALL=C sort` przed `comm` i `join` |

## 8. Checklista

- [ ] Kodowanie potwierdzone obejrzeniem polskich liter, plik roboczy w UTF-8.
- [ ] Schemat z regułami (`required`, `unique`, zakresy, wzorce, format dat, `decimalChar`).
- [ ] Identyfikatory (NIP, PESEL, kody) jako `string`.
- [ ] Walidacja z `--json`, raport błędów z numerami wierszy.
- [ ] Oryginał nietknięty, wyniki w nowych plikach.
- [ ] Format docelowy sprawdzony (liczba wierszy przed i po).
- [ ] Raport dla klienta: kodowanie wejścia, liczba wierszy, błędy z numerami wierszy i pól, wykonane poprawki.

## 9. Ścieżka nauki

1. Przepis 1 (kodowanie) i 2 (opis).
2. Przepis 3 (schemat z regułami) — to on daje wartość klientowi.
3. Przepisy 5–6 (petl, tabulate) do poprawek i raportów.
4. Przepisy 7–8 (CSVW, RDF) przy otwartych danych i publikacji zbiorów.
5. Przepis 9 jako stała procedura przyjęcia danych.

## 10. Licencja

frictionless, petl, tabulate — MIT; chardet — LGPL-2.1; csvw — Apache-2.0; rdflib — BSD-3-Clause.
Dane klienta podlegają jego umowie i RODO — nie wysyłaj ich do usług zewnętrznych, pracuj lokalnie.
