---
name: vacuumdb
description: "VACUUM i ANALYZE PostgreSQL 18.6 z wiersza poleceń: usuwa martwe wiersze po UPDATE i DELETE, odświeża statystyki planisty (-z, --analyze-only, --analyze-in-stages, --missing-stats-only), dla tabeli (-t), schematu (-n), bazy albo wszystkich baz (-a), równolegle (-j); --full przepisuje tabelę i oddaje miejsce systemowi. Używaj, gdy po dużym imporcie albo pg_upgrade zapytania zwolniły przez brak statystyk, gdy tabela rośnie mimo usuwania wierszy, przed testem wydajności, przy konserwacji bazy klienta. Rozdęte indeksy to reindexdb, osierocone duże obiekty vacuumlo, porządek po indeksie clusterdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0232
  program: vacuumdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# vacuumdb

`vacuumdb` (PostgreSQL 18.6) wysyła `VACUUM` i `ANALYZE` dla wybranego zakresu. `VACUUM` oznacza miejsce po
martwych wierszach jako wolne do ponownego użycia, `ANALYZE` zbiera statystyki, z których planista wybiera
plany zapytań. Połączenie z klastrem (gniazdo, port, `PGHOST`) działa jak w `psql` (skill psql).

## Kiedy vacuumdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| statystyki po dużym imporcie | `vacuumdb -Z -t tabela` |
| statystyki całego klastra po `pg_upgrade` | `vacuumdb -a --analyze-in-stages` |
| porządki po masowym `UPDATE` lub `DELETE` | `vacuumdb -z -t tabela` |
| oddanie miejsca systemowi plików | `vacuumdb --full` w oknie serwisowym |
| rozdęty indeks | `reindexdb` |
| osierocone duże obiekty (`pg_largeobject`) | `vacuumlo` |
| fizyczny porządek tabeli po indeksie | `clusterdb` |

## Składnia

```bash
vacuumdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -z -j 4
vacuumdb -d sklep -Z -t zamowienia -t klienci      # tylko statystyki dwóch tabel
vacuumdb -a --analyze-in-stages                    # po pg_upgrade
```

| Opcja | Znaczenie |
|---|---|
| `-d BAZA`, `-a` | baza albo wszystkie bazy |
| `-t 'TABELA[(kolumny)]'`, `-n`, `-N` | tabela (można powtarzać), schemat, wykluczony schemat |
| `-z` | VACUUM i ANALYZE |
| `-Z` | tylko ANALYZE |
| `--analyze-in-stages` | ANALYZE w trzech przebiegach (szybkie przybliżone statystyki, potem pełne) |
| `--missing-stats-only` | razem z `-Z` lub `--analyze-in-stages`: tylko tabele bez statystyk |
| `-f` | VACUUM FULL: przepisanie tabeli, blokada wyłączna |
| `-F` | zamrożenie identyfikatorów transakcji |
| `-j N`, `-P N` | N połączeń, N procesów pomocniczych dla indeksów jednej tabeli |
| `--skip-locked` | pomija tabele zablokowane przez inne sesje |
| `-e`, `-v`, `-q` | wysyłane polecenia, szczegóły, cisza |

## Zasady i pułapki

1. **Zwykły VACUUM nie zmniejsza pliku tabeli** (poza pustymi stronami na końcu). Miejsce wraca do tabeli, nie
   do systemu plików (przepis 3). Plik zmniejsza dopiero `--full`.
2. **`--full` zakłada blokadę `ACCESS EXCLUSIVE`** na czas przepisania i potrzebuje miejsca na drugą kopię
   tabeli. Na produkcji tylko w oknie serwisowym, i zwykle niepotrzebny.
3. **Samo VACUUM nie odświeża statystyk.** Po imporcie albo `pg_upgrade` dodaj `-z` albo użyj `-Z`, inaczej
   planista zgaduje i wybiera złe plany.
4. **Długie transakcje blokują sprzątanie.** Wiersze widoczne dla otwartej transakcji (`idle in transaction`)
   nie mogą zostać usunięte; `n_dead_tup` nie spada, dopóki jej nie zakończysz.
5. **`-j N` otwiera N połączeń**; sprawdź wolne `max_connections`.
6. Bez `-h KATALOG_GNIAZDA -p PORT` łączy się z `/var/run/postgresql`, a nie z klastrem projektu.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` z wyłączonym autovacuum (żeby wynik nie zależał od
pracy w tle), `trap` zatrzymuje go na końcu. `scripts/przygotuj-tabele.sql` tworzy tabelę `t`
(100 000 wierszy), usuwa 90% wierszy rozproszonych po całej tabeli i wymusza zapis statystyk aktywności.

### Przepis 1: martwe wiersze i statystyki po masowym DELETE

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17325 "-c autovacuum=off"
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17325 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-tabele.sql
psql -X -At -d sklep -c "select 'martwe przed: ' || n_dead_tup from pg_stat_user_tables where relname = 't'"
vacuumdb -d sklep -t t -z
psql -X -At -d sklep -c "select 'martwe po: ' || n_dead_tup || ', analyze: ' || (last_analyze is not null) from pg_stat_user_tables where relname = 't'"
# limit: 300
# oczekiwane: martwe przed: 90000
# oczekiwane: martwe po: 0, analyze: true
```

### Przepis 2: statystyki tylko tam, gdzie ich brak

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17326 "-c autovacuum=off"
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17326 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-tabele.sql -c "analyze t" -c "create table nowa as select 1 as a"
vacuumdb -e -d sklep -Z --missing-stats-only | grep 'ANALYZE public'
# limit: 300
# oczekiwane: ANALYZE public.nowa;
```

Tabela `t` ma już statystyki, więc `--missing-stats-only` analizuje tylko `nowa`. To skraca pracę po imporcie
części tabel albo po przywróceniu kopii.

### Przepis 3: zwykły VACUUM a VACUUM FULL

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17327 "-c autovacuum=off"
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17327 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-tabele.sql
r0=$(psql -X -At -d sklep -c "select pg_relation_size('t')")
vacuumdb -q -d sklep -t t; r1=$(psql -X -At -d sklep -c "select pg_relation_size('t')")
vacuumdb -q -d sklep -t t --full; r2=$(psql -X -At -d sklep -c "select pg_relation_size('t')")
[ "$r1" = "$r0" ] && echo vacuum: plik bez zmian; [ "$r2" -lt "$r1" ] && echo full: plik mniejszy
# limit: 300
# oczekiwane: vacuum: plik bez zmian
# oczekiwane: full: plik mniejszy
```

Sprawdzone 2026-10-10: 6 832 128 bajtów po zwykłym VACUUM, 688 128 po `--full`.

### Przepis 4: statystyki całego klastra projektu po aktualizacji

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu /danaco-nexus/danaco-projects/sklep/pg po pg_upgrade; przetwarza wszystkie bazy
vacuumdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -a --analyze-in-stages -j 2
```

## Weryfikacja

- `select relname, n_dead_tup, last_vacuum, last_analyze from pg_stat_user_tables` po pracy.
- Rozmiar tabeli `pg_relation_size` przed i po (przy `--full`).
- Kod wyjścia 0; przy `--skip-locked` sprawdź, czy żadna ważna tabela nie została pominięta.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–3); czwarty argument przekazuje opcje serwera |
| `scripts/przygotuj-tabele.sql` | gdy potrzebujesz tabeli z martwymi wierszami do próby (przepisy 1–3) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vacuumdb` · danaco-id-0232 · plik `SKILL.md`
