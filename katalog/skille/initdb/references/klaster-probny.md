---
skill: initdb
danaco-id: danaco-id-0143
program: initdb
plik: references/klaster-probny.md
temat: "Uruchamianie klastra po initdb: gniazdo i port, pg_ctl, tryby zatrzymania, zmienne połączenia, ustawienia domyślne, sprzątanie"
---

# Klaster próbny po initdb

## Kiedy czytać ten plik

Czytaj go, gdy po `initdb` trzeba uruchomić serwer, połączyć się z nim z `psql`, wybrać port i katalog gniazda,
zatrzymać klaster albo posprzątać po próbach. Opcje samego `initdb` są w `references/opcje-initdb.md`.

## Start na własnym gnieździe i porcie

Porty 5432 i 5433 należą do usług serwera. Klaster próbny uruchamiaj na porcie z własnego zakresu i z gniazdem
w katalogu roboczym:

```bash
mkdir -p sock
pg_ctl -D dane -l log.txt -o "-p 17060 -k $PWD/sock -h ''" start
export PGHOST=$PWD/sock PGPORT=17060 PGUSER=admin
createdb sklep
pg_ctl -D dane stop -m fast
```

Znaczenie:

| Element | Znaczenie |
|---|---|
| `-p PORT` | port; dla gniazda decyduje o nazwie pliku gniazda |
| `-k KATALOG` | katalog gniazda uniksowego; wskaż katalog roboczy |
| `-h ''` | wyłącza nasłuch TCP, zostaje tylko gniazdo |
| `-l PLIK` | plik dziennika serwera |
| `-w` | czeka na zakończenie startu lub zatrzymania |
| `PGHOST`, `PGPORT`, `PGUSER` | pozwalają wołać `psql`, `createdb`, `pg_dump` bez dalszych flag |

Skrypt `scripts/klaster-probny.sh` robi to samo jednym poleceniem: zakłada klaster, wybiera port z zakresu
55100–55499, zapisuje go w pliku `port` i uruchamia serwer bez TCP. Dla ścieżek gniazda pamiętaj o limicie
długości nazwy gniazda uniksowego (około 107 znaków); zbyt długa ścieżka katalogu roboczego uniemożliwia start.

## Tryby zatrzymania

| Tryb | Zachowanie |
|---|---|
| `-m fast` | przerywa sesje i wykonuje czysty checkpoint; zalecany |
| `-m immediate` | zostawia bazę do odzyskiwania przy następnym starcie |

Zawsze zatrzymuj klaster próbny na końcu pracy. Pozostawiony proces zajmuje port i pamięć.

## Ustawienia domyślne klastra

Dla klastra założonego bez dodatkowych ustawień: `shared_buffers` 128 MB, `work_mem` 4 MB, `max_connections`
100, `effective_cache_size` 4 GB. Rozszerzenie `pg_stat_statements` wymaga uruchomienia z
`-c shared_preload_libraries=pg_stat_statements`. Wolne zapytania do dziennika włączysz opcją
`-c log_min_duration_statement=200`.

## Weryfikacja po starcie

1. `pg_ctl -D dane status` pokazuje, że serwer działa.
2. `psql -Atc "SELECT version()"` zwraca wersję serwera (PostgreSQL 18.6).
3. `psql -Atc "SHOW data_checksums"` zwraca `on`.
4. `psql -Atc "SHOW server_encoding"` zwraca `UTF8` dla klastra założonego z `-E UTF8`.
5. Zapytanie sortujące polskie nazwy z `COLLATE "pl-PL-x-icu"` daje kolejność polską.

## Błędy startu

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `could not bind ... Address already in use` | port zajęty | wybierz inny port z własnego zakresu |
| błąd o długości ścieżki gniazda | zbyt długa ścieżka katalogu `-k` | krótszy katalog roboczy |
| `data directory has invalid permissions` | katalog danych dostępny dla innych | prawa 0700 dla katalogu danych |
| `lock file already exists` | poprzedni serwer nie został zatrzymany | `pg_ctl stop` lub usuń pozostałość po sprawdzeniu, że proces nie działa |

## Sprzątanie

Po pracy: zatrzymaj klaster (`pg_ctl stop -m fast`), a katalog danych, dzienniki i kopie usuń poleceniem `rm`,
które przenosi pliki do kosza. Nie zostawiaj klastrów próbnych w katalogu projektu bez opisu w `README.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `initdb` · danaco-id-0143 · plik `references/klaster-probny.md`
