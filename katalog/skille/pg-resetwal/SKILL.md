---
name: pg-resetwal
description: "Kasuje dziennik WAL i przepisuje plik kontrolny zatrzymanego klastra PostgreSQL 18.6, żeby serwer, który nie startuje przez uszkodzony WAL lub pg_control, dał się uruchomić; podgląd bez zmian (-n), wymuszenie po nieczystym zamknięciu (-f), zmiana rozmiaru segmentu WAL (--wal-segsize). Używaj wyłącznie jako ostateczności, gdy zlecenie brzmi: klaster nie wstaje, brak lub uszkodzenie pliku WAL, could not locate a valid checkpoint record, albo zmień rozmiar segmentu WAL istniejącego klastra; zawsze najpierw kopia katalogu danych i -n. Uszkodzone tabele lub indeksy na działającym klastrze to pg_amcheck i reindexdb, powrót z kopii pg_restore lub pg_basebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0176
  program: pg_resetwal
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_resetwal

`pg_resetwal` (PostgreSQL 18.6) usuwa pliki WAL i zapisuje nowy `global/pg_control` z wartościami odczytanymi
(albo odgadniętymi) ze starego. Serwer wstaje, ale wszystko, co było tylko w WAL od ostatniego punktu
kontrolnego, przepada, a transakcje w toku mogą zostać częściowo zapisane. To narzędzie ratunkowe, nie naprawcze.

## Kiedy pg_resetwal, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| klaster nie startuje przez brak lub uszkodzenie WAL / `pg_control`, brak kopii | `pg_resetwal` (kopia katalogu, `-n`, potem reset) |
| jest aktualna kopia | odtworzenie z kopii (`pg_restore`, `pg_basebackup`) — bez utraty spójności |
| uszkodzone pojedyncze tabele lub indeksy, klaster działa | `pg_amcheck`, `reindexdb` |
| odczyt pliku kontrolnego bez zmian | `pg_controldata` albo `pg_resetwal -n` |
| zmiana rozmiaru segmentu WAL | `pg_resetwal --wal-segsize` na czysto zatrzymanym klastrze |

## Składnia

```bash
pg_resetwal [-n] [-f] [--wal-segsize=MB] [-o OID] [-x XID] [-l PLIK_WAL] -D KATALOG_DANYCH
```

| Opcja | Znaczenie |
|---|---|
| `-n` | tylko pokaż bieżące i nowe wartości, nic nie zmieniaj |
| `-f` | wymuś mimo nieczystego zamknięcia lub odgadniętych wartości |
| `--wal-segsize=MB` | nowy rozmiar segmentu WAL (potęga 2, 1–1024) |
| `-l`, `-x`, `-o`, `-m`, `-O`, `-e`, `-u`, `-c` | ręczne nadpisanie wartości `pg_control` — tylko według dokumentacji i wyliczeń z plików `pg_wal`, `pg_xact`, `pg_multixact` |

## Zasady i pułapki

- Przed każdym resetem: zatrzymany serwer, pełna kopia katalogu danych (to jedyna droga powrotu) i `-n`.
- Na działającym serwerze odmawia (`lock file "postmaster.pid" exists`). Nie usuwaj tego pliku na ślepo —
  najpierw upewnij się `pg_ctl status`, że proces naprawdę nie działa.
- Po nieczystym zamknięciu wymaga `-f`, bo zmiany niezapisane w plikach danych zostaną utracone.
- Po wymuszonym resecie natychmiast zrzuć dane (`pg_dumpall` albo `pg_dump` każdej bazy), sprawdź je
  i odtwórz do świeżego klastra z `initdb`. Dalsza praca na zresetowanym klastrze grozi ukrytą niespójnością.
- Uruchamiaj jako właściciel katalogu danych, nie przez `sudo` jako root.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (dane w `dane`,
gniazdo w tym katalogu, bez TCP) i zatrzymują go pułapką `trap` także po błędzie.

Podgląd `-n` niczego nie zmienia, a działający serwer blokuje reset:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17120
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
{ pg_resetwal -n -D dane 2>&1 || true; } | grep -o 'lock file "postmaster.pid" exists'
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
przed=$(pg_controldata -D dane | grep -E '^Latest checkpoint location')
pg_resetwal -n -D dane | grep -E '^(Current pg_control values|First log segment after reset)'
[ "$przed" = "$(pg_controldata -D dane | grep -E '^Latest checkpoint location')" ] && echo "pg_control bez zmian"
# oczekiwane: lock file "postmaster.pid" exists
# oczekiwane: Current pg_control values:
# oczekiwane: First log segment after reset:
# oczekiwane: pg_control bez zmian
```

Reset po awarii — serwer wstaje, ale zmiany zapisane tylko w WAL przepadają:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17121
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
export PGHOST="$PWD" PGPORT=17121 PGUSER=admin
psql -X -d postgres -q -c "CREATE TABLE przed_punktem AS SELECT 1 AS a" -c "CHECKPOINT" -c "CREATE TABLE tylko_w_wal AS SELECT 1 AS a"
pg_ctl -D dane -m immediate stop > /dev/null
cp -a dane kopia-przed-resetem
{ pg_resetwal -D dane 2>&1 || true; } | grep -o 'was not shut down cleanly'
pg_resetwal -f -D dane
pg_ctl -D dane -l serwer.log -o "-p 17121 -k $PWD -h ''" start > /dev/null
psql -X -d postgres -Atc "SELECT 'zostalo: ' || string_agg(relname, ',') FROM pg_class WHERE relname IN ('przed_punktem', 'tylko_w_wal')"
# oczekiwane: was not shut down cleanly
# oczekiwane: Write-ahead log reset
# oczekiwane: zostalo: przed_punktem
```

Zmiana rozmiaru segmentu WAL czysto zatrzymanego klastra:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17122
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
pg_resetwal --wal-segsize=32 -D dane
pg_controldata -D dane | grep -E '^Bytes per WAL segment'
pg_ctl -D dane -l serwer.log -o "-p 17122 -k $PWD -h ''" start > /dev/null
psql -X -h "$PWD" -p 17122 -U admin -d postgres -Atc "SELECT 'wal_segment_size=' || current_setting('wal_segment_size')"
# oczekiwane: Bytes per WAL segment:                33554432
# oczekiwane: wal_segment_size=32MB
```

Ratowanie klastra projektu (ilustracja; kopia do katalogu wskazanego w planie, potem zrzut i nowy klaster):

```bash
pg_resetwal -n -D /danaco-nexus/danaco-projects/sklep/pg/dane
pg_resetwal -f -D /danaco-nexus/danaco-projects/sklep/pg/dane
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy trzeba przećwiczyć reset na klastrze próbnym: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; dane w `KATALOG/dane`, gniazdo w `KATALOG` |

Odczyt pliku kontrolnego: skill `pg-controldata`; start po resecie: skill `pg-ctl`; zrzut danych: skill `pg-dump`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-resetwal` · danaco-id-0176 · plik `SKILL.md`
