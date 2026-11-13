---
skill: pwmigrate
danaco-id: danaco-id-0196
program: pwmigrate
plik: references/migrator-operations.md
temat: "Operacje migratora Peewee w plikach migracji: kolumny, indeksy, tabele, dane, odwracalność i ograniczenia SQLite"
---

# Operacje migratora

## Kiedy czytać ten plik

Gdy piszesz migrację ręcznie (`create`) albo poprawiasz wygenerowaną przez `generate`: potrzebujesz
operacji spoza dodania kolumny, migracji danych albo pewności, że `down` naprawdę cofa zmianę.

Plik w `./migrations` ma funkcję `up(migrator, db)` i opcjonalnie `down(migrator, db)`. Operacje składa się
w `migrator.migrate(op1, op2, …)`; wszystkie wykonują się w jednej transakcji z zapisem w `schema_migration`.
`db` to obiekt bazy — dla danych: `db.execute_sql("update …")`. Sprawdzone na SQLite.

## Operacje

| Cel | Zapis |
|---|---|
| dodaj kolumnę opcjonalną | `migrator.add_column('klienci', 'email', CharField(max_length=100, null=True))` |
| dodaj kolumnę obowiązkową | `add_column('klienci', 'kraj', CharField(max_length=2, default='PL'))` — bez `default` błąd `kraj is not null but has no default` |
| usuń kolumnę | `migrator.drop_column('klienci', 'email')` |
| zmień nazwę kolumny | `migrator.rename_column('klienci', 'miasto', 'miejscowosc')` |
| zmień nazwę tabeli | `migrator.rename_table('klienci', 'firmy')` |
| zmień typ kolumny | `migrator.alter_column_type('klienci', 'wiek', IntegerField(null=True))` |
| NOT NULL | `migrator.add_not_null('klienci', 'miejscowosc')` / `drop_not_null(…)` |
| indeks | `migrator.add_index('klienci', ('nazwa',), True)` — trzeci argument to `unique`; nazwa `klienci_nazwa` |
| usuń indeks | `migrator.drop_index('klienci', 'klienci_nazwa')` |
| dane | `db.execute_sql("update klienci set miejscowosc = 'brak' where miejscowosc is null")` |

## Zmiana kolumny na obowiązkową z danymi: trzy kroki

Kolumna z wartościami `NULL` nie przejdzie `add_not_null`. Kolejność w jednym `up`: dodaj/zmień nazwę
kolumny, uzupełnij dane przez `db.execute_sql`, dopiero potem `add_not_null`. Sprawdzony przykład:
`rename_column` + `add_index` + `UPDATE` + `add_not_null` zastosował się w całości, a `down` w odwrotnej
kolejności przywrócił schemat.

## Ograniczenia, o których `down` milczy

- **`down` nie odtwarza danych.** Po `UPDATE … 'brak'` powrót do kolumny nullable zostawia wartość
  `'brak'` — `NULL` nie wraca. Jeśli utrata informacji ma znaczenie, migracja jest jednokierunkowa:
  opisz to w komentarzu w `down` i nie obiecuj cofnięcia.
- **`alter_column_type` na SQLite nie konwertuje wartości.** Tekst `'x'` w kolumnie zmienionej na
  `IntegerField` zostaje tekstem (afinicja SQLite), `'31'` staje się liczbą. Przed zmianą typu znajdź
  wartości nie do skonwertowania zapytaniem `select … where cast(kol as integer) || '' != kol`.
- **`drop_column` i inne zmiany struktury w SQLite** przebudowują tabelę; duże tabele robią to długo
  i trzymają blokadę zapisu.
- **Kolejność w `migrate(…)`** jest wykonywana jak wpisano; operacja na kolumnie po jej zmianie nazwy
  używa nowej nazwy.

## Próba przed wdrożeniem

`scripts/proba-migracji.sh BAZA.db [MODUL]` robi na tymczasowej kopii bazy cykl `up` → `diff` → `down` → `up`,
porównuje liczby wierszy tabel przed i po i usuwa kopię; oryginał zostaje nietknięty. Uruchamiaj w katalogu
projektu z `./migrations`. Kod 1 i napis `RÓŻNICA` oznaczają, że `down` albo drugi `up` zmienił zawartość.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwmigrate` · danaco-id-0196 · plik `references/migrator-operations.md`
