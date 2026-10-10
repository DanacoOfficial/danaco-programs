---
name: pg-recvlogical
description: "Zakłada i usuwa sloty replikacji logicznej PostgreSQL 18.6 oraz strumieniuje zdekodowane zmiany wierszy (INSERT, UPDATE, DELETE z wartościami kolumn, granice transakcji BEGIN i COMMIT) do pliku albo na wyjście; wtyczka dekodowania -P (domyślnie test_decoding), zakończenie na pozycji --endpos, wymaga wal_level=logical. Używaj zawsze, gdy zlecenie brzmi: podgląd zmian w bazie na żywo, przechwytywanie zmian (change data capture) do pliku, sprawdź, co aplikacja zmienia w tabelach, test slotu replikacji logicznej, albo gdy pg_recvlogical zgłasza logical decoding requires wal_level, czeka bez końca lub slot blokuje usuwanie WAL. Archiwum WAL do odtwarzania robi pg_receivewal, surowe rekordy WAL pg_waldump, replikę logiczną pg_createsubscriber."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0175
  program: pg_recvlogical
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_recvlogical

`pg_recvlogical` (PostgreSQL 18.6) obsługuje sloty replikacji logicznej: tworzy je (`--create-slot`), odbiera
z nich zdekodowane zmiany (`--start`) i usuwa (`--drop-slot`). Slot zapamiętuje, dokąd odbiorca doczytał,
więc kolejne uruchomienie zaczyna od pierwszej niepotwierdzonej zmiany — nic nie ginie między sesjami.

## Kiedy pg_recvlogical, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zmiany wierszy w czytelnej postaci, przechwytywanie zmian do pliku | `pg_recvlogical` |
| replikacja tabel do innego klastra PostgreSQL | publikacja i subskrypcja (`CREATE PUBLICATION`, `CREATE SUBSCRIPTION`) albo `pg_createsubscriber` |
| archiwum WAL do odtwarzania na punkt w czasie | `pg_receivewal` |
| surowe rekordy WAL, statystyki typów rekordów | `pg_waldump` |
| zmiany odczytane jednym zapytaniem SQL | `pg_logical_slot_get_changes()` w `psql` |

## Składnia

```bash
pg_recvlogical -h KATALOG_GNIAZDA -p PORT -d BAZA -S SLOT --create-slot -P test_decoding
pg_recvlogical -h KATALOG_GNIAZDA -p PORT -d BAZA -S SLOT --start -f zmiany.txt [--endpos=LSN]
pg_recvlogical -h KATALOG_GNIAZDA -p PORT -d BAZA -S SLOT --drop-slot
```

| Opcja | Znaczenie |
|---|---|
| `-d BAZA` | baza, z której dekodowane są zmiany (slot logiczny dotyczy jednej bazy) |
| `-S SLOT` | nazwa slotu |
| `--create-slot`, `--if-not-exists`, `--drop-slot`, `--start` | akcje (`--create-slot --start` naraz też działa) |
| `-P WTYCZKA` | wtyczka dekodowania; `test_decoding` jest w instalacji, `pgoutput` służy subskrypcjom |
| `-o nazwa=wartość` | opcje wtyczki, np. `-o include-xids=0`, `-o skip-empty-xacts=1` |
| `-f PLIK` | plik wyniku (`-` = wyjście standardowe) |
| `-E LSN`, `--endpos=LSN` | zakończ po osiągnięciu pozycji |
| `-F S` | co ile sekund potwierdzać odczyt serwerowi |

## Zasady i pułapki

- Klaster musi mieć `wal_level = logical` (zmiana wymaga restartu); inaczej utworzenie slotu kończy się
  `logical decoding requires "wal_level" >= "logical"`.
- Nieużywany slot logiczny blokuje usuwanie WAL i `VACUUM` katalogu systemowego — po próbie zawsze
  `--drop-slot`; w klastrze projektu kontroluj `pg_replication_slots` (`active`, `restart_lsn`).
- Bez `--endpos` albo `timeout` program czeka na zmiany bez końca. W potoku wynik bywa buforowany — pisz do
  pliku `-f`.
- Slot widzi tylko zmiany po swoim utworzeniu; danych sprzed slotu nie odda (do tego kopia `pg_dump`).
- `test_decoding` służy do podglądu i testów; format nie jest kontraktem dla aplikacji. Integracje produkcyjne
  używają `pgoutput` (subskrypcje) albo wtyczki z wyjściem JSON.
- `UPDATE` i `DELETE` pokazują stare wartości tylko kolumn klucza; pełny stary wiersz wymaga
  `ALTER TABLE … REPLICA IDENTITY FULL`.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym z
`wal_level = logical` (gniazdo w tym katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap`.

Slot, trzy zmiany wiersza i odczyt do pliku do bieżącej pozycji:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17491 -c wal_level=logical
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17491 PGUSER=admin
pg_recvlogical -d postgres -S zmiany --create-slot -P test_decoding
psql -X -q -d postgres -c "CREATE TABLE k (id int PRIMARY KEY, miasto text)" \
  -c "INSERT INTO k VALUES (1, 'Łódź')" -c "UPDATE k SET miasto = 'Kraków'" -c "DELETE FROM k"
KONIEC=$(psql -X -d postgres -Atc "SELECT pg_current_wal_lsn()")
pg_recvlogical -d postgres -S zmiany --start --endpos="$KONIEC" -f zmiany.txt
grep '^table' zmiany.txt
pg_recvlogical -d postgres -S zmiany --drop-slot
# oczekiwane: table public.k: INSERT: id[integer]:1 miasto[text]:'Łódź'
# oczekiwane: table public.k: UPDATE: id[integer]:1 miasto[text]:'Kraków'
# oczekiwane: table public.k: DELETE: id[integer]:1
```

Slot pamięta pozycję: drugi odczyt zwraca tylko nowe zmiany; pełny stary wiersz po `REPLICA IDENTITY FULL`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17492 -c wal_level=logical
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17492 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE k (id int PRIMARY KEY, miasto text)"
pg_recvlogical -d postgres -S zmiany --create-slot
psql -X -q -d postgres -c "INSERT INTO k VALUES (1, 'Gdańsk')"
pg_recvlogical -d postgres -S zmiany --start --endpos="$(psql -X -d postgres -Atc 'SELECT pg_current_wal_lsn()')" -f raz.txt
psql -X -q -d postgres -c "ALTER TABLE k REPLICA IDENTITY FULL" -c "DELETE FROM k"
pg_recvlogical -d postgres -S zmiany --start --endpos="$(psql -X -d postgres -Atc 'SELECT pg_current_wal_lsn()')" -f dwa.txt
echo "drugi odczyt: $(grep -c 'INSERT' dwa.txt) INSERT"; grep -o "DELETE: id\[integer\]:1 miasto\[text\]:'Gdańsk'" dwa.txt
pg_recvlogical -d postgres -S zmiany --drop-slot
# oczekiwane: drugi odczyt: 0 INSERT
# oczekiwane: DELETE: id[integer]:1 miasto[text]:'Gdańsk'
```

Bez `wal_level = logical` slotu nie da się utworzyć:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17493
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17493 PGUSER=admin
{ pg_recvlogical -d postgres -S zmiany --create-slot 2>&1 || true; } | grep -o 'logical decoding requires'
psql -X -d postgres -Atc "SELECT 'wal_level=' || current_setting('wal_level')"
# oczekiwane: logical decoding requires
# oczekiwane: wal_level=replica
```

Podgląd zmian w bazie projektu przez minutę (ilustracja, wartości ze zlecenia; po pracy `--drop-slot`):

```bash
timeout 60 pg_recvlogical -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep \
  -S podglad --create-slot --if-not-exists --start -o skip-empty-xacts=1 -f /danaco-nexus/danaco-projects/sklep/zmiany.txt
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny z dekodowaniem: `start KATALOG PORT -c wal_level=logical`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-recvlogical` · danaco-id-0175 · plik `SKILL.md`
