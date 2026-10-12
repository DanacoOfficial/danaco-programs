---
skill: petl
danaco-id: danaco-id-0161
program: petl
plik: references/przeksztalcenia.md
temat: "Przekształcenia tabel petl: czyszczenie, duplikaty, kolumny, agregacja, pivot, błędy konwersji, odczyt i zapis formatów"
---

# Przekształcenia tabel

## Kiedy czytać ten plik

Gdy przepisy z `SKILL.md` (konwersja, filtr, złączenie, agregacja) nie wystarczają: usuwasz duplikaty,
rozdzielasz kolumny, przestawiasz tabelę, albo konwersja po cichu gubi dane.

Wszystkie wyrażenia uruchomiono poleceniem `petl "…"` na pliku `s.csv` (separator `;`, kolumny
`id, klient, produkt, kwota, data`; wiersz o `id` 2 występuje dwa razy). Polecenie przyjmuje **jedno wyrażenie**:
żadnych instrukcji `import` ani przypisań; moduł dołączysz przez `__import__('datetime')`. Dłuższą logikę
napisz skryptem Pythona środowiska petl (`/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python`).

## Błędy konwersji są domyślnie ciche

`convert('produkt', int)` na tekście `Śruba` **nie zgłasza błędu** — pole staje się puste i dane przepadają.

| Zachowanie | Zapis | Wynik |
|---|---|---|
| domyślne | `.convert('produkt', int)` | puste pole |
| widoczny znacznik | `.convert('produkt', int, errorvalue='BŁĄD')` | `BŁĄD` w polu; policz je po zapisie |
| zatrzymanie | `.convert('produkt', int, failonerror=True)` | `ValueError: invalid literal for int() with base 10: 'Śruba'`, kod 1 |

W potokach zatrzymujące `failonerror=True` jest bezpieczniejsze; znacznik daje raport wszystkich błędnych komórek.

## Duplikaty i unikalność

| Cel | Zapis | Wynik |
|---|---|---|
| bez powtórzonych wierszy | `.distinct().nrows()` | `3` (z 4) |
| unikalne po kluczu | `.distinct(key='id')` | pierwszy wiersz każdego `id` |
| tylko powtórzone | `.duplicates(key='id').lookall()` | oba wiersze o `id` 2 |
| częstość wartości | `.valuecounts('klient')` | kolumny `klient,count,frequency` |
| puste pole jako fałsz | `.selecttrue('kwota').nrows()` | `3` — pusta kwota odpada |

## Kolumny

| Cel | Zapis |
|---|---|
| nowa kolumna z wiersza | `.addfield('rok', lambda r: r.data[-4:])` |
| rozdziel po separatorze | `.split('klient', ' ', ['pierwszy','reszta'])` — `Łódzka Sp. z o.o.` → `Łódzka`, `Sp.` (ogon odpada) |
| zmień nazwę | `.rename('kwota','suma')` |
| nowy nagłówek | `.setheader(['a','b','c','d','e'])` |
| mapowanie pól | `.fieldmap({'id':'id','firma':('klient', str.upper)})` |
| numery wierszy | `.addrownumbers()` — kolumna `row` od 1 |
| w dół do wierszy | `.melt('id', ['klient','produkt'])` — kolumny `id, variable, value` |
| pomiń pierwsze N | `.skip(1)` |

## Agregacja, przestawianie, sortowanie

- `aggregate('klient', {'n': len, 'ids': ('id', list)})` — wiele agregatów naraz; wynik `ids` to lista
  Pythona zapisana w CSV jako `['2']`.
- `pivot('klient', 'produkt', 'id', len)` — kolumny z wartości `produkt`; czwarty argument dostaje **listę**
  wartości komórki, więc `int` kończy się `TypeError`, a `len`, `sum`, `max` działają.
- `sort('klient')` porządkuje po kodach znaków; `sort(['klient','id'], reverse=True)` sortuje po dwóch
  kolumnach. Pierwszy argument to nazwa pola, nie funkcja klucza: `sort('klient', key=…)` daje
  `TypeError: sort() got multiple values for argument 'key'`. Klucz własny dodaj kolumną (`addfield`)
  i posortuj po niej — polskie sortowanie: `polskie-dane.md`.
- `sort`, `join`, `aggregate`, `distinct` buforują dane na dysku w `$TMPDIR` — miejsca potrzeba tyle,
  ile ma plik.

## Odczyt i zapis

| Format | Odczyt | Zapis | Uwaga |
|---|---|---|---|
| CSV | `fromcsv('p.csv', delimiter=';', encoding='cp1250')` | `tocsv('w.csv', encoding='utf-8', lineterminator='\n')` | zapis domyślnie CRLF |
| JSON (lista obiektów) | `fromjson('x.json')` | `tojson('w.json', ensure_ascii=False)` | brakujące klucze dają puste pola |
| słowniki w pamięci | `fromdicts([{'a':1},{'a':2,'b':3}])` | | kolumny to suma kluczy |
| tablica numpy | | `toarray()` | `.dtype.names` zwraca nazwy kolumn |
| XLSX | `fromxlsx` | `toxlsx` | wymaga `openpyxl` (w środowisku jest) |
| baza SQL | `fromdb`, `todb` | | wymaga połączenia i sterownika; na SQLite `sqlite3.connect()` |

Kodowanie błędnie wskazane kończy się `UnicodeDecodeError` na pierwszym znaku spoza zakresu —
komunikat z numerem bajtu wskazuje właściwą stronę; `scripts/normalizuj-csv.py` wykrywa kodowanie sam.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `petl` · danaco-id-0161 · plik `references/przeksztalcenia.md`
