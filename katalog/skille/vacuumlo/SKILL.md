---
name: vacuumlo
description: "Usuwa z baz PostgreSQL 18.6 osierocone duże obiekty (large objects w pg_largeobject), na które nie wskazuje żadna kolumna typu oid ani lo; -n pokazuje bez usuwania, co zostałoby skasowane, -l dzieli usuwanie na transakcje. Używaj, gdy baza rośnie, choć aplikacja usuwa pliki zapisane jako large objects (lo_import, lo_from_bytea, sterowniki JDBC i .NET), przy sprzątaniu po aplikacji albo migracji, gdy trzeba policzyć nieużywane obiekty. Zawsze zacznij od -n -v: identyfikatory trzymane w kolumnie int, bigint albo text są niewidoczne i ich obiekty zostaną usunięte. Martwe wiersze zwykłych tabel to vacuumdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0233
  program: vacuumlo
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# vacuumlo

`vacuumlo` (PostgreSQL 18.6, contrib) zbiera identyfikatory wszystkich dużych obiektów bazy, odejmuje te, które
występują w kolumnach typu `oid` lub `lo` dowolnej tabeli użytkownika, a resztę usuwa przez `lo_unlink`.
Połączenie z klastrem (gniazdo, port, `PGHOST`) działa jak w `psql` (skill psql); nazwa bazy jest argumentem
na końcu.

## Kiedy vacuumlo, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| osierocone large objects po usuniętych wierszach | `vacuumlo` |
| ile large objects jest nieużywanych | `vacuumlo -n -v` |
| martwe wiersze i statystyki zwykłych tabel | `vacuumdb` |
| pliki trzymane w kolumnie `bytea` | `vacuumdb` (large objects nie biorą udziału) |
| automatyczne usuwanie obiektu przy usunięciu wiersza | wyzwalacz `lo_manage` z rozszerzenia `lo` w `psql` |

## Składnia

```bash
vacuumlo -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -n -v sklep   # tylko podgląd
vacuumlo -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -v -l 1000 sklep
```

| Opcja | Znaczenie |
|---|---|
| `-n` | podgląd: wypisuje, co zostałoby usunięte, nic nie usuwa |
| `-v` | wypisuje sprawdzane kolumny i usuwane identyfikatory |
| `-l N` | zatwierdza transakcję co N usuniętych obiektów (duże ilości, limit blokad) |
| `-h`, `-p`, `-U` | katalog gniazda, port, rola |

## Zasady i pułapki

1. **Widzi tylko kolumny typu `oid` i `lo`.** Aplikacja, która trzyma identyfikator obiektu w kolumnie `int`,
   `bigint` albo `text`, straci wszystkie swoje pliki (przepis 3). Przed usunięciem zawsze `-n -v` i sprawdź,
   które kolumny program przegląda (`Checking ... in ...`).
2. **Odwołania spoza bazy też są niewidoczne**: identyfikator zapisany w pliku konfiguracyjnym, w innej bazie
   albo w pamięci podręcznej aplikacji nie chroni obiektu.
3. **Miejsce na dysku nie wraca od razu.** Usunięte strony zostają w `pg_largeobject` jako martwe wiersze; po
   `vacuumlo` wykonaj `VACUUM pg_largeobject` (albo poczekaj na autovacuum).
4. **Tysiące obiektów w jednej transakcji** mogą przekroczyć `max_locks_per_transaction`; użyj `-l 1000`.
5. Rola musi mieć prawo usuwania obiektów (właściciel obiektów albo superużytkownik).

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`),
`trap` zatrzymuje go na końcu. `scripts/przygotuj-obiekty.sql` tworzy tabelę `pliki` z umową zapisaną jako
duży obiekt (kolumna `oid`) i jeden obiekt osierocony.

### Przepis 1: podgląd bez usuwania

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17330
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17330 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-obiekty.sql
vacuumlo -n -v sklep
psql -X -At -d sklep -c "select 'obiektow: ' || count(*) from pg_largeobject_metadata"
# limit: 300
# oczekiwane: Would remove 1 large objects from database "sklep".
# oczekiwane: obiektow: 2
```

### Przepis 2: usunięcie osieroconego obiektu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17331
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17331 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-obiekty.sql
vacuumlo -v sklep
psql -X -At -d sklep -c "select 'obiektow: ' || count(*) from pg_largeobject_metadata"
psql -X -At -d sklep -c "select convert_from(lo_get(dane), 'UTF8') from pliki"
psql -X -q -d sklep -c "vacuum pg_largeobject"
# limit: 300
# oczekiwane: Successfully removed 1 large objects from database "sklep".
# oczekiwane: obiektow: 1
# oczekiwane: treść umowy
```

### Przepis 3: identyfikator w kolumnie bigint nie chroni obiektu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17332
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17332 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "create table zalaczniki (id bigint)" -c "insert into zalaczniki select lo_from_bytea(0, 'faktura')"
vacuumlo -v sklep
psql -X -At -d sklep -c "select lo_get(id) from zalaczniki" 2>&1 || true
# limit: 300
# oczekiwane: Successfully removed 1 large objects
# oczekiwane: does not exist
```

Obiekt faktury był używany, ale `vacuumlo` nie sprawdza kolumn `bigint`, więc go usunął. W takiej bazie zmień
typ kolumny na `oid` (albo `lo`) przed sprzątaniem.

### Przepis 4: sprzątanie bazy projektu partiami

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu /danaco-nexus/danaco-projects/sklep/pg i wcześniejszego przeglądu wyniku -n -v
vacuumlo -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -v -l 1000 sklep
```

## Weryfikacja

- Przed: `select count(*) from pg_largeobject_metadata` i wynik `-n -v`.
- Po: liczba obiektów mniejsza dokładnie o zgłoszoną liczbę, obiekty wskazywane przez aplikację czytelne
  (`lo_get`), `VACUUM pg_largeobject` wykonany.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–3); `stop KATALOG` go zatrzymuje |
| `scripts/przygotuj-obiekty.sql` | gdy potrzebujesz bazy z obiektem używanym i osieroconym (przepisy 1–2) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vacuumlo` · danaco-id-0233 · plik `SKILL.md`
