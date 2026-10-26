---
skill: squawk
danaco-id: danaco-id-0889
program: squawk
plik: references/reguly.md
temat: "Najczęstsze reguły squawk, blokady PostgreSQL i bezpieczne wzorce migracji"
---

# squawk — reguły i bezpieczne wzorce migracji

Kiedy czytać ten plik: gdy squawk zgłosił regułę i trzeba przepisać migrację tak, by nie brała
długiej blokady, oraz gdy projektujesz zmianę schematu dużej tabeli produkcyjnej (kolumna,
indeks, ograniczenie, zmiana typu, usunięcie). Wszystkie reguły sprawdzone na squawk 2.66.0.

## Reguły i naprawa

| Reguła | Co oznacza | Bezpieczny wzorzec |
|---|---|---|
| `require-lock-timeout`, `require-statement-timeout` | operacja może czekać na blokadę bez limitu, a za nią stają wszystkie zapytania | `SET lock_timeout = '1s'; SET statement_timeout = '5s';` na początku pliku, ponawianie przy przekroczeniu |
| `adding-required-field` | `ADD COLUMN … NOT NULL` bez wartości domyślnej | kolumna dopuszczająca `NULL`, uzupełnienie danych partiami, potem ograniczenie |
| `adding-field-with-default` | wartość domyślna przepisuje tabelę (PostgreSQL < 11 albo funkcja `VOLATILE`) | `--pg-version` zgodny z produkcją; od 11 stała wartość domyślna jest bez przepisania |
| `require-concurrent-index-creation` | zwykły `CREATE INDEX` blokuje zapisy na czas budowy | `CREATE INDEX CONCURRENTLY` w migracji bez transakcji |
| `disallowed-unique-constraint` | `ADD CONSTRAINT … UNIQUE` buduje indeks z `ACCESS EXCLUSIVE` | `CREATE UNIQUE INDEX CONCURRENTLY`, potem `ADD CONSTRAINT … UNIQUE USING INDEX` |
| `constraint-missing-not-valid` | nowe ograniczenie skanuje tabelę i blokuje zapisy; także `NOT VALID` i `VALIDATE` w jednej transakcji | `ADD CONSTRAINT … NOT VALID` w jednej migracji, `VALIDATE CONSTRAINT` w osobnej |
| `adding-foreign-key-constraint` | klucz obcy bierze `SHARE ROW EXCLUSIVE` na obu tabelach | jak wyżej: `NOT VALID`, potem osobne `VALIDATE` |
| `changing-column-type` | zmiana typu przepisuje tabelę z `ACCESS EXCLUSIVE` | nowa kolumna, kopiowanie partiami, przełączenie aplikacji, usunięcie starej |
| `prefer-text-field` | `varchar(n)` — zmiana długości wymaga blokady | `text` z `CHECK (length(kol) <= n)` |
| `renaming-column`, `ban-drop-column`, `ban-drop-table` | psuje klientów korzystających ze starego schematu | wdrożenie w etapach: najpierw aplikacja przestaje używać, potem migracja |
| `prefer-robust-stmts` | migracji nie da się ponowić po przerwaniu | `IF NOT EXISTS`, `IF EXISTS` albo transakcja (`assume_in_transaction`) |
| `prefer-bigint-over-int`, `prefer-identity`, `prefer-timestamp-tz` | typy, które później wymuszą kosztowną zmianę | `bigint`, `GENERATED … AS IDENTITY`, `timestamptz` |

## Poziomy blokad, o które chodzi

- `ACCESS EXCLUSIVE` — blokuje odczyty i zapisy (zmiana typu, `ADD CONSTRAINT UNIQUE`, większość
  `ALTER TABLE`). Na dużej tabeli to przestój.
- `SHARE` — zwykły `CREATE INDEX`: odczyty działają, zapisy czekają.
- `SHARE ROW EXCLUSIVE` — klucz obcy, na obu tabelach.
- `SHARE UPDATE EXCLUSIVE` — `CREATE INDEX CONCURRENTLY`, `VALIDATE CONSTRAINT`: odczyty i zapisy
  działają.

## Czego squawk nie wie

- Rozmiaru tabeli: zgłoszenie na tabeli z dziesięcioma wierszami bywa bez znaczenia — decyzję
  podejmij z wiedzą o danych.
- Czy dane spełnią ograniczenie (`VALIDATE` może się nie udać) i ile potrwa przepisanie.
- Zachowania narzędzia migracji (transakcje, limity) — opisz je w `.squawk.toml`.

Dlatego po lincie wykonaj migrację na kopii bazy z realnym wolumenem i zmierz czas.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `squawk` · danaco-id-0889 · plik `references/reguly.md`
