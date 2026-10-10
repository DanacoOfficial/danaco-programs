---
name: dropdb
description: "Nieodwracalnie usuwa bazę z klastra PostgreSQL 18.6 (DROP DATABASE): --if-exists bez błędu, gdy bazy nie ma, -f najpierw rozłącza aktywne sesje. Używaj zawsze, gdy zlecenie brzmi: usuń bazę testową, odtwórz bazę od zera przed pg_restore, posprzątaj bazy tymczasowe w skrypcie, albo gdy dropdb odmawia z powodu podłączonych sesji (being accessed by other users) lub trafia w zły klaster. Przed usunięciem cennej bazy zrób kopię pg_dump, bo nie ma kosza ani cofnięcia. Wyczyszczenie danych z zachowaniem bazy to TRUNCATE w psql, usunięcie roli to dropuser."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0128
  program: dropdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# dropdb

`dropdb` (PostgreSQL 18.6) wykonuje `DROP DATABASE`: usuwa bazę wraz z całą zawartością, od razu i bez
możliwości cofnięcia. Pliki bazy znikają z katalogu danych klastra — kosz serwera ich nie obejmuje.

## Kiedy dropdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| usunięcie całej bazy | `dropdb` (po kopii, jeśli baza jest cenna) |
| usunięcie danych z zachowaniem bazy, ról i ustawień | `TRUNCATE` albo `DROP SCHEMA … CASCADE` w `psql` |
| kopia przed usunięciem / odtworzenie | `pg_dump -Fc`, potem `createdb` i `pg_restore` |
| usunięcie roli właściciela | `dropuser` (po usunięciu albo przekazaniu jej baz) |
| usunięcie całego klastra próbnego | `pg_ctl stop`, potem katalog danych przez `rm` (do kosza) |

## Składnia

```bash
dropdb -h KATALOG_GNIAZDA -p PORT [--if-exists] [-f] [-e] NAZWA
```

| Opcja | Znaczenie |
|---|---|
| `--if-exists` | brak bazy nie jest błędem (kod 0) — do skryptów sprzątających |
| `-f`, `--force` | najpierw kończy sesje podłączone do bazy |
| `-i` | pyta o potwierdzenie (tylko w terminalu) |
| `-e` | wypisz wysłany SQL |
| `--maintenance-db=BAZA` | baza, przez którą się łączy (domyślnie `postgres`) |

## Zasady i pułapki

- Cel podawaj jawnie (`-h`, `-p` albo `PGHOST`, `PGPORT`) i sprawdź go wcześniej `psql -l` z tymi samymi
  parametrami — pomyłka klastra przy operacji nieodwracalnej jest najdroższym błędem.
- Gdy ktoś jest podłączony, serwer odmawia (`being accessed by other users`), żeby nie przerwać cudzej pracy.
  `-f` kończy te sesje bez ostrzeżenia — używaj go dla baz próbnych albo po uzgodnieniu z właścicielem aplikacji.
- Bez `--if-exists` brak bazy kończy się kodem 1, co przerywa skrypt z `set -e`.
- Nie da się usunąć bazy, z którą jest się połączonym, ani szablonów `template0`/`template1`.
- Kopia `pg_dump -Fc` przed usunięciem jest jedyną drogą powrotu; sprawdź ją `pg_restore -l`, zanim usuniesz bazę.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Usunięcie bazy i zachowanie `--if-exists`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17165
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17165 PGUSER=admin
createdb sklep_test
dropdb -e sklep_test
dropdb --if-exists sklep_test && echo "if-exists: kod 0"
{ dropdb sklep_test 2>&1 || true; } | grep -o 'database "sklep_test" does not exist'
# oczekiwane: DROP DATABASE sklep_test;
# oczekiwane: if-exists: kod 0
# oczekiwane: database "sklep_test" does not exist
```

Odmowa przy podłączonej sesji i usunięcie z `-f`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17166
trap 'kill "$sesja" 2>/dev/null || true; sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17166 PGUSER=admin
createdb sklep_test
psql -X -d sklep_test -c "SELECT pg_sleep(60)" > /dev/null 2>&1 &
sesja=$!
until psql -X -d postgres -Atc "SELECT count(*) FROM pg_stat_activity WHERE datname = 'sklep_test'" | grep -qx 1; do sleep 0.2; done
{ dropdb sklep_test 2>&1 || true; } | grep -o 'is being accessed by other users'
dropdb -f sklep_test
echo "pozostalo=$(psql -X -d postgres -Atc "SELECT count(*) FROM pg_database WHERE datname = 'sklep_test'")"
# oczekiwane: is being accessed by other users
# oczekiwane: pozostalo=0
```

Kopia, usunięcie i odtworzenie od zera:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17167
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17167 PGUSER=admin
createdb sklep
psql -X -d sklep -qc "CREATE TABLE klienci AS SELECT g AS id, 'klient ' || g AS nazwa FROM generate_series(1, 300) g"
pg_dump -Fc -d sklep -f sklep.dump
pg_restore -l sklep.dump | grep -q 'TABLE public klienci'
dropdb sklep
createdb sklep
pg_restore -d sklep sklep.dump
echo "wiersze=$(psql -X -d sklep -Atc 'SELECT count(*) FROM klienci')"
# oczekiwane: wiersze=300
```

Usunięcie bazy w klastrze projektu (ilustracja, wartości ze zlecenia):

```bash
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -l
dropdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --if-exists sklep_test
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Kopie i odtwarzanie: skill `pg-dump` i skill `pg-restore`; sesje i blokady: skill `psql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropdb` · danaco-id-0128 · plik `SKILL.md`
