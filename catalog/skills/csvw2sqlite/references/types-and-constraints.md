---
skill: csvw2sqlite
danaco-id: danaco-id-0122
program: csvw2sqlite
plik: references/types-and-constraints.md
temat: "Mapowanie typów CSVW na SQLite, więzy (klucz główny, obcy, NOT NULL), wartości puste, błędy ładowania i praca na wynikowej bazie"
---

# Typy i więzy w csvw2sqlite

## Kiedy czytać ten plik

Czytaj go, gdy po konwersji kolumny mają inny typ niż oczekiwano (kwoty jako tekst, daty z godziną),
gdy ładowanie przerywa błąd (klucz obcy, powtórzony klucz, zła wartość) albo gdy trzeba zaplanować
zapytania SQL na tabelach o nazwach z kropką. Zapisy sprawdzono na serwerze (csvw 4.1.0).

## Mapowanie typów

| `datatype` w metadanych | Typ kolumny SQLite | Wartość w bazie dla przykładu |
|---|---|---|
| `integer` | `INTEGER` | `1` |
| `decimal` | `REAL` | `120.5` |
| `boolean` | `INTEGER` | `1` dla `true` |
| `string` | `TEXT` | `AB123` |
| `date` | `TEXT` | `2026-01-05T00:00:00` |
| `datetime` | `TEXT` | `2026-01-02T03:04:05+00:00` |
| `number`, `double` | `TEXT` | `7.0`, `1.5` |
| `anyURI`, `gYear` | `TEXT` | `http://x.pl`, `2026` |

Szkic z `csvwdescribe` nadaje kwotom typ `number`, który trafia do bazy jako tekst i uniemożliwia
sumowanie bez rzutowania. Zmień go w metadanych na `decimal` przed konwersją. Daty mają w bazie
postać `RRRR-MM-DDT00:00:00`; porównania zakresów działają leksykograficznie, ale do wyświetlenia
użyj `substr(data, 1, 10)` albo `date(data)`.

## Więzy

| Zapis w metadanych | Efekt w bazie |
|---|---|
| `"primaryKey": "id"` | `PRIMARY KEY(id)` |
| `"primaryKey": ["a", "b"]` | klucz złożony `PRIMARY KEY(a,b)` |
| `"required": true` | `NOT NULL` |
| `"foreignKeys": [...]` | `FOREIGN KEY(kolumna) REFERENCES tabela(kolumna) ON DELETE CASCADE` |
| wartość z listy `"null"` albo pusta komórka w kolumnie liczbowej | `NULL` |
| kolumna z `"virtual": true` | kolumna `TEXT` bez wartości (`NULL`) |

Połączenie z bazą ma domyślnie `PRAGMA foreign_keys = 0`, więc więzy kluczy obcych działają dopiero po
włączeniu ich w sesji (`PRAGMA foreign_keys = ON`); wtedy usunięcie klienta kasuje jego zamówienia
(`ON DELETE CASCADE`).

## Błędy ładowania

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `foreign key mismatch - "zamowienia.csv" referencing "klienci.csv"` | tabela docelowa nie ma `primaryKey` | dopisz `primaryKey` w tabeli docelowej |
| `sqlite3.IntegrityError: UNIQUE constraint failed: w.csv.a, w.csv.b` | powtórzony klucz główny | usuń duplikaty; wcześniej `csvwvalidate` |
| `ValueError: w.csv:2:3 c: invalid lexical value for decimal: abc` | wartość niezgodna z typem; podano plik, wiersz i kolumnę | popraw dane albo typ |
| `FileNotFoundError: … 'klienci.csv'` | `url` względny wobec katalogu roboczego | uruchom w katalogu z plikami CSV |

Po błędzie wartości w pliku docelowym zostaje pusta baza bez tabel. `podsumowanie-bazy.py` rozpoznaje to
kodem 1 i komunikatem `brak tabel`.

## Praca na bazie

Nazwy tabel mają kropkę (`"klienci.csv"`) i w SQL wymagają cudzysłowów. Złączenie z sumą kwot
według miasta:

```sql
select k.miasto, sum(z.kwota) from "zamowienia.csv" z join "klienci.csv" k on k.id = z.klient group by k.miasto;
```

Podsumowanie struktury po konwersji: `python3 -I "$SKILL_DIR/scripts/podsumowanie-bazy.py" BAZA.sqlite`
wypisuje dla każdej tabeli liczbę wierszy, kolumny z typami i kluczami oraz klucze obce.

## Decyzje wyboru

- Zbiór CSVW z kluczami: `csvw2sqlite`; dane bez metadanych: `sqlite-utils insert … --csv --detect-types`.
- Istniejąca baza ma zostać: nie używaj `csvw2sqlite` (zastępuje plik); dane dopisz przez `sqlite-utils`.
- Dane mają być przeglądane w przeglądarce: `csvw2datasette`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2sqlite` · danaco-id-0122 · plik `references/types-and-constraints.md`
