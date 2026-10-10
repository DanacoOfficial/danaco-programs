---
name: pgbadger
description: "Analizuje dziennik PostgreSQL i tworzy raport wydajności (pgBadger 13.2) w HTML, tekście albo JSON: zapytania znormalizowane, które zajęły najwięcej czasu, najczęstsze i najwolniejsze, pliki tymczasowe, oczekiwania na blokady, ruch według baz, użytkowników i aplikacji; filtry -d, -u, -S, --exclude-query, zakres czasu -b i -e, tryb przyrostowy -I. Używaj zawsze, gdy pada pytanie, dlaczego baza PostgreSQL jest wolna, które zapytania optymalizować najpierw, czy indeks pomógł (raport przed i po), albo trzeba przygotować audyt wydajności bazy klienta z jej dziennika. Bieżące blokady i plan zapytania sprawdza psql (pg_stat_activity, EXPLAIN), obciążenie testowe generuje pgbench."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pgbadger; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0185
  program: pgbadger
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "13.2"
---

# pgbadger

pgBadger 13.2 (Perl) czyta dzienniki PostgreSQL (stderr, csvlog, jsonlog, syslog), normalizuje
zapytania (`WHERE id = 5` i `WHERE id = 7` to jeden wzorzec `where id = ?`) i liczy dla nich sumę,
liczbę i rozkład czasu. Raport jest tak dobry, jak dziennik: bez logowania zapytań nie ma czego liczyć.

## Kiedy pgbadger, a kiedy inny program

| Zadanie | Program |
|---|---|
| które zapytania zjadają czas bazy w okresie, audyt, przed i po | `pgbadger` |
| co blokuje bazę teraz, plan jednego zapytania | `psql` (`pg_stat_activity`, `EXPLAIN (ANALYZE, BUFFERS)`) |
| obciążenie testowe do pomiaru | `pgbench` |
| przegląd surowego dziennika, błędy aplikacji | `lnav`, `journalctl` |

## Dziennik, z którego raport ma sens

Ustaw w klastrze (`ALTER SYSTEM SET …; SELECT pg_reload_conf();`):

| Parametr | Wartość | Po co |
|---|---|---|
| `log_min_duration_statement` | 100–250 ms na produkcji, 0 w próbach | zapytania poniżej progu są niewidoczne |
| `log_line_prefix` | `'%m [%p] user=%u,db=%d,app=%a '` | podział na bazy, użytkowników, aplikacje (domyślny `%m [%p] ` tego nie da) |
| `lc_messages` | `'C'` | pgBadger rozpoznaje tylko komunikaty angielskie |
| `log_temp_files` | `0` | sortowania na dysku (za mały `work_mem`, brak indeksu) |
| `log_lock_waits` | `on` | sekcja blokad |
| `log_checkpoints`, `log_autovacuum_min_duration` | `on`, `0` | punkty kontrolne i autovacuum |

`log_min_duration_statement = 0` na produkcji to lawina danych i dane osobowe w dzienniku.
„Brak problemu” w raporcie oznacza brak problemu powyżej progu.

## Wywołanie

```bash
pgbadger -q -o raport.html /sciezka/log/postgresql-*.log      # raport HTML z wykresami
pgbadger -q -x text -t 10 -o raport.txt dziennik.log           # tekst, 10 pozycji na listę
pgbadger -q -x json -o raport.json dziennik.log                # dane do dalszej obróbki
pgbadger -q -I -O raporty/ -l ostatni.txt dziennik.log         # przyrostowo, dzień po dniu
```

| Opcja | Działanie |
|---|---|
| `-x html\|text\|json\|bin`, `-o PLIK`, `-O KATALOG` | format i miejsce wyniku |
| `-f stderr\|csv\|jsonlog\|syslog`, `-p PREFIKS` | typ dziennika i niestandardowy `log_line_prefix` |
| `-d BAZA`, `-u ROLA`, `-N APLIKACJA`, `--exclude-db` | zawężenie |
| `-S`, `--exclude-query REGEX`, `--include-query REGEX` | tylko SELECT, wykluczenie wzorców |
| `-b`, `-e` | zakres czasu (porównania przed i po) |
| `-t N` | liczba pozycji list (domyślnie 20) |
| `-j N`, `-J N` | równoległość w jednym pliku / wiele plików (na współdzielonym serwerze najwyżej 4) |

## Jak czytać raport

1. **Optymalizuj według „Queries that took up the most time”** (suma czasu), nie według „Slowest
   queries”. Pojedyncze najwolniejsze wpisy to często czekanie na blokadę albo jednorazowe DDL.
2. Sprawdź „Temporary files”: pliki tymczasowe przy sortowaniu oznaczają za mały `work_mem` albo
   brak indeksu pod `ORDER BY`.
3. Każdą poprawkę potwierdź drugim raportem z tym samym obciążeniem (`-b`/`-e` albo nowy dziennik
   po `SELECT pg_rotate_logfile();`). W pomiarze 02.10.2026 jeden indeks pod `ORDER BY kwota`
   podniósł przepustowość z 17 do 170 transakcji na sekundę, a zapytanie zniknęło z raportu.
4. Raport z kilku minut po restarcie nie jest reprezentatywny; bierz typowy dzień roboczy.

## Przepisy

`scripts/klaster-probny.sh` zakłada klaster próbny (gniazdo w `KATALOG/sock`, dziennik
`KATALOG/log.txt`), a `scripts/obciazenie-probne.sh` włącza logowanie i wykonuje znane obciążenie:
60 zapytań po kluczu, 5 sortowań z plikami tymczasowymi w bazie `sklep`, 10 zapytań w bazie `crm`.

### Przepis 1: raport tekstowy — liczby, pliki tymczasowe, suma czasu

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17345
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
sh "$SKILL_DIR/scripts/obciazenie-probne.sh" "$PWD/k" 17345 > /dev/null
pgbadger -q -x text -o r.txt k/log.txt
grep -E '^Number temporary files' r.txt
sed -n '/took up the most time/,/Most frequent queries/p' r.txt | grep -m1 -o ' - 5 - .*order by kwota desc'
sed -n '/Most frequent queries/,/^--/p' r.txt | grep -o '60 - .*where id = ?;'
# oczekiwane: Number temporary files: 5
# oczekiwane: order by kwota desc
# oczekiwane: where id = ?;
```

Sortowania (5 wykonań, kilkadziesiąt ms każde) są w czołówce sumy czasu, a najczęstsze jest zapytanie
po kluczu (60 wykonań, razem ok. 1 ms) — częstość nie mówi, co kosztuje.

### Przepis 2: zawężenie do bazy i do zapytań SELECT

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17346
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
sh "$SKILL_DIR/scripts/obciazenie-probne.sh" "$PWD/k" 17346 > /dev/null
pgbadger -q -x text -d crm -o crm.txt k/log.txt
grep '^Number of queries' crm.txt
pgbadger -q -x text -d sklep -S --exclude-query '^SET ' -o sel.txt k/log.txt
grep '^Number of queries' sel.txt
# oczekiwane: Number of queries: 10
# oczekiwane: Number of queries: 65
```

### Przepis 3: raport HTML i JSON

W JSON dane są zagnieżdżone pod kluczem instancji (`postgres`), także `database_info`.

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17347
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
sh "$SKILL_DIR/scripts/obciazenie-probne.sh" "$PWD/k" 17347 > /dev/null
pgbadger -q -o raport.html k/log.txt
grep -c '<title>' raport.html
pgbadger -q -x json -o raport.json k/log.txt
python3 -c 'import json; d = json.load(open("raport.json")); print("zapytania:", d["overall_stat"]["queries_number"], "bazy:", sorted(d["database_info"]["postgres"]))'
# oczekiwane: 1
# oczekiwane: zapytania: 84 bazy: ['crm', 'postgres', 'sklep']
```

### Przepis 4: dziennik produkcyjny klastra projektu

```bash przepis-bez-uruchomienia
# powód: wymaga dziennika klastra projektu; dzienniki mogą zawierać dane osobowe — raport zostaje w katalogu projektu
nice -n 10 pgbadger -q -j 4 -b '2026-10-09 08:00:00' -e '2026-10-09 18:00:00' -o /danaco-nexus/danaco-projects/sklep/raporty/pgbadger-2026-10-09.html /danaco-nexus/danaco-projects/sklep/pg/log/postgresql-*.log
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| raport pusty albo prawie pusty | brak `log_min_duration_statement` | ustaw próg i zbierz dziennik ponownie |
| brak podziału na bazy i użytkowników | domyślny `log_line_prefix` | prefiks z `user=%u,db=%d,app=%a`; inny prefiks podaj w `-p` |
| część zdarzeń nierozpoznana | komunikaty po polsku | `lc_messages = 'C'` |
| zła liczba wpisów przy `csvlog` lub `jsonlog` | zgadnięty format | `-f csv` albo `-f jsonlog` |
| w tekście brak wykresów godzinowych | ograniczenie formatu tekstowego | `-x html` |
| raport z jednego pliku przy `logging_collector` | dziennik podzielony na pliki | podaj wszystkie (`log/*.log`) |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego: `start KATALOG PORT ["OPCJE_SERWERA"]`, `stop KATALOG` |
| `scripts/obciazenie-probne.sh` | gdy chcesz sprawdzić raport na znanym obciążeniu (ustawia też parametry logowania) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pgbadger` · danaco-id-0185 · plik `SKILL.md`
