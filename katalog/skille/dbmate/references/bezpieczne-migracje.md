---
skill: dbmate
danaco-id: danaco-id-0127
program: dbmate
plik: references/bezpieczne-migracje.md
temat: "Migracje PostgreSQL na tabelach z ruchem: blokady, koszt zmian schematu, wdrożenie dwuetapowe"
---

# Bezpieczne migracje PostgreSQL

## Kiedy czytać ten plik

Gdy migracja zmienia tabelę, z której w tym czasie korzysta aplikacja, albo tabela ma miliony
wierszy. Pomiary pochodzą z klastra PostgreSQL 18.6 i tabeli 2 mln wierszy (181 MB), 02.10.2026.

## Kolejka blokad i lock_timeout

Sesja A trzyma otwartą transakcję czytającą, migracja `ALTER TABLE … ADD COLUMN` startuje sekundę
później, a po kolejnej sekundzie inny klient wykonuje `SELECT … WHERE id = 5`:

| Wariant migracji | Migracja | `SELECT` innego klienta |
|---|---|---|
| bez `lock_timeout` | czekała 7,05 s | czekał 6,05 s (stał w kolejce za migracją) |
| `SET lock_timeout = '2s';` na początku sekcji up | błąd 55P03 po 2,03 s | czekał 1,03 s |

```sql
-- migrate:up
SET lock_timeout = '2s';
ALTER TABLE zamowienia ADD COLUMN rabat numeric;
-- migrate:down
ALTER TABLE zamowienia DROP COLUMN rabat;
```

Po błędzie 55P03 znajdź blokującego (`SELECT pid, state, xact_start, query FROM pg_stat_activity
WHERE state <> 'idle' ORDER BY xact_start;`) i ponów migrację po jego zakończeniu.

## Które zmiany są tanie

| Migracja | Czas | Dlaczego |
|---|---|---|
| `ADD COLUMN kanal text NOT NULL DEFAULT 'www'` | 0,76 ms | stała domyślna — tylko metadane |
| `ADD COLUMN publiczny_id uuid NOT NULL DEFAULT gen_random_uuid()` | 2,0 s | funkcja zmienna — przepisanie tabeli pod blokadą wyłączną |
| `CREATE INDEX … ON zamowienia (utworzono)` | 0,38 s | blokuje zapisy na czas budowy |
| `CREATE INDEX CONCURRENTLY …` z `transaction:false` | 0,81 s | wolniej, ale zapisy działają |
| `ALTER COLUMN status SET NOT NULL` | 0,10 s | pełny skan pod blokadą, rośnie z rozmiarem |

- Wartość z funkcji zmiennej: dodaj kolumnę bez domyślnej, wypełnij partiami, potem ustaw
  `DEFAULT` i `NOT NULL`.
- `SET NOT NULL` na dużej tabeli: `ADD CONSTRAINT … CHECK (kol IS NOT NULL) NOT VALID`, potem
  `VALIDATE CONSTRAINT` (bez blokady wyłącznej), dopiero wtedy `SET NOT NULL`.

## Wdrożenie dwuetapowe (expand/contract)

Zmiana niezgodna wstecz (nowa nazwa kolumny, inny typ) w jednej migracji psuje działającą jeszcze
starą wersję aplikacji. Kolejność: dodaj nową kolumnę i zapisuj do obu, przenieś dane partiami,
przełącz odczyt w aplikacji, a starą kolumnę usuń w następnym wydaniu.

## Dane osobno od schematu

Masowy `UPDATE` milionów wierszy w migracji to jedna długa transakcja (blokady wierszy, rozrost WAL).
Rób go partiami po zakresach `id` poza migracją albo w migracji `transaction:false`. Jedna sprawa na
plik — mały plik łatwiej cofnąć i wiadomo, co nie przeszło.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dbmate` · danaco-id-0127 · plik `references/bezpieczne-migracje.md`
