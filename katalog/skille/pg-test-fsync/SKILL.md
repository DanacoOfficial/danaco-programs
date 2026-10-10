---
name: pg-test-fsync
description: "Mierzy, ile synchronicznych zapisów na sekundę daje dysk dla każdej metody wal_sync_method PostgreSQL 18.6 (open_datasync, fdatasync, fsync, open_sync), dla zapisów 8 kB, różnych rozmiarów bloku i dla fsync z innego deskryptora; pisze plik próbny (-f) na badanym dysku. Używaj zawsze, gdy zlecenie brzmi: czy dysk nadaje się na WAL, dobierz wal_sync_method, porównaj dyski przed przeniesieniem klastra, dlaczego zatwierdzanie transakcji jest wolne, albo czy kontroler nie kłamie o fsync. Przepustowość całej bazy mierzy pgbench, narzut zegara pg_test_timing."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0179
  program: pg_test_fsync
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_test_fsync

`pg_test_fsync` (PostgreSQL 18.6) zapisuje i synchronizuje plik próbny różnymi metodami i podaje wynik
w operacjach na sekundę oraz mikrosekundach na operację. Każde zatwierdzenie transakcji czeka na jedną taką
synchronizację WAL, więc wynik dla metody z `wal_sync_method` to praktyczny limit zatwierdzeń na sekundę
jednej sesji. Nie potrzebuje serwera; po teście usuwa plik.

## Kiedy pg_test_fsync, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szybkość synchronicznych zapisów dysku pod WAL, dobór `wal_sync_method` | `pg_test_fsync` |
| przepustowość i opóźnienia całej bazy | `pgbench` |
| narzut odczytu zegara (`EXPLAIN ANALYZE`, `track_io_timing`) | `pg_test_timing` |

## Składnia

```bash
pg_test_fsync -f PLIK_NA_BADANYM_DYSKU -s SEKUND_NA_PRÓBĘ
```

| Opcja | Znaczenie |
|---|---|
| `-f PLIK` | plik próbny; domyślnie `pg_test_fsync.out` w bieżącym katalogu |
| `-s N` | czas jednej próby (domyślnie 5 s; cały test to ok. 16 prób) |

## Zasady i pułapki

- Plik `-f` musi leżeć na dysku, który oceniasz (katalog `pg_wal` klastra lub jego przyszłe miejsce); bez `-f`
  test mierzy dysk bieżącego katalogu, a w `~` nie ma prawa zapisu.
- Domyślnie trwa ponad minutę; do szybkiej oceny `-s 1` (ok. 16 s), do decyzji kilka przebiegów `-s 5`.
- Na współdzielonym serwerze wynik zależy od bieżącego obciążenia dysku — porównuj tylko pomiary z tego samego
  czasu i warunków.
- Dziesiątki tysięcy synchronizacji na sekundę to zwykle dysk NVMe z ochroną zasilania lub pamięć podręczna,
  która nie czeka na nośnik; kilkaset i mniej — dysk talerzowy albo sieciowy. Wynik metod synchronicznych
  zbliżony do `Non-sync'ed 8kB writes` znaczy, że synchronizacja nie trafia na dysk.
- Liczby są w formacie locale (pod `pl_PL` przecinek dziesiętny); do parsowania uruchamiaj z `LC_ALL=C`.
- Brak katalogu dla `-f` kończy się `could not open output file` (kod 1) dopiero po wypisaniu nagłówka —
  w skryptach sprawdzaj kod wyjścia, nie samą obecność wyniku.

## Przepisy

Pełny przegląd metod na dysku katalogu przepisu (krótkie próby):

```bash przepis
pg_test_fsync -s 1 -f "$PWD/proba-fsync.tmp" > wynik.txt
grep -E 'Compare file sync methods using one 8kB write|Non-sync' wynik.txt
test ! -e proba-fsync.tmp && echo "plik probny usuniety"
# oczekiwane: Compare file sync methods using one 8kB write
# oczekiwane: Non-sync'ed 8kB writes
# oczekiwane: plik probny usuniety
```

Wynik dla metody, której używa klaster (domyślnie `fdatasync` na Linuksie):

```bash przepis
initdb -D dane -U admin -A trust -N > initdb.log 2>&1
metoda=$(postgres -D dane -C wal_sync_method)
LC_ALL=C pg_test_fsync -s 1 -f "$PWD/proba-fsync.tmp" > wynik.txt
ops=$(awk -v m="$metoda" '$1 == m && $3 == "ops/sec" {print int($2); exit}' wynik.txt)
[ "$ops" -gt 0 ] && echo "metoda klastra $metoda: $ops zatwierdzen/s na sesje"
# oczekiwane: metoda klastra fdatasync:
```

Pułapki parametrów — nieistniejący katalog pliku próbnego, czas próby co najmniej 1 s:

```bash przepis
pg_test_fsync -s 1 -f "$PWD/nie-ma/plik.tmp" > blad.txt 2>&1 || echo "kod=$?"
grep -o 'could not open output file' blad.txt
{ pg_test_fsync -s 0 2>&1 || true; } | grep -o 'must be in range 1'
# oczekiwane: kod=1
# oczekiwane: could not open output file
# oczekiwane: must be in range 1
```

Ocena dysku klastra projektu (ilustracja, wartości ze zlecenia):

```bash
pg_test_fsync -s 5 -f /danaco-nexus/danaco-projects/sklep/pg/dane/pg_wal/pg_test_fsync.tmp
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-test-fsync` · danaco-id-0179 · plik `SKILL.md`
