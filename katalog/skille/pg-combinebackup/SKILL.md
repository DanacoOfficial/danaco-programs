---
name: pg-combinebackup
description: "Składa pełną kopię klastra PostgreSQL 18.6 z kopii bazowej i kolejnych kopii przyrostowych pg_basebackup -i (format katalogowy) w nowy katalog gotowy do uruchomienia, z nowym manifestem; -n sprawdza łańcuch na sucho, -k linkuje, --clone klonuje pliki zamiast kopiować. Używaj zawsze, gdy zlecenie brzmi: odtwórz klaster z kopii przyrostowych, scal łańcuch kopii przyrostowych w jedną pełną, sprawdź, czy łańcuch kopii jest kompletny, albo gdy pg_combinebackup zgłasza błąd kolejności lub brakujące ogniwo (expected LSN, only the first backup should be a full backup). Kopie wykonuje pg_basebackup, sprawdza pg_verifybackup, uruchamia pg_ctl, odtworzenie z pg_dump to pg_restore."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0166
  program: pg_combinebackup
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_combinebackup

`pg_combinebackup` (PostgreSQL 18.6) odtwarza pełny katalog danych z łańcucha: kopia pełna, potem każda kopia
przyrostowa zrobiona względem poprzedniej (`pg_basebackup -i POPRZEDNIA/backup_manifest`). Kopii przyrostowej
nie da się uruchomić samodzielnie — zawiera tylko zmienione bloki — więc złożenie jest obowiązkowym krokiem
odtwarzania.

## Kiedy pg_combinebackup, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| odtworzenie klastra z kopii pełnej i przyrostowych | `pg_combinebackup` |
| wykonanie kopii pełnej lub przyrostowej | `pg_basebackup` (`-i` dla przyrostu) |
| sprawdzenie kopii przed i po złożeniu | `pg_verifybackup` |
| uruchomienie złożonej kopii | `pg_ctl` z innym portem i gniazdem |
| odtworzenie bazy z kopii logicznej | `pg_restore` |

## Składnia

```bash
pg_combinebackup -o KATALOG_WYNIKOWY PEŁNA PRZYROST1 PRZYROST2 ...
pg_combinebackup -n -o KATALOG_WYNIKOWY PEŁNA PRZYROST1 PRZYROST2   # tylko kontrola łańcucha
```

| Opcja | Znaczenie |
|---|---|
| `-o KATALOG` | katalog wyniku (nie może istnieć albo musi być pusty) |
| `-n` | na sucho: sprawdza kolejność i ciągłość, niczego nie zapisuje |
| `-k` / `--clone` / `--copy-file-range` | linkuj / klonuj (reflink) / kopiuj wywołaniem jądra zamiast zwykłego kopiowania |
| `-T STARY=NOWY` | przenieś tablespace przy składaniu |
| `--manifest-checksums=…`, `--no-manifest` | rodzaj sum w nowym manifeście / bez manifestu |

## Zasady i pułapki

- Katalogi podawaj od najstarszego: pełna, potem przyrosty w kolejności wykonania. Pominięte ogniwo daje
  `backup at "…" starts at LSN …, but expected …`, a pełna kopia nie na pierwszym miejscu —
  `only the first backup should be a full backup`.
- Działa tylko na kopiach katalogowych (`pg_basebackup -Fp`); kopie tar rozpakuj najpierw.
- Wynik zajmuje tyle co pełny klaster. Zacznij od `-n`, a potem sprawdź wynik `pg_verifybackup -n`.
- `-k` tworzy twarde dowiązania do plików kopii: zmiana katalogu wynikowego (start serwera zapisuje pliki)
  może uszkodzić kopie źródłowe. Program ostrzega o tym; do odtwarzania na żywo używaj kopiowania.
- Złożoną kopię uruchamiaj na innym porcie i gnieździe niż oryginał (`pg_ctl -o "-p … -k …"`): konfiguracja
  pochodzi ze źródła.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym z
`summarize_wal = on` (gniazdo w tym katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap`.

Łańcuch pełna + dwa przyrosty, złożenie, weryfikacja i start z odczytem danych:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17461 -c summarize_wal=on
trap 'pg_ctl -D wynik -m fast stop > /dev/null 2>&1; sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17461 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 100) AS id"
pg_basebackup -D pelna -c fast
psql -X -q -d postgres -c "INSERT INTO t SELECT generate_series(101, 200)"
pg_basebackup -D p1 -c fast -i pelna/backup_manifest
psql -X -q -d postgres -c "INSERT INTO t SELECT generate_series(201, 300)"
pg_basebackup -D p2 -c fast -i p1/backup_manifest
pg_combinebackup -o wynik pelna p1 p2 && pg_verifybackup -n wynik
pg_ctl -D wynik -l wynik.log -o "-p 17462 -k $PWD -h ''" -w start > /dev/null
echo "wiersze=$(psql -X -p 17462 -d postgres -Atc 'SELECT count(*) FROM t')"
# oczekiwane: backup successfully verified
# oczekiwane: wiersze=300
```

Kontrola łańcucha na sucho: pominięte ogniwo i zła kolejność:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17463 -c summarize_wal=on
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17463 PGUSER=admin
pg_basebackup -D pelna -c fast
pg_basebackup -D p1 -c fast -i pelna/backup_manifest
pg_basebackup -D p2 -c fast -i p1/backup_manifest
pg_combinebackup -n -o wynik pelna p1 p2 && echo "lancuch kompletny"
{ pg_combinebackup -n -o wynik pelna p2 2>&1 || true; } | grep -o 'but expected'
{ pg_combinebackup -n -o wynik p1 pelna 2>&1 || true; } | grep -o 'only the first backup should be a full backup'
test ! -e wynik && echo "nic nie zapisano"
# oczekiwane: lancuch kompletny
# oczekiwane: but expected
# oczekiwane: only the first backup should be a full backup
# oczekiwane: nic nie zapisano
```

Złożenie z dowiązaniami (`-k`) — szybkie, z ostrzeżeniem o wspólnych plikach:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17464 -c summarize_wal=on
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17464 PGUSER=admin
pg_basebackup -D pelna -c fast
pg_basebackup -D p1 -c fast -i pelna/backup_manifest
pg_combinebackup -k -o wynik pelna p1 2>&1 | grep -o 'might destructively modify input directories'
test "$(stat -c %i p1/PG_VERSION)" = "$(stat -c %i wynik/PG_VERSION)" && echo "ten sam plik"
# oczekiwane: might destructively modify input directories
# oczekiwane: ten sam plik
```

Odtworzenie klastra projektu z łańcucha (ilustracja, wartości ze zlecenia):

```bash
K=/danaco-nexus/danaco-projects/sklep/kopie
pg_combinebackup -o /danaco-nexus/danaco-projects/sklep/odtworzona $K/pelna-2026-10-05 $K/przyrost-2026-10-06 $K/przyrost-2026-10-07
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster źródłowy do próby łańcucha kopii: `start KATALOG PORT -c summarize_wal=on`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-combinebackup` · danaco-id-0166 · plik `SKILL.md`
