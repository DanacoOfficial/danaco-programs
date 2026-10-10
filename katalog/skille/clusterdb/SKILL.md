---
name: clusterdb
description: "Ponownie przepisuje tabele PostgreSQL 18.6 fizycznie w kolejności indeksu zapamiętanego wcześniej poleceniem CLUSTER tabela USING indeks (polecenie CLUSTER z wiersza poleceń, dla bazy, wybranych tabel albo całego klastra). Używaj zawsze, gdy zlecenie brzmi: odśwież kolejność tabel klastrowanych po indeksie, przyspiesz zapytania zakresowe po dużych zmianach danych, konserwacja bazy w oknie serwisowym, albo gdy clusterdb zgłasza there is no previously clustered index. Pierwsze ustawienie indeksu to CLUSTER w psql, odzysk miejsca i statystyki vacuumdb, przebudowa indeksów reindexdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0112
  program: clusterdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# clusterdb

`clusterdb` (PostgreSQL 18.6) wykonuje `CLUSTER` dla tabel, które mają zapamiętany indeks klastrujący
(`pg_index.indisclustered`). Tabela jest przepisywana do nowego pliku w kolejności indeksu, więc zapytania
zakresowe po tym indeksie czytają mniej stron. Kolejność nie jest utrzymywana przy kolejnych wstawieniach —
po dużych zmianach danych trzeba powtórzyć `clusterdb`.

## Kiedy clusterdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| odświeżenie kolejności tabel już klastrowanych | `clusterdb` |
| pierwsze wskazanie indeksu klastrującego | `CLUSTER tabela USING indeks` w `psql` |
| odzysk miejsca po martwych krotkach, statystyki | `vacuumdb` (bez blokady wyłącznej) |
| przebudowa rozdętych lub uszkodzonych indeksów | `reindexdb` |

## Składnia

```bash
clusterdb -h KATALOG_GNIAZDA -p PORT [-d BAZA | -a] [-t TABELA ...] [-v]
```

| Opcja | Znaczenie |
|---|---|
| `-d BAZA` / `-a` | jedna baza / wszystkie bazy klastra |
| `-t TABELA` | tylko wskazana tabela (opcję można powtarzać) |
| `-v` | raport z przepisania (liczba wersji wierszy, czas) |
| `-e`, `-q` | wypisz wysłany SQL / bez komunikatów |

## Zasady i pułapki

- Bez `-t` program przetwarza tylko tabele z zapamiętanym indeksem i pozostałe pomija bez komunikatu; z `-t` dla
  tabeli bez takiego indeksu kończy się błędem `there is no previously clustered index for table …`.
- Na czas pracy tabela ma blokadę `ACCESS EXCLUSIVE` — ani odczytu, ani zapisu. Uruchamiaj w oknie serwisowym
  i przy `PGOPTIONS='-c lock_timeout=5s'`, żeby nie stać w kolejce za długą transakcją i nie blokować innych.
- Potrzebne jest wolne miejsce na drugą kopię tabeli i jej indeksów; stara kopia znika dopiero po zakończeniu.
- Po przepisaniu wykonaj `ANALYZE` (albo `vacuumdb -Z`), żeby planista wiedział o nowej korelacji kolumny.
- Podawaj `-h` i `-p` (albo `PGHOST`, `PGPORT`): domyślne gniazdo `/var/run/postgresql` należy do usług.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie. Miara uporządkowania:
liczba miejsc, w których `id` maleje w fizycznej kolejności wierszy (`ctid`).

Przywrócenie kolejności po dopisaniu wierszy:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17150
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17150 PGUSER=admin
createdb sklep
psql -X -d sklep -q -c "CREATE TABLE t (id int PRIMARY KEY, x text)" \
  -c "INSERT INTO t SELECT g, 'a' FROM generate_series(1, 2000) g WHERE g % 2 = 0" \
  -c "CLUSTER t USING t_pkey" -c "INSERT INTO t SELECT g, 'b' FROM generate_series(1999, 1, -2) g"
SPADKI="SELECT count(*) FILTER (WHERE id < poprz) FROM (SELECT id, lag(id) OVER (ORDER BY ctid) AS poprz FROM t) s"
echo "przed=$(psql -X -d sklep -Atc "$SPADKI")"
clusterdb -d sklep -t t
echo "po=$(psql -X -d sklep -Atc "$SPADKI")"
# oczekiwane: przed=1000
# oczekiwane: po=0
```

Bez `-t` przetwarzane są tylko tabele klastrowane; z `-t` tabela bez indeksu klastrującego daje błąd:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17151
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17151 PGUSER=admin
createdb sklep
psql -X -d sklep -q -c "CREATE TABLE t (id int PRIMARY KEY); CREATE TABLE u (id int PRIMARY KEY)" -c "CLUSTER t USING t_pkey"
clusterdb -e -d sklep
{ clusterdb -d sklep -t u 2>&1 || true; } | grep -o 'there is no previously clustered index for table "u"'
# oczekiwane: CLUSTER;
# oczekiwane: there is no previously clustered index for table "u"
```

Raport `-v` i statystyki po przepisaniu:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17152
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17152 PGUSER=admin
createdb sklep
psql -X -d sklep -q -c "CREATE TABLE t AS SELECT g AS id FROM generate_series(5000, 1, -1) g" \
  -c "CREATE INDEX t_id ON t (id)" -c "CLUSTER t USING t_id"
PGOPTIONS='-c lock_timeout=5s' clusterdb -v -d sklep -t t 2>&1 | grep -o 'clustering "public.t" using index scan on "t_id"'
psql -X -d sklep -qc "ANALYZE t"
psql -X -d sklep -Atc "SELECT 'korelacja=' || round(correlation::numeric, 2) FROM pg_stats WHERE tablename = 't'"
# oczekiwane: clustering "public.t" using index scan on "t_id"
# oczekiwane: korelacja=1.00
```

Tabela w klastrze projektu (ilustracja, wartości ze zlecenia):

```bash
clusterdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -t zamowienia -v
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Blokady, `EXPLAIN` i statystyki: skill `psql`; pozostała konserwacja: skill `vacuumdb` i skill `reindexdb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clusterdb` · danaco-id-0112 · plik `SKILL.md`
