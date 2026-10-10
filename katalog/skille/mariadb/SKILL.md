---
name: mariadb
description: "Klient MariaDB 11.8.6 zgodny z MySQL: zapytania i skrypty SQL (-e, plik .sql na wejściu) do baz WordPress i WooCommerce, PrestaShop, Frappe i innych aplikacji PHP, wynik do skryptów (-N -B), zrzut i odtworzenie bazy (mariadb-dump --single-transaction), introspekcja nieznanego schematu (information_schema), EXPLAIN i indeksy, polskie sortowanie utf8mb4_polish_ci, a do prób własna instancja bez sieci. Używaj zawsze, gdy trzeba zapytać bazę MySQL lub MariaDB, zaimportować albo wyeksportować zrzut .sql, sprawdzić kodowanie polskich znaków, zdiagnozować wolne zapytanie albo przetestować skrypt SQL przed wdrożeniem u klienta. Bazy PostgreSQL obsługuje psql, pliki SQLite sqlite3, wersjonowane migracje dbmate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie mariadb; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0148
  program: mariadb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "11.8.6"
---

# mariadb

Klient `mariadb` 11.8.6 (pakiet systemowy, obok `mariadb-dump`, `mariadb-admin`, `mariadbd`,
`mariadb-install-db`). Systemowa usługa MariaDB na danaco-nexus jest wyłączona; klient łączy się
z serwerem wskazanym w zleceniu albo z własną instancją próbną.

## Kiedy mariadb, a kiedy inny program

| Zadanie | Program |
|---|---|
| zapytania, import i eksport w MySQL lub MariaDB | `mariadb`, `mariadb-dump` |
| WordPress z dostępem do `wp-config.php` | `wp db query`, `wp db export` (wołają klienta) |
| PostgreSQL | `psql` |
| plik SQLite, dane jednorazowe | `sqlite3`, `duckdb` |
| wersjonowane migracje | `dbmate` |
| kilka silników jednym klientem | `usql` |

## Połączenie

```bash
mariadb --defaults-extra-file=/danaco-nexus/danaco-projects/sklep/.my.cnf sklep -N -B -e "SELECT COUNT(*) FROM wp_posts"
```

`--defaults-extra-file` (prawa 600, sekcja `[client]` z `user`, `password`, `host`, `port` albo
`socket`) musi być **pierwszą** opcją. Hasło w `-p…` widać na liście procesów. Bez `-S`, `-h` albo
pliku opcji klient szuka `/run/mysqld/mysqld.sock` i kończy się `ERROR 2002`.

| Opcja | Działanie |
|---|---|
| `-e SQL` | polecenia i wyjście; wyłącza `--force` |
| `< plik.sql` | skrypt; zatrzymuje się na pierwszym błędzie (kod 1), `-f` każe iść dalej |
| `-N -B` | bez nagłówków, kolumny rozdzielone tabulatorem — do skryptów |
| `-X`, `-H`, `-t` | XML, HTML, tabela |
| `-D BAZA`, `-S GNIAZDO`, `-h`, `-P`, `-u` | cel połączenia |

## Zasady i pułapki

1. **Polskie sortowanie wymaga kolacji polskiej.** Domyślna kolacja serwera to
   `utf8mb4_uca1400_ai_ci`; bazę klienta zakładaj z `CHARACTER SET utf8mb4 COLLATE
   utf8mb4_polish_ci`. Przy „krzakach” sprawdź razem `character_set_client`, `_connection`,
   `_results` (`SHOW VARIABLES LIKE 'character_set%'`) i kodowanie tabeli (`SHOW CREATE TABLE`).
2. **Skrypt z pliku zatrzymuje się na pierwszym błędzie, ale bez wycofania.** DDL w MariaDB nie jest
   transakcyjny: wcześniejsze instrukcje zostają. Skrypt zmian danych otaczaj `START TRANSACTION`
   … `COMMIT`; zmiany schematu dziel na małe kroki.
3. **`-f` działa tylko dla pliku**, nie dla `-e`, i ukrywa błędy: skrypt z błędami kończy się
   kodem 0 (przepis 2). Używaj go tylko świadomie i czytaj wyjście błędów.
4. **`mariadb-dump` bazy, do której ktoś pisze, tylko z `--single-transaction`** (spójny stan InnoDB
   bez blokowania). Zrzut domyślnie łączy wiersze w zbiorcze `INSERT`; dodaj `--routines --triggers
   --events`, jeśli baza ma procedury i zdarzenia.
5. **Własna instancja tylko w `/tmp`.** Profil AppArmor `mariadbd` pozwala zapisywać w
   `/var/lib/mysql`, `/tmp`, `/var/tmp` i `/dev/shm`; w `/danaco-nexus` i `$TMPDIR` serwer pada na
   `Errcode: 13`. Także `TMPDIR` serwera musi wskazywać katalog w `/tmp` (InnoDB tworzy tam pliki
   tymczasowe). `scripts/instancja-proba.sh` robi to za Ciebie; `/tmp` to tmpfs w pamięci, więc
   instancję zatrzymuj i usuwaj zaraz po próbie.
6. **Na bazie klienta domyślnie tylko odczyt.** `UPDATE`, `DELETE`, `DROP` wykonuj na polecenie
   i po zrzucie `mariadb-dump`.

## Przepisy

Instancję próbną (bez sieci, root bez hasła) zakłada `scripts/instancja-proba.sh start`, a `stop`
ją zatrzymuje i usuwa; gniazdo leży w katalogu zapisanym w pliku `mariadb-instancja`.

### Przepis 1: baza z polską kolacją i wynik do skryptu

```bash przepis
sh "$SKILL_DIR/scripts/instancja-proba.sh" start
trap 'sh "$SKILL_DIR/scripts/instancja-proba.sh" stop' EXIT
M="mariadb --no-defaults -S $(cat mariadb-instancja)/s.sock -u root"
$M -e "CREATE DATABASE sklep CHARACTER SET utf8mb4 COLLATE utf8mb4_polish_ci"
$M sklep -e "CREATE TABLE k (n varchar(20)); INSERT INTO k VALUES ('Żaba'), ('Zenon'), ('Łódź'), ('Ala'), ('Lis')"
$M -N -B sklep -e "SELECT group_concat(n ORDER BY n) FROM k"
$M -N -B -e "SELECT @@collation_server"
# oczekiwane: Ala,Lis,Łódź,Zenon,Żaba
# oczekiwane: utf8mb4_uca1400_ai_ci
```

### Przepis 2: skrypt z błędem, -f i -e

```bash przepis
sh "$SKILL_DIR/scripts/instancja-proba.sh" start
trap 'sh "$SKILL_DIR/scripts/instancja-proba.sh" stop' EXIT
M="mariadb --no-defaults -S $(cat mariadb-instancja)/s.sock -u root"
$M -e "CREATE DATABASE t"
printf "CREATE TABLE k (id int PRIMARY KEY);\nINSERT INTO k VALUES (1);\nINSERT INTO k VALUES (1);\nINSERT INTO k VALUES (2);\n" > m.sql
$M t < m.sql 2> /dev/null || echo "plik: kod=$? stan=$($M -N -B t -e 'SELECT group_concat(id) FROM k')"
$M -f t -e "INSERT INTO k VALUES (1); INSERT INTO k VALUES (3)" 2> /dev/null || echo "-e z -f: stan=$($M -N -B t -e 'SELECT group_concat(id) FROM k')"
printf "INSERT INTO k VALUES (1);\nINSERT INTO k VALUES (4);\n" | $M -f t 2> /dev/null; echo "plik z -f: kod=$? stan=$($M -N -B t -e 'SELECT group_concat(id) FROM k')"
# oczekiwane: plik: kod=1 stan=1
# oczekiwane: -e z -f: stan=1
# oczekiwane: plik z -f: kod=0 stan=1,4
```

### Przepis 3: zrzut i odtworzenie w nowej bazie

```bash przepis
sh "$SKILL_DIR/scripts/instancja-proba.sh" start
trap 'sh "$SKILL_DIR/scripts/instancja-proba.sh" stop' EXIT
S="$(cat mariadb-instancja)/s.sock"; M="mariadb --no-defaults -S $S -u root"
$M -e "CREATE DATABASE sklep" && $M sklep -e "CREATE TABLE zam AS SELECT seq AS id, seq * 10 AS kwota FROM seq_1_to_500"
mariadb-dump --no-defaults -S "$S" -u root --single-transaction --routines --triggers sklep > sklep.sql
$M -e "CREATE DATABASE kopia" && $M kopia < sklep.sql
$M -N -B kopia -e "SELECT count(*), sum(kwota) FROM zam"
# oczekiwane: 500	1252500
```

### Przepis 4: nieznany schemat i plan zapytania

```bash przepis
sh "$SKILL_DIR/scripts/instancja-proba.sh" start
trap 'sh "$SKILL_DIR/scripts/instancja-proba.sh" stop' EXIT
M="mariadb --no-defaults -S $(cat mariadb-instancja)/s.sock -u root"
$M -e "CREATE DATABASE app; CREATE TABLE app.zam (id int PRIMARY KEY, klient varchar(40), kwota decimal(10,2))"
$M -N -B -e "SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = 'app' ORDER BY ordinal_position" | tr '\t\n' ': '
echo
$M -N -B app -e "EXPLAIN SELECT * FROM zam WHERE klient = 'x'" | cut -f4,6
$M -N -B app -e "CREATE INDEX zam_klient ON zam (klient); EXPLAIN SELECT * FROM zam WHERE klient = 'x'" | cut -f4,6
# oczekiwane: id:int klient:varchar kwota:decimal
# oczekiwane: ALL	NULL
# oczekiwane: ref	zam_klient
```

### Przepis 5: baza WordPress klienta

```bash przepis-bez-uruchomienia
# powód: wymaga działającego serwera klienta i pliku opcji z hasłem (prawa 600)
mariadb --defaults-extra-file=/danaco-nexus/danaco-projects/sklep/.my.cnf p_sklep -N -B -e "SELECT option_value FROM wp_options WHERE option_name = 'siteurl'"
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/instancja-proba.sh` | gdy chcesz sprawdzić skrypt SQL, zrzut albo plan zapytania na własnym serwerze: `start`, `stop` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mariadb` · danaco-id-0148 · plik `SKILL.md`
