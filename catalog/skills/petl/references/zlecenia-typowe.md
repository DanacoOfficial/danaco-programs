---
skill: petl
danaco-id: danaco-id-0161
program: petl
plik: references/zlecenia-typowe.md
temat: "Typowe zlecenia na tabelach: porównanie dwóch eksportów, łączenie plików, kontrola reguł, SQLite i XLSX, statystyki kolumny; sprawdzone zapisy i pułapki"
---

# Typowe zlecenia w petl

## Kiedy czytać ten plik

Czytaj go, gdy zlecenie dotyczy uzgodnienia dwóch eksportów, sklejenia kilku plików, sprawdzenia reguł na
kolumnie, zapisu do bazy SQLite lub pliku XLSX albo policzenia statystyk kolumny. Zapisy sprawdzono na
serwerze (petl 1.7.27) na plikach `a.csv` (id 1–3, kwoty 10, 20, 30) i `b.csv` (id 1, 2, 4; kwoty 10, 25, 40).

## Porównanie dwóch eksportów

| Cel | Wyrażenie | Wynik dla przykładu |
|---|---|---|
| wiersze z `a` bez odpowiednika w `b` | `recordcomplement(fromcsv('a.csv'), fromcsv('b.csv'))` | `2,20` i `3,30` |
| wiersze dodane i usunięte jednym poleceniem | `diff(fromcsv('a.csv'), fromcsv('b.csv'))` zwraca parę tabel | element `[0]`: `2,25` i `4,40` (są w `b`, nie ma ich w `a`); element `[1]`: `2,20` i `3,30` (są w `a`, nie ma ich w `b`) |

Porównanie jest po całych wierszach, więc zmiana kwoty (`2,20` → `2,25`) widoczna jest jako jeden wiersz usunięty
i jeden dodany. Aby wskazać zmianę przy tym samym kluczu, połącz tabele `join` po `id` i porównaj kolumny.
Obie tabele czytaj z tą samą konwersją typów (po `fromcsv` wszystko jest tekstem).

## Łączenie kilku plików

`cat(fromcsv('a.csv').addfield('zrodlo', 'a'), fromcsv('b.csv').addfield('zrodlo', 'b'))` skleja wiersze
(6 wierszy, kolumny `id,kwota,zrodlo`), dopisując nazwę pliku źródłowego. Kolumny dopasowywane są po nazwach;
brakująca kolumna daje puste pola.

## Kontrola reguł w kolumnie

```bash
petl "fromcsv('a.csv').validate(constraints=[dict(name='x', field='kwota', assertion=lambda v: int(v) <= 20)])"
```

Wynik to tabela problemów z kolumnami `name,row,field,value,error`; dla przykładu jeden wiersz:
`'x' | 3 | 'kwota' | '30' | 'AssertionError'`. Pusta tabela oznacza brak naruszeń. Reguła musi używać klucza
`assertion`: klucz `test` jest ignorowany bez komunikatu i zwraca pustą tabelę, więc błędna reguła wygląda
jak poprawne dane. Wartości z `fromcsv` są tekstem — konwertuj je wewnątrz funkcji (`int(v)`).
Do reguł w osobnym pliku schematu użyj `frictionless validate`.

## SQLite

| Cel | Wyrażenie |
|---|---|
| zapis do istniejącej tabeli | `todb(fromcsv('a.csv').convert(('id','kwota'), float), __import__('sqlite3').connect('b.db'), 't')` |
| odczyt zapytaniem | `fromdb(__import__('sqlite3').connect('b.db'), 'select * from t order by id desc')` |

Po zapisie tabela `t(id integer, kwota real)` zawierała `(1, 10.0), (2, 20.0), (3, 30.0)`. Tabela musi
istnieć, a liczby trzeba skonwertować przed zapisem, ponieważ `fromcsv` daje tekst.

## XLSX

`fromcsv('a.csv').toxlsx('w.xlsx')` zapisuje plik, a `fromxlsx('w.xlsx')` czyta go z powrotem. Wartości
zapisane z tabeli tekstowej są w pliku tekstem (`'1'`, `'10'`), więc po odczycie konwertuj je jak po CSV.

## Statystyki kolumny

`fromcsv('a.csv').convert('kwota', int).stats('kwota')` wypisuje
`stats(count=3, errors=0, sum=60.0, min=10.0, max=30.0, mean=20.0, pvariance=66.66…, pstdev=8.16…)`.
Metoda `.sum('kwota')` nie liczy sumy kolumny: używa wbudowanego `sum` na wierszach i kończy się
`TypeError: sum() can't sum strings`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `petl` · danaco-id-0161 · plik `references/zlecenia-typowe.md`
