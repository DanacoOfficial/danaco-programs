---
name: pg-basebackup
description: "Tworzy fizyczną kopię całego klastra PostgreSQL 18.6 z działającego serwera przez protokół replikacji: katalog gotowy do startu (-Fp) albo tar ze skompresowaniem (-Ft -Z), z WAL potrzebnym do spójności (-X stream), z manifestem do weryfikacji, kopię przyrostową względem poprzedniej (-i manifest, wymaga summarize_wal=on) i replikę z konfiguracją (-R). Używaj zawsze, gdy zlecenie brzmi: pełna kopia klastra przed dużą zmianą, kopia przyrostowa bazy, załóż replikę standby, podstawa do odtwarzania na punkt w czasie, albo gdy pg_basebackup czeka minutami, zgłasza incremental backups cannot be taken lub katalog niepusty. Kopię jednej bazy robi pg_dump, sprawdza pg_verifybackup, łańcuch przyrostów składa pg_combinebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0164
  program: pg_basebackup
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_basebackup

`pg_basebackup` (PostgreSQL 18.6) kopiuje pliki klastra z działającego serwera przez połączenie replikacyjne
i dołącza zapis WAL z czasu kopiowania, dzięki czemu kopia startuje jako spójny klaster. Obok danych zapisuje
`backup_manifest` (lista plików z sumami kontrolnymi) — podstawę dla `pg_verifybackup`, kopii przyrostowych
i `pg_combinebackup`.

## Kiedy pg_basebackup, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kopia całego klastra, szybki powrót, ta sama wersja główna | `pg_basebackup` |
| kopia przyrostowa względem poprzedniej | `pg_basebackup -i POPRZEDNIA/backup_manifest` |
| replika (standby) | `pg_basebackup -R` |
| kopia jednej bazy, przenośna między wersjami | `pg_dump -Fc` |
| sprawdzenie kopii | `pg_verifybackup` |
| złożenie pełnej kopii z łańcucha przyrostów | `pg_combinebackup` |
| ciągłe archiwum WAL do odtwarzania na punkt w czasie | `pg_receivewal` |

## Składnia

```bash
pg_basebackup -h KATALOG_GNIAZDA -p PORT -U ROLA -D KATALOG_KOPII -c fast -X stream -P
pg_basebackup -h KATALOG_GNIAZDA -p PORT -D KATALOG_PRZYROSTU -c fast -i KATALOG_POPRZEDNIEJ/backup_manifest
pg_basebackup -h KATALOG_GNIAZDA -p PORT -D KATALOG_KOPII -Ft -Z zstd -c fast
```

| Opcja | Znaczenie |
|---|---|
| `-D` | katalog docelowy, pusty albo nieistniejący |
| `-Fp` / `-Ft` | katalog gotowy do startu / pliki tar (`base.tar`, `pg_wal.tar`) |
| `-X stream` / `fetch` / `none` | WAL przesyłany równolegle / pobierany na końcu / bez WAL (wtedy potrzebne archiwum) |
| `-c fast` | natychmiastowy punkt kontrolny; bez tego kopia czeka na zaplanowany |
| `-i MANIFEST` | kopia przyrostowa; serwer musi mieć `summarize_wal = on` |
| `-R` | zapisz `standby.signal` i `primary_conninfo` — kopia startuje jako replika |
| `-Z gzip`, `-Z zstd:5` | kompresja kopii tar |
| `-S SLOT -C` | użyj (i utwórz) slotu replikacji, żeby serwer nie usunął WAL w trakcie |
| `-r 50M`, `-P` | limit przepustowości / postęp |

## Zasady i pułapki

- Bez `-c fast` program czeka na zaplanowany punkt kontrolny (`checkpoint_timeout`, domyślnie 5 min) i wygląda
  na zawieszony.
- Kopia przyrostowa wymaga `summarize_wal = on` na serwerze od chwili kopii bazowej; inaczej
  `incremental backups cannot be taken unless WAL summarization is enabled`. Przyrostu nie uruchomisz
  bezpośrednio — najpierw `pg_combinebackup`.
- Katalog `-D` musi być pusty; przy błędzie program usuwa częściową kopię (chyba że `-n`).
- Rola potrzebuje atrybutu `REPLICATION` i wpisu `replication` w `pg_hba.conf` (klaster z `initdb` ma go dla
  połączeń lokalnych).
- Kopia zawiera `postgresql.conf` i `pg_hba.conf` źródła: przed startem kopii na tym samym serwerze zmień port
  i katalog gniazda (`pg_ctl -o "-p … -k …"`), inaczej zderzy się z oryginałem.
- Gniazdo trzymane w katalogu danych trafia do kopii jako plik specjalny i daje ostrzeżenia — trzymaj je obok.
- Kopia ma wielkość klastra: sprawdź miejsce (`df -h`) i zapisuj ją w katalogu projektu, nie w `~`.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`; dodatkowe parametry trafiają do `initdb -c`) i zatrzymują go
pułapką `trap` także po błędzie.

Pełna kopia z WAL, weryfikacja manifestu i start kopii na innym porcie:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17441
trap 'pg_ctl -D kopia -m fast stop > /dev/null 2>&1; sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17441 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 1000) AS id"
pg_basebackup -D kopia -c fast -X stream
grep -o 'BACKUP METHOD: streamed' kopia/backup_label
pg_verifybackup kopia
pg_ctl -D kopia -l kopia.log -o "-p 17442 -k $PWD -h ''" -w start > /dev/null
echo "wiersze=$(psql -X -p 17442 -d postgres -Atc 'SELECT count(*) FROM t')"
# oczekiwane: BACKUP METHOD: streamed
# oczekiwane: backup successfully verified
# oczekiwane: wiersze=1000
```

Kopia przyrostowa (`summarize_wal = on`), złożenie łańcucha i odczyt danych po złożeniu:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17443 -c summarize_wal=on
trap 'pg_ctl -D odtworzona -m fast stop > /dev/null 2>&1; sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17443 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 1000) AS id"
pg_basebackup -D pelna -c fast
psql -X -q -d postgres -c "INSERT INTO t SELECT generate_series(1001, 1500)"
pg_basebackup -D przyrost -c fast -i pelna/backup_manifest
pg_combinebackup -o odtworzona pelna przyrost
pg_ctl -D odtworzona -l odtworzona.log -o "-p 17444 -k $PWD -h ''" -w start > /dev/null
echo "wiersze=$(psql -X -p 17444 -d postgres -Atc 'SELECT count(*) FROM t')"
# oczekiwane: wiersze=1500
```

Typowe odmowy, kopia tar skompresowana i replika z `-R`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17445
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17445 PGUSER=admin
pg_basebackup -D replika -c fast -R
ls replika/standby.signal && grep -c 'primary_conninfo' replika/postgresql.auto.conf
{ pg_basebackup -D replika -c fast 2>&1 || true; } | grep -o 'exists but is not empty'
{ pg_basebackup -D przyrost -c fast -i replika/backup_manifest 2>&1 || true; } | grep -o 'unless WAL summarization is enabled'
pg_basebackup -D tar -Ft -Z gzip -X fetch -c fast && ls tar
# oczekiwane: replika/standby.signal
# oczekiwane: exists but is not empty
# oczekiwane: unless WAL summarization is enabled
# oczekiwane: base.tar.gz
```

Kopia klastra projektu (ilustracja, wartości ze zlecenia):

```bash
pg_basebackup -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -c fast -X stream -P \
  -D /danaco-nexus/danaco-projects/sklep/kopie/fizyczna-2026-10-10
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster źródłowy do próby kopii: `start KATALOG PORT [OPCJE_INITDB]` (np. `-c summarize_wal=on`), `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-basebackup` · danaco-id-0164 · plik `SKILL.md`
