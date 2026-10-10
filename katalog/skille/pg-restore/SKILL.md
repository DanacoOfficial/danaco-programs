---
name: pg-restore
description: "Odtwarza bazę PostgreSQL 18.6 z archiwum pg_dump (-Fc, katalog -Fd, -Ft): w całości albo wybiórczo (tabela -t, schemat -n, spis -L po edycji listy -l), równolegle (-j), z czyszczeniem obiektów (--clean --if-exists), bez właścicieli (-O) i w jednej transakcji (-1); -f - zamienia archiwum na SQL. Używaj zawsze, gdy zlecenie brzmi: odtwórz bazę z kopii .dump, przywróć jedną tabelę z kopii, co jest w pliku kopii, przenieś bazę do innego klastra, sprawdź kopię próbnym odtworzeniem, albo gdy pg_restore zgłasza role does not exist, already exists lub errors ignored on restore. Zrzut w czystym SQL odtwarza psql, zrzut tworzy pg_dump, fizyczną kopię klastra pg_basebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0177
  program: pg_restore
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_restore

`pg_restore` (PostgreSQL 18.6) czyta archiwum utworzone przez `pg_dump -Fc`, `-Fd` albo `-Ft` i odtwarza je do
bazy (`-d`) albo wypisuje jako SQL (`-f`). Archiwum ma spis treści (TOC), więc można wybrać obiekty i odtwarzać
równolegle — tego nie da zrzut w czystym SQL.

## Kiedy pg_restore, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| odtworzenie archiwum `-Fc`/`-Fd`/`-Ft`, całość lub wybór obiektów | `pg_restore` |
| odtworzenie zrzutu SQL (`pg_dump -Fp`, `pg_dumpall`) | `psql -X -v ON_ERROR_STOP=1 -1 -f` |
| role i uprawnienia globalne przed odtworzeniem bazy | `psql -f role.sql` ze zrzutu `pg_dumpall -g` |
| nowa pusta baza docelowa | `createdb` (albo `pg_restore -C -d postgres`) |
| powrót całego klastra z kopii fizycznej | `pg_basebackup`, `pg_combinebackup` |

## Składnia

```bash
pg_restore -h KATALOG_GNIAZDA -p PORT -U ROLA -d BAZA -j 4 -O --clean --if-exists ARCHIWUM
pg_restore -l ARCHIWUM > spis.txt          # spis treści do przejrzenia lub edycji
pg_restore -f - ARCHIWUM                   # archiwum jako SQL na wyjście
```

| Opcja | Znaczenie |
|---|---|
| `-d BAZA` | odtwarzaj do bazy; bez `-d` program tylko wypisuje SQL |
| `-C` | utwórz bazę z archiwum (wtedy `-d postgres` służy tylko do połączenia) |
| `-j N` | równolegle, tylko z pliku `-Fc` lub katalogu `-Fd` |
| `-t TABELA`, `-n SCHEMAT` | wybrane obiekty (`-t` nie odtwarza indeksów i ograniczeń z innych pozycji spisu) |
| `-l`, `-L PLIK` | wypisz spis / odtwarzaj według zredagowanego spisu (wiersze z `;` na początku są pomijane) |
| `--clean --if-exists` | usuń obiekty przed odtworzeniem bez błędów, gdy ich nie ma |
| `-O`, `-x` | bez właścicieli / bez uprawnień — odtworzenie do innego klastra |
| `-1`, `-e` | jedna transakcja / przerwij na pierwszym błędzie |
| `-a`, `-s` | tylko dane / tylko schemat |

## Zasady i pułapki

- Domyślnie błędy nie przerywają pracy: program wypisuje `errors ignored on restore: N` i kończy się kodem 1,
  a baza zostaje częściowo odtworzona. W skryptach używaj `-e` (albo `-1`) i sprawdzaj kod wyjścia.
- Archiwum pamięta właścicieli. W klastrze bez tych ról `ALTER TABLE … OWNER TO` kończy się `role "…" does not
  exist` — odtwórz najpierw role (`pg_dumpall -g`) albo dodaj `-O` (właścicielem zostaje rola odtwarzająca).
- `--clean` bez `--if-exists` w pustej bazie daje błędy `does not exist`; obie opcje podawaj razem.
- Odtwarzanie do bazy z istniejącymi obiektami bez `--clean` kończy się `already exists`.
- `-j` przyspiesza duże bazy (dane i indeksy równolegle), ale nie działa z `-1` ani z archiwum ze strumienia.
- Zrzutu w czystym SQL `pg_restore` nie czyta (`input file appears to be a text format dump`) — użyj `psql`.
- Po odtworzeniu porównaj liczby wierszy kluczowych tabel ze źródłem i wykonaj `ANALYZE`
  (`vacuumdb -Z`), bo statystyki planisty mogą być niepełne.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Archiwum z właścicielem, którego nie ma w klastrze docelowym: błędy bez `-O`, czyste odtworzenie z `-O`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17421
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17421 PGUSER=admin
psql -X -q -d postgres -c "CREATE ROLE sklep_app LOGIN" -c "CREATE DATABASE sklep OWNER sklep_app"
psql -X -q -U sklep_app -d sklep -c "CREATE TABLE klienci AS SELECT generate_series(1, 100) AS id"
pg_dump -d sklep -Fc -f sklep.dump
psql -X -q -d postgres -c "DROP DATABASE sklep" -c "DROP ROLE sklep_app"
createdb proba1 && createdb proba2
{ pg_restore -d proba1 sklep.dump 2>&1 || true; } | grep -o 'role "sklep_app" does not exist' | head -1
pg_restore -d proba2 -O sklep.dump && echo "kod=$?"
echo "wiersze=$(psql -X -d proba2 -Atc 'SELECT count(*) FROM klienci')"
# oczekiwane: role "sklep_app" does not exist
# oczekiwane: kod=0
# oczekiwane: wiersze=100
```

Wybiórcze odtworzenie przez zredagowany spis `-L` i przywrócenie jednej tabeli `--clean --if-exists -t`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17422
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17422 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "CREATE TABLE klienci AS SELECT generate_series(1, 100) AS id" \
  -c "CREATE TABLE logi AS SELECT generate_series(1, 50) AS id"
pg_dump -d sklep -Fc -f sklep.dump
pg_restore -l sklep.dump | grep -v ' logi ' > spis.txt
createdb bez_logow && pg_restore -d bez_logow -L spis.txt sklep.dump
psql -X -d bez_logow -Atc "SELECT 'tabele=' || string_agg(tablename, ',') FROM pg_tables WHERE schemaname = 'public'"
psql -X -q -d sklep -c "DELETE FROM klienci WHERE id > 10"
pg_restore -d sklep --clean --if-exists -t klienci sklep.dump
echo "klienci=$(psql -X -d sklep -Atc 'SELECT count(*) FROM klienci')"
# oczekiwane: tabele=klienci
# oczekiwane: klienci=100
```

Przerwanie na pierwszym błędzie (`-e`), archiwum jako SQL (`-f -`) i odtwarzanie równoległe:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17423
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17423 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "CREATE TABLE a AS SELECT generate_series(1, 1000) AS id" \
  -c "CREATE TABLE b AS SELECT generate_series(1, 1000) AS id"
pg_dump -d sklep -Fc -f sklep.dump
pg_restore -f - sklep.dump | grep -c '^CREATE TABLE'
pg_restore -d sklep -e sklep.dump > /dev/null 2>&1 || echo "e: kod $?"
createdb rownolegle
pg_restore -d rownolegle -j 2 sklep.dump
echo "razem=$(psql -X -d rownolegle -Atc 'SELECT (SELECT count(*) FROM a) + (SELECT count(*) FROM b)')"
# oczekiwane: 2
# oczekiwane: e: kod 1
# oczekiwane: razem=2000
```

Odtworzenie kopii do klastra projektu (ilustracja, wartości ze zlecenia; role wcześniej z `pg_dumpall -g`):

```bash
pg_restore -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep --clean --if-exists -j 4 -e \
  /danaco-nexus/danaco-projects/sklep/kopie/sklep-2026-10-10.dump
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy kopię trzeba sprawdzić próbnym odtworzeniem na osobnym klastrze: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-restore` · danaco-id-0177 · plik `SKILL.md`
