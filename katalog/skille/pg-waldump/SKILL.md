---
name: pg-waldump
description: "Dekoduje pliki WAL PostgreSQL 18.6 do czytelnej listy rekordów (typ menedżera zasobów, transakcja, LSN, zmienione bloki relacji, pełne obrazy stron) albo statystyk objętości według typu (-z); filtruje po menedżerze (-r Heap), relacji (-R TS/BAZA/PLIK), transakcji (-x) i zakresie LSN (-s, -e); czyta segmenty z dysku bez działającego serwera. Używaj zawsze, gdy zlecenie brzmi: co generuje tak dużo WAL, która transakcja zmieniła tabelę, ile zapisów przypada na tabelę, diagnostyka replikacji lub odtwarzania, sprawdź segment z archiwum, albo gdy pg_waldump zgłasza invalid record length lub could not locate WAL file. Zmiany wierszy dla aplikacji daje pg_recvlogical, podsumowania bloków pg_walsummary, archiwum WAL pg_receivewal."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0183
  program: pg_waldump
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_waldump

`pg_waldump` (PostgreSQL 18.6) czyta segmenty WAL z katalogu (`pg_wal` klastra albo archiwum) i wypisuje każdy
rekord: menedżer zasobów (`Heap`, `Btree`, `Transaction`, `XLOG`…), identyfikator transakcji, pozycję LSN,
opis operacji i odwołania do bloków relacji `TS/BAZA/PLIK blk N` (z oznaczeniem `FPW` dla pełnych obrazów stron).
Do pracy nie potrzebuje serwera.

## Kiedy pg_waldump, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| skąd tyle WAL, które operacje dominują | `pg_waldump -z` |
| rekordy jednej tabeli lub transakcji | `pg_waldump -R` / `-x` |
| zmiany wierszy z wartościami kolumn | `pg_recvlogical` |
| które bloki zmieniły się w zakresie LSN (kopie przyrostowe) | `pg_walsummary` |
| zapis archiwum WAL | `pg_receivewal` |

## Składnia

```bash
pg_waldump -p KATALOG_WAL SEGMENT_POCZĄTKOWY [SEGMENT_KOŃCOWY]
pg_waldump -p KATALOG_WAL -s LSN_OD -e LSN_DO
pg_waldump -p KATALOG_WAL -z SEGMENT                 # statystyki według typu rekordu
```

| Opcja | Znaczenie |
|---|---|
| `-p KATALOG` | gdzie szukać segmentów (np. `KATALOG_DANYCH/pg_wal` albo archiwum) |
| `-s`, `-e` | początek i koniec w LSN (np. `0/1787940`) |
| `-z`, `--stats=record` | statystyki według menedżera / według typu rekordu |
| `-r NAZWA` | tylko menedżer zasobów (`--rmgr=list` wypisuje nazwy) |
| `-R TS/BAZA/PLIK`, `-B BLOK`, `-F main` | tylko relacja, blok, rozwidlenie |
| `-x XID` | tylko transakcja |
| `-w` | tylko rekordy z pełnym obrazem strony |
| `-n N`, `-f` | najwyżej N rekordów / czekaj na nowe (jak `tail -f`) |
| `--save-fullpage=KATALOG` | zapisz obrazy stron do plików (diagnoza uszkodzeń) |

`TS/BAZA/PLIK` dla tabeli: `1663` (domyślna przestrzeń), `oid` bazy z `pg_database`, `pg_relation_filenode('tabela')`.

## Zasady i pułapki

- Ostatni segment działającego klastra jest w trakcie zapisu: dekodowanie kończy się błędem
  `invalid record length … expected at least 24, got 0` i kodem 1. To normalny koniec danych, nie uszkodzenie.
- Wynik bywa ogromny (każdy wiersz `INSERT` to rekord): zawsze filtruj (`-z`, `-r`, `-R`, `-x`) albo ogranicz `-n`.
- Plik `.partial` z `pg_receivewal` i skompresowane `.gz` nie są czytane wprost — skopiuj i rozpakuj do
  katalogu roboczego pod nazwą bez końcówki.
- Pełne obrazy stron (`FPW`) po każdym punkcie kontrolnym potrafią stanowić większość objętości WAL —
  `-z` pokazuje udział w kolumnie FPI; rzadsze punkty kontrolne lub `wal_compression` go zmniejszają.
- Katalog `pg_wal` ma prawa 0700: uruchamiaj jako właściciel klastra. Statystyki mają format locale (przecinek).

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Rekordy jednej tabeli (`-R`) — 500 wstawień daje 500 rekordów `INSERT`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17501
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17501 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE t (id int, x text)"
REL="1663/$(psql -X -d postgres -Atc "SELECT oid FROM pg_database WHERE datname = 'postgres'")/$(psql -X -d postgres -Atc "SELECT pg_relation_filenode('t')")"
SEG=$(psql -X -d postgres -Atc "SELECT pg_walfile_name(pg_current_wal_lsn())")
psql -X -q -d postgres -c "INSERT INTO t SELECT g, repeat('a', 100) FROM generate_series(1, 500) g"
psql -X -q -d postgres -c "SELECT pg_switch_wal()"
echo "inserty=$(pg_waldump -p dane/pg_wal -R "$REL" "$SEG" | grep -c 'desc: INSERT')"
pg_waldump -p dane/pg_wal -R "$REL" -n 1 "$SEG" | grep -o 'desc: INSERT+INIT'
# oczekiwane: inserty=500
# oczekiwane: desc: INSERT+INIT
```

Statystyki objętości (`-z`) zamkniętego segmentu i filtr menedżera zasobów:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17503
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17503 PGUSER=admin
SEG=$(psql -X -d postgres -Atc "SELECT pg_walfile_name(pg_current_wal_lsn())")
psql -X -q -d postgres -c "CREATE TABLE t AS SELECT generate_series(1, 20000) AS id" -c "SELECT pg_switch_wal()"
LC_ALL=C pg_waldump -p dane/pg_wal -z "$SEG" | grep -E '^(Heap|Total) ' | awk '{print $1}'
pg_waldump --rmgr=list | grep -x 'Btree'
pg_waldump -p dane/pg_wal -r Transaction "$SEG" | grep -c 'desc: COMMIT' | awk '$1 > 0 {print "commity: sa"}'
# oczekiwane: Heap
# oczekiwane: Total
# oczekiwane: Btree
# oczekiwane: commity: sa
```

Jedna transakcja (`-x`) i błąd końca danych na segmencie w trakcie zapisu:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17504
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17504 PGUSER=admin
SEG=$(psql -X -d postgres -Atc "SELECT pg_walfile_name(pg_current_wal_lsn())")
psql -X -q -d postgres -c "CREATE TABLE t (id int)"
XID=$(psql -X -q -At -d postgres -c "INSERT INTO t VALUES (1), (2); SELECT pg_current_xact_id()")
pg_waldump -p dane/pg_wal -x "$XID" "$SEG" > transakcja.txt 2> /dev/null || true
echo "inserty=$(grep -c 'desc: INSERT' transakcja.txt) commit=$(grep -c 'desc: COMMIT' transakcja.txt)"
pg_waldump -p dane/pg_wal "$SEG" > /dev/null 2> blad.txt || echo "kod=$?"
grep -o 'invalid record length' blad.txt
# oczekiwane: inserty=2 commit=1
# oczekiwane: kod=1
# oczekiwane: invalid record length
```

Statystyki segmentu z archiwum projektu (ilustracja, wartości ze zlecenia):

```bash
pg_waldump -p /danaco-nexus/danaco-projects/sklep/pg/dane/pg_wal -z 000000010000000000000003
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny generujący WAL do analizy: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-waldump` · danaco-id-0183 · plik `SKILL.md`
