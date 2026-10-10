---
name: postgresql
description: "PostgreSQL 18.6 na serwerze Nexusa: klaster próbny na własnym gnieździe i porcie, polskie sortowanie (ICU pl-PL), a przede wszystkim praca jak administrator i projektant bazy — czytanie EXPLAIN ANALYZE, dobór indeksów (B-tree, częściowy, wyrażeniowy, GIN dla JSONB i trigramów) z pomiarami, blokady i bezpieczne migracje (lock_timeout, kolejka za ALTER TABLE, CREATE INDEX CONCURRENTLY), UPSERT, pg_stat_statements, martwe krotki i VACUUM, kopie pg_dump/pg_restore równolegle i pg_basebackup z weryfikacją, pgbench. Sięgaj, gdy pada: PostgreSQL, postgres, psql, wolne zapytanie, indeks, EXPLAIN, migracja schematu, blokada tabeli, kopia zapasowa bazy, pg_dump, odtworzenie bazy, VACUUM."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# PostgreSQL 18 — klaster próbny, wydajność, migracje, kopie

## 1. Do czego służy i kiedy sięgać

PostgreSQL to relacyjny serwer z transakcjami, więzami integralności, typami złożonymi (JSONB,
tablice, zakresy) i rozszerzeniami. Usługi Nexusa używają go produkcyjnie (osobne klastry dla
komponentów) — ten skill opisuje pracę na **własnym klastrze próbnym** i wiedzę potrzebną przy
bazach produkcyjnych (diagnoza, migracje, kopie).

| Zadanie | Wybór |
|---|---|
| aplikacja z wieloma jednoczesnymi zapisami, więzy, transakcje | **PostgreSQL** |
| plik danych jednej aplikacji, bez serwera | `sqlite3` |
| analityka na plikach CSV/Parquet | `duckdb` |
| wektory, dane przestrzenne | `postgresql-rozszerzenia` (pgvector, PostGIS) |
| migracje w kodzie, wielosilnikowy klient, raport z logów | `administracja-baz-danych` (dbmate, usql, pgbadger) |
| testy SQL (pgTAP), wygodny klient | `postgresql-narzedzia-cli` |

## 2. Klaster próbny na serwerze (sprawdzone 02.10.2026)

Programy (`initdb`, `pg_ctl`, `psql`, `pg_dump`…) są w `PATH` przez `/danaco-nexus/danaco-programs/bin`;
`postgres --version` → `PostgreSQL 18.6`. Porty 5432/5433 należą do usług — używaj portu
z własnego zakresu, gniazdo w katalogu roboczym.

```bash
initdb -D dane --locale-provider=icu --icu-locale=pl-PL --encoding=UTF8 -U admin    # 0,25 s
mkdir -p sock
pg_ctl -D dane -l log.txt -o "-p 17060 -k $PWD/sock -h '' \
  -c shared_preload_libraries=pg_stat_statements -c log_min_duration_statement=200" start
export PGHOST=$PWD/sock PGPORT=17060 PGUSER=admin       # psql, createdb, pg_dump bez dalszych flag
createdb sklep
# … praca …
pg_ctl -D dane stop -m fast                              # zawsze na końcu
```

- `-h ''` wyłącza TCP (tylko gniazdo). `-m fast` przerywa sesje i robi czysty checkpoint;
  `-m immediate` zostawia bazę do odzyskiwania przy następnym starcie.
- **Kolacja**: locale `pl_PL.UTF-8` jest teraz w systemie (`initdb --locale=pl_PL.UTF-8` działa),
  ale zalecany jest dostawca **ICU** — kolejność sortowania nie zależy od wersji glibc (zmiana
  glibc przy aktualizacji systemu potrafi „po cichu” uszkodzić indeksy tekstowe). Nazwa w SQL:
  `COLLATE "pl-PL-x-icu"` (sprawdź: `SELECT collname FROM pg_collation WHERE collname LIKE 'pl%'`).
  Sortowanie `C` daje `Gdańsk, Wrocław, Łódź, Żagań` zamiast `Gdańsk, Łódź, Wrocław, Żagań`.
- `initdb` bez `--auth` ustawia `trust` dla połączeń lokalnych — dopuszczalne tylko dla klastra
  próbnego z gniazdem w prywatnym katalogu.

## 3. Co odróżnia dobrze prowadzoną bazę

1. **Decyzje o indeksach na podstawie `EXPLAIN (ANALYZE, BUFFERS)` i `pg_stat_statements`**, nie
   „na wszelki wypadek” — każdy indeks spowalnia zapis i zajmuje miejsce.
2. **Migracje bez przestojów**: `lock_timeout`, krótkie transakcje, `CREATE INDEX CONCURRENTLY`,
   zmiany w kilku krokach (dodaj kolumnę → wypełnij partiami → dodaj ograniczenie).
3. **Więzy w bazie** (`NOT NULL`, `UNIQUE`, `FOREIGN KEY`, `CHECK`) — aplikacja może mieć błąd,
   baza nie powinna go przepuścić.
4. **Kopia sprawdzona odtworzeniem** i znany czas odtwarzania.
5. **Obserwowalność**: `pg_stat_statements`, log wolnych zapytań, `pg_stat_user_tables`
   (martwe krotki, autovacuum), `pg_stat_activity` (blokady).

## 4. Przepisy: wydajność zapytań

Dane próbne: `klienci` (200 tys.) i `zamowienia` (2 mln wierszy, 266 MB, kolumna `dane jsonb`),
po `ANALYZE`. Czasy z `EXPLAIN (ANALYZE, COSTS off)`.

### 4.1 Czytanie planu

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM zamowienia WHERE klient_id = 4242;
```

Na co patrzeć: typ węzła (`Seq Scan` / `Index Scan` / `Bitmap Heap Scan`), `actual rows` vs
oczekiwane (rozjazd ×10 i więcej → nieaktualne statystyki, `ANALYZE`), `Rows Removed by Filter`
(ile przeczytano na darmo), `Buffers: shared hit/read` (pamięć vs dysk), `Sort Method`
(`external merge Disk` = sortowanie na dysku), `loops` (mnożnik czasu w zagnieżdżonych pętlach).

| Zapytanie | Bez indeksu | Z indeksem |
|---|---|---|
| `WHERE klient_id = 4242` (10 wierszy) | Parallel Seq Scan, `Rows Removed by Filter: 666663` ×3, 28,5 tys. buforów | `CREATE INDEX ON zamowienia (klient_id)` → Bitmap Index Scan, **16 buforów**, 0,09 ms |
| `WHERE status='nowe' ORDER BY utworzono DESC LIMIT 20` | Parallel Seq Scan + sort, 28,6 tys. buforów | indeks częściowy `(utworzono DESC) WHERE status='nowe'` → Index Scan, 22 bufory; **896 kB** zamiast 18 MB pełnego indeksu |
| `WHERE lower(email) = '…'` | Seq Scan 21,6 ms | indeks wyrażeniowy `(lower(email))` → **0,05 ms** |
| `WHERE email = '…'` przy indeksie na `lower(email)` | Seq Scan 6,1 ms — indeks wyrażeniowy działa tylko dla **tego samego wyrażenia** | — |
| `WHERE email ILIKE '%nt1234%'` | — | `pg_trgm` + `GIN (email gin_trgm_ops)` → 0,45 ms (111 wierszy) |
| `WHERE dane @> '{"kupon":"JESIEN"}'` (10% wierszy) | 56,5 ms | GIN `jsonb_path_ops` → 53,7 ms — **przy niskiej selektywności indeks prawie nie pomaga** |
| `WHERE dane->>'kupon' = 'JESIEN'` | 45,9 ms | indeks GIN **nie jest używany** dla `->>` (tylko `@>`, `?`, `@?`) |

Zasady wynikające z pomiarów:
- Indeks opłaca się, gdy zapytanie wybiera mały ułamek tabeli (orientacyjnie < 5–10%).
- Kolumna o rozkładzie skośnym (2% „nowe”) — indeks częściowy na rzadkiej wartości.
- Indeks złożony: najpierw kolumny z równością, potem zakres/sortowanie: `(klient_id, utworzono)`.
- Funkcja na kolumnie w `WHERE` wyłącza zwykły indeks — indeks wyrażeniowy albo przepisz warunek
  (`utworzono >= '2026-01-01'` zamiast `date(utworzono) = …`).
- JSONB: pole używane w filtrach regularnie → zwykła kolumna lub indeks wyrażeniowy
  `((dane->>'kupon'))`; GIN dla zapytań zawierania `@>`.

### 4.2 Pamięć sortowania

```sql
SET work_mem = '4MB';   -- Sort Method: external merge  Disk: 64368kB  → 454 ms
SET work_mem = '256MB'; -- Sort Method: top-N heapsort  Memory: 28596kB → 461 ms
```

Sortowanie przeszło do pamięci, ale czas się nie zmienił (szybki dysk, pamięć podręczna systemu).
`work_mem` podnoś dla konkretnej sesji/raportu (`SET LOCAL` w transakcji), nie globalnie — limit
dotyczy **każdego** węzła sortowania/haszowania w każdym połączeniu (100 połączeń × kilka
węzłów × 256 MB może wyczerpać RAM). Ustawienia domyślne klastra próbnego: `shared_buffers`
128 MB, `work_mem` 4 MB, `max_connections` 100, `effective_cache_size` 4 GB.

### 4.3 Najdroższe zapytania

```sql
CREATE EXTENSION pg_stat_statements;        -- wymaga shared_preload_libraries (§2)
SELECT calls, round(total_exec_time::numeric) AS ms_razem, round(mean_exec_time::numeric,2) AS ms_sr,
       rows, left(query, 60) FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
```

Sprawdzone: na liście znalazło się `ALTER TABLE … ADD COLUMN` z 9 s „czasu wykonania” — w
całości czekania na blokadę (§5.2). Optymalizuj według **sumy** czasu (`total_exec_time`): zapytanie
za 89 ms wywoływane tysiące razy waży więcej niż jednorazowy raport za 9 s. `round()` z dwoma
argumentami wymaga `numeric` (`function round(double precision, integer) does not exist`).

## 5. Przepisy: migracje i blokady

### 5.1 `lock_timeout` przy zmianach schematu

```sql
SET lock_timeout = '2s';
ALTER TABLE zamowienia ADD COLUMN uwagi text;   -- ERROR: canceling statement due to lock timeout (po 2,0 s)
```

### 5.2 Dlaczego bez `lock_timeout` jest gorzej — kolejka blokad

Sprawdzone: sesja A trzyma otwartą transakcję po `SELECT` na `zamowienia`; sesja B wykonuje
`ALTER TABLE … ADD COLUMN` (potrzebuje blokady wyłącznej i czeka); sesja C wysyła zwykłe
`SELECT … WHERE id=5` z `statement_timeout='3s'` → **`canceling statement due to statement
timeout`**. Każde nowe zapytanie ustawia się w kolejce **za** czekającym `ALTER`, więc jedna długa
transakcja + migracja = zatrzymana aplikacja. Diagnoza:

```sql
SELECT pid, pg_blocking_pids(pid), wait_event_type||':'||wait_event, left(query,45)
FROM pg_stat_activity WHERE datname = current_database() AND pid <> pg_backend_pid();
-- 3237311 | {}        | Timeout:PgSleep | BEGIN; SELECT count(*) FROM zamowienia; …
-- 3237360 | {3237311} | Lock:relation   | ALTER TABLE zamowienia ADD COLUMN uwagi text;
```

Procedura migracji na żywej bazie: `SET lock_timeout='2s'` + ponawianie w pętli; najpierw szukaj
długich transakcji (`state = 'idle in transaction'`, `xact_start`); sprzątaj je
`pg_cancel_backend(pid)` (przerwanie zapytania), a `pg_terminate_backend(pid)` dopiero gdy to
uzgodnione z właścicielem aplikacji.

### 5.3 Indeksy bez blokowania zapisów

```sql
CREATE INDEX CONCURRENTLY zam_utw ON zamowienia (utworzono);   -- 1,06 s na 2 mln wierszy
```

`CREATE INDEX` (bez `CONCURRENTLY`) blokuje zapisy do tabeli na cały czas budowy.
`CONCURRENTLY` nie działa wewnątrz transakcji (narzędzia migracji: wyłącz transakcję dla tego
kroku, np. `-- migrate:up transaction:false` w dbmate), a przerwane zostawia indeks `INVALID`
(`\d tabela`) — usuń go `DROP INDEX CONCURRENTLY` i powtórz.

### 5.4 UPSERT wymaga ograniczenia unikalności

```sql
INSERT INTO klienci (email, miasto) VALUES ('klient1@przyklad.pl','Opole') ON CONFLICT DO NOTHING;
-- INSERT 0 1  ← duplikat! bez indeksu unikalnego nie ma „konfliktu”
CREATE UNIQUE INDEX klienci_email_uq ON klienci (lower(email));
-- ERROR: could not create unique index … Key (lower(email))=(klient1@przyklad.pl) is duplicated.
-- (po usunięciu duplikatu)
INSERT INTO klienci (email, miasto) VALUES ('KLIENT1@przyklad.pl','Opole')
ON CONFLICT (lower(email)) DO UPDATE SET miasto = EXCLUDED.miasto RETURNING id, miasto;   -- 1 | Opole
```

Najpierw ograniczenie unikalności, potem logika „wstaw albo zaktualizuj”. Unikalność adresu
e-mail — na `lower(email)`, inaczej `Jan@X.pl` i `jan@x.pl` to dwa konta.

### 5.5 Martwe krotki i VACUUM

```sql
UPDATE zamowienia SET status = 'zrealizowane' WHERE status = 'nowe';
SELECT n_live_tup, n_dead_tup, last_autovacuum FROM pg_stat_user_tables WHERE relname = 'zamowienia';
-- 2000000 | 39907 | …   (każdy UPDATE zostawia starą wersję wiersza)
```

Autovacuum sprząta w tle; ręcznie `VACUUM (ANALYZE) tabela` po masowych zmianach. Duże `UPDATE`
całej tabeli rób partiami (np. po 10–50 tys. wierszy w osobnych transakcjach) — mniej rozrostu,
krótsze blokady, możliwość przerwania. `VACUUM FULL` przepisuje tabelę pod blokadą wyłączną —
nie na produkcji w godzinach pracy.

## 6. Przepisy: kopie zapasowe

| Polecenie (baza 266 MB tabel + indeksy) | Czas / rozmiar |
|---|---|
| `pg_dump -d sklep -Fc -f sklep.dump` | 4,2 s, 47,7 MB |
| `pg_dump -d sklep -Fd -j 4 -f sklep.dir` | 3,0 s |
| `createdb sklep2 && pg_restore -d sklep2 -j 4 sklep.dump` | 3,0 s; 2 mln wierszy i 9 indeksów odtworzone |
| `pg_basebackup -D kopia -Fp -Xstream -c fast` | 1,2 s, 972 MB (cały klaster) |
| `pg_verifybackup kopia` | `backup successfully verified` |
| `pg_amcheck -d sklep --heapallindexed` (po `CREATE EXTENSION amcheck`) | 1,0 s, kod 0 = brak uszkodzeń |

- `-Fc`/`-Fd` (format własny) pozwalają odtwarzać równolegle (`-j`) i wybiórczo
  (`pg_restore -l` → edycja listy → `-L`). Zwykły SQL (`pg_dump` bez `-F`) tylko przez `psql`.
- Zrzut SQL z PostgreSQL 18 zaczyna się od `\restrict <token>` — blokuje meta-polecenia `psql`
  w zrzucie z niezaufanego źródła. Nie usuwaj tych linii w zrzutach od klientów.
- `pg_basebackup` bez `-c fast` czeka na zwykły checkpoint (na starym serwerze ponad 2 min).
  `-Xstream` dołącza WAL potrzebny do spójności — bez niego kopia może się nie uruchomić.
- `pg_dump` to kopia logiczna (przenośna między wersjami, wolniejsze odtwarzanie dużych baz);
  `pg_basebackup` — fizyczna (ta sama wersja główna, szybki powrót, podstawa odtwarzania do chwili
  w czasie z archiwum WAL).
- Odtworzenie sprawdzaj liczbą wierszy i sumą kontrolną kluczowych kolumn:
  `SELECT count(*), md5(string_agg(id::text, ',' ORDER BY id)) FROM tabela`.

### Import i eksport CSV

```bash
psql -d sklep -c "\copy klienci(email, miasto) FROM 'klienci.csv' WITH (FORMAT csv, HEADER true)"
psql -d sklep -c "\copy (SELECT * FROM zamowienia WHERE utworzono > now() - interval '30 days') TO 'ostatnie.csv' WITH (FORMAT csv, HEADER true)"
```

`\copy` czyta i pisze pliki po stronie klienta; `COPY` (bez ukośnika) — po stronie serwera i
wymaga uprawnień `pg_read_server_files`/`pg_write_server_files`.

## 7. pgbench — punkt odniesienia

```bash
createdb bench && pgbench -q -i -s 10 bench          # 1 mln kont, 0,55 s
pgbench -c 4 -j 4 -T 5 bench                         # TPC-B (zapis): tps ≈ 22 100, opóźnienie 0,18 ms
pgbench -c 4 -j 4 -T 5 -S bench                      # tylko odczyt: tps ≈ 231 000, 0,017 ms
```

Wyniki z 02.10.2026 na współdzielonym serwerze — porównuj tylko pomiary z tymi samymi
parametrami. Własny scenariusz: `pgbench -f skrypt.sql -c … -T …` z zapytaniami aplikacji.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zwykłe zapytania nagle czekają / przekraczają czas | kolejka za `ALTER TABLE` czekającym na blokadę | `pg_blocking_pids`, `lock_timeout` (§5.2) |
| `canceling statement due to lock timeout` | inna transakcja trzyma tabelę | znajdź `idle in transaction`, ponów migrację |
| indeks istnieje, a plan pokazuje `Seq Scan` | funkcja na kolumnie, niska selektywność, nieaktualne statystyki, typ niezgodny | indeks wyrażeniowy, `ANALYZE`, zgodne typy |
| `ON CONFLICT DO NOTHING` wstawia duplikaty | brak ograniczenia unikalności | indeks unikalny (§5.4) |
| `could not create unique index … is duplicated` | dane już mają duplikaty | znajdź i scal (`GROUP BY … HAVING count(*)>1`) |
| indeks `INVALID` po przerwanym `CONCURRENTLY` | budowa przerwana | `DROP INDEX CONCURRENTLY`, ponów |
| `Sort Method: external merge Disk` w wolnym raporcie | za mały `work_mem` | `SET LOCAL work_mem` dla raportu |
| tabela rośnie mimo stałej liczby wierszy | martwe krotki, długie transakcje blokują VACUUM | §5.5, zakończ długie transakcje |
| `function round(double precision, integer) does not exist` | `round(x, n)` tylko dla `numeric` | `round(x::numeric, 2)` |
| `pg_amcheck: … amcheck is not installed` | brak rozszerzenia w bazie | `CREATE EXTENSION amcheck` w każdej bazie |
| `could not bind … Address already in use` | port zajęty | inny port z własnego zakresu |

## 9. Weryfikacja przed oddaniem

- [ ] Plan (`EXPLAIN ANALYZE`) przed i po zmianie dołączony do opisu każdej optymalizacji.
- [ ] Migracja: `lock_timeout`, indeksy `CONCURRENTLY`, sprawdzona na kopii danych o realnej wielkości.
- [ ] Kopia odtworzona próbnie; liczby wierszy i sumy kontrolne zgodne.
- [ ] Brak sesji `idle in transaction` pozostawionych przez skrypty.
- [ ] Klaster próbny zatrzymany (`pg_ctl stop -m fast`), katalog danych i kopie usunięte.

## 10. Łączenie z innymi programami

- `administracja-baz-danych` — dbmate (migracje), usql, pgbadger (raport z logu wolnych zapytań
  `log_min_duration_statement`).
- `postgresql-narzedzia-cli` — pgTAP (`pg_prove`) do testów schematu i funkcji; `pgcli`.
- `postgresql-rozszerzenia` — pgvector, PostGIS na klastrze próbnym.
- `duckdb` — analiza zrzutów CSV/Parquet poza bazą; `python-dane` — raporty z wyników.
- `hyperfine` — porównanie czasu zapytań z poziomu powłoki.
