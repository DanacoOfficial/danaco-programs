---
name: pgbench
description: "Test obciążenia PostgreSQL 18.6: zakłada tabele scenariusza TPC-B (-i -s skala), wykonuje wbudowany scenariusz zapisu albo tylko odczytu (-S) lub własny skrypt SQL ze zmiennymi losowymi (-f, \\set random) przez wielu klientów (-c, -j) przez zadany czas (-T) i podaje TPS, opóźnienie i liczbę błędów. Używaj, gdy trzeba zmierzyć wydajność bazy, porównać ustawienia serwera albo indeks przed i po zmianie, sprawdzić, ile zapytań na sekundę wytrzyma konkretne zapytanie aplikacji, albo wygenerować ruch do logu dla pgbadger. Tylko na bazie testowej: -i usuwa tabele pgbench_*. Test API po HTTP to k6, sam dysk pg_test_fsync."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0186
  program: pgbench
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pgbench

`pgbench` (PostgreSQL 18.6) mierzy przepustowość (TPS) i opóźnienie bazy pod obciążeniem wielu klientów.
Ma dwa tryby: inicjalizację danych (`-i`) i pomiar (domyślny). Połączenie z klastrem (gniazdo, port,
`PGHOST`) działa jak w `psql` (skill psql).

## Kiedy pgbench, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| TPS i opóźnienie bazy, porównanie przed i po zmianie ustawień albo indeksu | `pgbench` |
| obciążenie konkretnym zapytaniem aplikacji | `pgbench -f skrypt.sql` |
| ruch do logu, z którego powstanie raport wolnych zapytań | `pgbench`, potem `pgbadger` |
| plan jednego zapytania | `EXPLAIN (ANALYZE, BUFFERS)` w `psql` |
| szybkość synchronizacji dysku | `pg_test_fsync` |
| obciążenie API po HTTP | `k6`, `locust` |

## Składnia

```bash
pgbench -i -s 10 -q bench                       # inicjalizacja: skala 10 = 1 mln wierszy pgbench_accounts
pgbench -c 8 -j 4 -T 30 -P 5 bench              # TPC-B: 8 klientów, 4 wątki, 30 s, postęp co 5 s
pgbench -c 8 -j 4 -T 30 -S bench                # tylko odczyt
pgbench -n -c 4 -T 30 -f zapytanie.sql app      # własny skrypt na bazie aplikacji
```

| Opcja | Znaczenie |
|---|---|
| `-i`, `-s N` | inicjalizacja tabel `pgbench_*` w skali N (N × 100 000 kont) |
| `-I dtgvp` | wybrane kroki inicjalizacji (np. bez `v` = bez VACUUM) |
| `-c N`, `-j N` | klienci (połączenia) i wątki programu |
| `-T S` albo `-t N` | czas w sekundach albo liczba transakcji na klienta |
| `-S`, `-N`, `-b nazwa` | wbudowany scenariusz: tylko odczyt, bez aktualizacji oddziałów, lista `-b list` |
| `-f plik[@waga]` | własny skrypt; kilka `-f` z wagami miesza scenariusze |
| `-D zmienna=wartość` | zmienna dla skryptu |
| `-n` | bez VACUUM przed testem (wymagane, gdy brak tabel `pgbench_*`) |
| `-P S`, `-r` | postęp co S sekund, opóźnienie każdego polecenia skryptu |
| `-R TPS`, `-L ms` | stałe tempo i próg opóźnienia (ile transakcji spóźnionych) |
| `-M prepared` | zapytania przygotowane (mniej parsowania) |
| `--show-script=tpcb-like` | treść wbudowanego scenariusza, bez łączenia z bazą |

## Zasady i pułapki

1. **`-i` usuwa i zakłada od nowa tabele `pgbench_*`** (przepis 5). Inicjalizuj tylko osobną bazę testową.
2. **Bez `-T` lub `-t` każdy klient wykonuje 10 transakcji.** Wynik jest wtedy szumem; porównuj przebiegi o
   tym samym czasie (co najmniej 30–60 s), skali i liczbie klientów.
3. **Skala a pamięć.** Gdy `pgbench_accounts` mieści się w `shared_buffers`, mierzysz procesor, nie dysk.
   Do testu dysku dobierz skalę większą od pamięci podręcznej.
4. **Serwer współdzielony.** Wyniki wahają się z obciążeniem innych procesów; wykonaj kilka przebiegów i podaj
   medianę. Długie testy uruchamiaj z `nice -n 19`.
5. **Własny skrypt na bazie bez tabel `pgbench_*` wymaga `-n`**, inaczej `pgbench` próbuje zrobić na nich VACUUM
   i kończy się błędem.
6. **`-c` większe od `max_connections`** kończy się błędem połączenia; `-j` nie może przekroczyć `-c`.
7. Połączenie z klastrem projektu: `-h KATALOG_GNIAZDA -p PORT` albo `PGHOST`, `PGPORT`; bez nich `pgbench`
   szuka `/var/run/postgresql`.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`),
`trap` zatrzymuje go na końcu.

### Przepis 1: treść wbudowanego scenariusza

```bash przepis
pgbench --show-script=tpcb-like 2>&1 | grep abalance
# oczekiwane: UPDATE pgbench_accounts SET abalance = abalance + :delta WHERE aid = :aid;
```

`--show-script` wypisuje skrypt na standardowe wyjście błędów, dlatego `2>&1` przed potokiem.

### Przepis 2: inicjalizacja i krótki test TPC-B

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17310
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17310 PGUSER=admin
createdb bench
pgbench -i -s 1 -q bench 2>&1 | tail -1
psql -X -At -d bench -c "select 'kont: ' || count(*) from pgbench_accounts"
pgbench -c 2 -j 2 -T 2 bench | grep -E 'tps =|failed'
# limit: 300
# oczekiwane: kont: 100000
# oczekiwane: number of failed transactions: 0
# oczekiwane: tps =
```

### Przepis 3: własny skrypt ze zmienną losową

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17311
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17311 PGUSER=admin
createdb app
psql -X -q -d app -c "create table produkty as select g as id, g * 1.5 as cena from generate_series(1, 10000) g; alter table produkty add primary key (id)"
printf '\\set id random(1, 10000)\nSELECT cena FROM produkty WHERE id = :id;\n' > zapytanie.sql
pgbench -n -c 2 -t 100 -f zapytanie.sql app | grep 'actually processed'
# limit: 300
# oczekiwane: number of transactions actually processed: 200/200
```

`-n` jest konieczne, bo baza `app` nie ma tabel `pgbench_*`; `-t 100` przy dwóch klientach daje 200 transakcji.

### Przepis 4: scenariusz tylko do odczytu z opóźnieniem poleceń

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17312
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17312 PGUSER=admin
createdb bench
pgbench -i -s 1 -q bench > /dev/null 2>&1
pgbench -S -r -c 2 -T 2 bench | grep -E 'transaction type|SELECT abalance'
# limit: 300
# oczekiwane: transaction type: <builtin: select only>
# oczekiwane: SELECT abalance FROM pgbench_accounts WHERE aid = :aid;
```

`-r` dopisuje średnie opóźnienie każdego polecenia skryptu: widać, które zapytanie scenariusza kosztuje najwięcej.

### Przepis 5: ponowne -i kasuje dane tabel pgbench

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17313
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17313 PGUSER=admin
createdb bench
pgbench -i -s 1 -q bench > /dev/null 2>&1
psql -X -q -d bench -c "insert into pgbench_branches values (2, 0, 'moje dane')"
pgbench -i -s 1 -q bench > /dev/null 2>&1
psql -X -At -d bench -c "select 'oddzialow: ' || count(*) from pgbench_branches"
# limit: 300
# oczekiwane: oddzialow: 1
```

### Przepis 6: pomiar na bazie testowej projektu

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu z osobną bazą testową bench; trwa 60 s i obciąża współdzielony serwer
nice -n 19 pgbench -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -c 8 -j 4 -T 60 -P 10 bench
```

## Odczyt wyniku

| Wiersz | Znaczenie |
|---|---|
| `tps = ... (without initial connection time)` | przepustowość; podstawa porównań |
| `latency average = ... ms` | średni czas transakcji |
| `latency stddev` | rozrzut; duży oznacza blokady albo przestoje |
| `number of failed transactions` | błędy (np. konflikty serializacji); powinno być 0 |
| `number of transactions actually processed` | zgodność z `-t` × `-c` |

Raport z porównania zapisuj w tej samej postaci: wersja, skala, `-c`, `-j`, `-T`, mediana TPS z kilku
przebiegów, zmiana konfiguracji między przebiegami.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego do pomiaru (przepisy 2–5); `stop KATALOG` go zatrzymuje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pgbench` · danaco-id-0186 · plik `SKILL.md`
