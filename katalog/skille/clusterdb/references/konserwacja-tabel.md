---
skill: clusterdb
danaco-id: danaco-id-0112
program: clusterdb
plik: references/konserwacja-tabel.md
temat: "CLUSTER a VACUUM i REINDEX: blokady, miejsce na dysku, martwe krotki, masowe zmiany partiami, okno serwisowe"
---

# Konserwacja tabel: CLUSTER, VACUUM, REINDEX

## Kiedy czytać ten plik

Czytaj go, gdy zastanawiasz się, czy do zadania właściwy jest `clusterdb`, `vacuumdb` czy `reindexdb`, gdy
planujesz przepisanie dużej tabeli w oknie serwisowym, gdy tabela rośnie mimo stałej liczby wierszy albo gdy
masz wykonać masową zmianę danych.

## Co robi CLUSTER

`CLUSTER tabela USING indeks` przepisuje tabelę fizycznie w kolejności wskazanego indeksu i zapamiętuje ten
indeks jako klastrujący. Polecenie `clusterdb` wywołuje `CLUSTER` dla tabel, które już mają zapamiętany
indeks klastrujący. Tabel nigdy nieklastrowanych nie rusza.

Zysk: zapytania zakresowe po kolumnie indeksu czytają sąsiednie strony dysku. Po nowych wstawieniach
kolejność fizyczna się psuje (nowe wiersze trafiają na koniec), więc po dużych zmianach danych trzeba
`CLUSTER` powtórzyć.

## Koszty i ograniczenia

| Cecha | Skutek |
|---|---|
| blokada `ACCESS EXCLUSIVE` | w czasie pracy tabela jest niedostępna ani do odczytu, ani do zapisu |
| druga kopia tabeli | potrzebne wolne miejsce na dysku mniej więcej równe rozmiarowi tabeli |
| brak pamięci porządku | kolejność nie jest utrzymywana po wstawieniach; trzeba powtarzać |
| brak wcześniejszego `CLUSTER ... USING` | `clusterdb` pomija tabelę bez błędu |

Dlatego `clusterdb` uruchamiaj w oknie serwisowym i sprawdź wolne miejsce przed startem.

## Dobór programu

| Zadanie | Program |
|---|---|
| uporządkować tabelę fizycznie po indeksie | `clusterdb` albo `CLUSTER` w `psql` |
| odzyskać miejsce i zaktualizować statystyki bez blokady całej tabeli | `vacuumdb` |
| przebudować indeksy | `reindexdb` |
| przepisać jedną tabelę | `CLUSTER tabela USING indeks` w `psql` |
| pierwsze ustawienie indeksu klastrującego | `CLUSTER tabela USING indeks` w `psql` |

## Martwe krotki i VACUUM

Każdy `UPDATE` zostawia starą wersję wiersza. Po masowej zmianie:

```sql
UPDATE zamowienia SET status = 'zrealizowane' WHERE status = 'nowe';
SELECT n_live_tup, n_dead_tup, last_autovacuum FROM pg_stat_user_tables WHERE relname = 'zamowienia';
```

Pomiar: po aktualizacji tabeli 2 mln wierszy w `n_dead_tup` było około 39 907 martwych krotek.

- Autovacuum sprząta w tle. Ręcznie: `VACUUM (ANALYZE) tabela` po masowych zmianach.
- Duże `UPDATE` całej tabeli rób partiami (po 10 do 50 tys. wierszy w osobnych transakcjach): mniej rozrostu,
  krótsze blokady, możliwość przerwania.
- `VACUUM FULL` przepisuje tabelę pod blokadą wyłączną, więc nie uruchamiaj go na produkcji w godzinach pracy.
  Działa podobnie kosztowo jak `CLUSTER`.
- Długie transakcje (`state = 'idle in transaction'`) blokują VACUUM i powodują rozrost tabeli.

## Blokady i kolejka

Operacja wymagająca blokady wyłącznej, a więc także `CLUSTER`, czeka na zakończenie wszystkich
transakcji korzystających z tabeli. Nowe zapytania ustawiają się w kolejce za czekającym poleceniem.
Jedna długa transakcja plus `CLUSTER` może więc zatrzymać aplikację.

Diagnoza:

```sql
SELECT pid, pg_blocking_pids(pid), wait_event_type || ':' || wait_event, left(query, 45)
FROM pg_stat_activity WHERE datname = current_database() AND pid <> pg_backend_pid();
```

Procedura w oknie serwisowym:

1. Znajdź długie transakcje (`idle in transaction`, `xact_start`).
2. Zakończ je uzgodnionym sposobem: `pg_cancel_backend(pid)` przerywa zapytanie,
   `pg_terminate_backend(pid)` dopiero po uzgodnieniu z właścicielem aplikacji.
3. Ustaw `lock_timeout`, żeby polecenie nie czekało w nieskończoność: `SET lock_timeout = '2s'`.

## Kolejność w oknie serwisowym

1. Sprawdź wolne miejsce na dysku względem rozmiaru tabel.
2. Zatrzymaj lub wstrzymaj zapisy do tabel, które będą klastrowane.
3. Uruchom `clusterdb -d baza -t tabela -v`.
4. Po zakończeniu `ANALYZE` (statystyki kolejności).
5. Zwolnij blokadę: `clusterdb` kończy się sam.
6. Zapisz czas pracy i wynik.

## Weryfikacja

Fizyczną kolejność sprawdza zapytanie po `ctid`: liczba spadków wartości `id` w kolejności `ctid` równa 0
oznacza uporządkowanie rosnące (skrypt `scripts/zlicz-nieuporzadkowane.sql`). Zapamiętany indeks
klastrujący pokazuje `pg_index.indisclustered`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clusterdb` · danaco-id-0112 · plik `references/konserwacja-tabel.md`
