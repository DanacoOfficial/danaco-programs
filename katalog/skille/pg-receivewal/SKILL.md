---
name: pg-receivewal
description: "Odbiera strumień WAL z serwera PostgreSQL 18.6 protokołem replikacji i zapisuje kolejne segmenty do katalogu archiwum (ciągłe archiwum do odtwarzania na punkt w czasie, PITR), z kompresją (-Z gzip, lz4), przez slot replikacji (-S, --create-slot, --drop-slot), do zadanej pozycji (-E) albo bez końca. Używaj zawsze, gdy zlecenie brzmi: archiwizuj WAL na innym dysku, przygotuj odtwarzanie na punkt w czasie, archiwum WAL bez archive_command, sprawdź, czy archiwum nadąża, albo gdy pg_receivewal zostawia pliki .partial, nie kończy pracy lub slot zapełnia dysk. Kopię bazową robi pg_basebackup, strumień zmian wierszy pg_recvlogical, sprzątanie archiwum pg_archivecleanup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0174
  program: pg_receivewal
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_receivewal

`pg_receivewal` (PostgreSQL 18.6) łączy się z serwerem jak replika i zapisuje strumień WAL do plików segmentów
w katalogu `-D`. Bieżący, niezamknięty segment ma końcówkę `.partial` i dostaje docelową nazwę po zapełnieniu.
Razem z kopią bazową `pg_basebackup` tworzy archiwum pozwalające odtworzyć klaster na dowolną chwilę.

## Kiedy pg_receivewal, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ciągłe archiwum WAL na innym dysku, odtwarzanie na punkt w czasie | `pg_receivewal` ze slotem |
| kopia bazowa, od której zaczyna się odtwarzanie | `pg_basebackup` |
| zmiany wierszy (INSERT, UPDATE, DELETE) dla aplikacji | `pg_recvlogical` |
| usuwanie starych segmentów z archiwum | `pg_archivecleanup` |
| podgląd rekordów w segmencie | `pg_waldump` |

## Składnia

```bash
pg_receivewal -h KATALOG_GNIAZDA -p PORT -U ROLA -S SLOT --create-slot         # raz: utwórz slot
pg_receivewal -h KATALOG_GNIAZDA -p PORT -U ROLA -D KATALOG_ARCHIWUM -S SLOT -Z gzip -v
pg_receivewal -h KATALOG_GNIAZDA -p PORT -S SLOT --drop-slot                   # koniec archiwizacji
```

| Opcja | Znaczenie |
|---|---|
| `-D KATALOG` | katalog archiwum (musi istnieć) |
| `-S SLOT`, `--create-slot`, `--drop-slot` | slot fizyczny: serwer trzyma WAL, dopóki nie zostanie odebrany |
| `-E LSN` | zakończ po osiągnięciu pozycji (do skryptów i prób) |
| `-Z gzip`, `-Z lz4` | kompresja segmentów (`.gz`, `.lz4`) |
| `--synchronous` | zapisuj i potwierdzaj każdą porcję od razu (replika synchroniczna) |
| `-n` | nie ponawiaj połączenia po błędzie |
| `-s S`, `-v` | odstęp raportów stanu / komunikaty o segmentach |

Start: ostatni segment w katalogu, a gdy katalog pusty — pozycja slotu albo bieżąca pozycja serwera.

## Zasady i pułapki

- Program działa bez końca: uruchamiaj go jako usługę albo w tle, a w próbach i skryptach z `-E` albo `timeout`.
- Bez slotu serwer może usunąć WAL, zanim zostanie odebrany, i w archiwum powstanie dziura. Slot z kolei
  trzyma WAL na dysku klastra bez limitu, gdy archiwizacja stoi — pilnuj `pg_replication_slots` i usuwaj
  nieużywany slot (`--drop-slot`), albo ustaw `max_slot_wal_keep_size`.
- Slot utworzony `--create-slot` rezerwuje WAL dopiero przy pierwszym połączeniu. Żeby archiwum objęło WAL
  od chwili utworzenia slotu, utwórz go w SQL z rezerwacją: `pg_create_physical_replication_slot('slot', true)`.
- `.partial` to normalny stan bieżącego segmentu. Przy odtwarzaniu skopiuj go bez końcówki dopiero wtedy,
  gdy jest ostatnim dostępnym.
- Rola potrzebuje atrybutu `REPLICATION` i wpisu `replication` w `pg_hba.conf`.
- Archiwum trzymaj na innym dysku niż klaster i sprawdzaj miejsce; stare segmenty sprzątaj `pg_archivecleanup`
  do granicy najstarszej potrzebnej kopii bazowej.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Archiwum ze slotem rezerwującym WAL, zakończone na zadanej pozycji:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17481
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17481 PGUSER=admin
mkdir archiwum
psql -X -q -d postgres -Atc "SELECT pg_create_physical_replication_slot('archiwum', true)" > /dev/null
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 300000) AS id"
KONIEC=$(psql -X -d postgres -Atc "SELECT pg_switch_wal()")
psql -X -q -d postgres -c "CREATE TABLE u (id int)"
timeout 60 pg_receivewal -D archiwum -S archiwum -E "$KONIEC"
ls archiwum
# oczekiwane: 000000010000000000000001
# oczekiwane: 000000010000000000000002.partial
```

Kompresja segmentów i stan slotu po zakończeniu; usunięcie slotu:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17482
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17482 PGUSER=admin
mkdir archiwum
psql -X -q -d postgres -Atc "SELECT pg_create_physical_replication_slot('archiwum', true)" > /dev/null
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 300000) AS id"
KONIEC=$(psql -X -d postgres -Atc "SELECT pg_switch_wal()")
psql -X -q -d postgres -c "CREATE TABLE u (id int)"
timeout 60 pg_receivewal -D archiwum -S archiwum -E "$KONIEC" -Z gzip
ls archiwum | grep -c '\.gz$'
psql -X -d postgres -Atc "SELECT 'slot=' || slot_name || ' aktywny=' || active FROM pg_replication_slots"
pg_receivewal -S archiwum --drop-slot
echo "sloty=$(psql -X -d postgres -Atc 'SELECT count(*) FROM pg_replication_slots')"
# oczekiwane: slot=archiwum aktywny=f
# oczekiwane: sloty=0
```

Brak katalogu archiwum i slot `--create-slot` bez rezerwacji (start od bieżącej pozycji):

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17483
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17483 PGUSER=admin
{ pg_receivewal -D nie_ma -n 2>&1 || true; } | grep -o 'could not open directory'
pg_receivewal -S zwykly --create-slot
psql -X -d postgres -Atc "SELECT 'restart_lsn=' || coalesce(restart_lsn::text, 'brak') FROM pg_replication_slots"
pg_receivewal -S zwykly --drop-slot
# oczekiwane: could not open directory
# oczekiwane: restart_lsn=brak
```

Archiwum projektu jako proces w tle (ilustracja, wartości ze zlecenia; zatrzymanie sygnałem `TERM`):

```bash
pg_receivewal -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin \
  -D /danaco-nexus/danaco-projects/sklep/archiwum-wal -S archiwum -Z gzip -v \
  >> /danaco-nexus/danaco-projects/sklep/archiwum-wal.log 2>&1 &
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny jako źródło WAL: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-receivewal` · danaco-id-0174 · plik `SKILL.md`
