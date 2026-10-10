---
name: pg-ctl
description: "Uruchamia, zatrzymuje, restartuje i przeładowuje serwer PostgreSQL 18.6 wskazanego katalogu danych oraz sprawdza jego stan (start, stop -m fast|smart|immediate, restart, reload, status, promote, logrotate). Używaj zawsze, gdy zlecenie brzmi: uruchom bazę projektu, zatrzymaj albo zrestartuj klaster po zmianie konfiguracji, przeładuj pg_hba.conf bez przerwy, czy serwer klastra działa, albo gdy pg_ctl zgłasza could not start server, port zajęty lub brak gniazda. Nowy klaster zakłada initdb, samą dostępność połączeń bada pg_isready, plik kontrolny czyta pg_controldata."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0170
  program: pg_ctl
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_ctl

`pg_ctl` (PostgreSQL 18.6) steruje procesem `postgres` dla katalogu danych `-D`: uruchamia go w tle,
czeka na gotowość (`-w`, domyślnie), wysyła sygnały zatrzymania i przeładowania. Opcje dla samego serwera
(port, gniazdo, parametry) przekazuje w `-o`; ostatnio użyte zapisuje w `KATALOG_DANYCH/postmaster.opts`.

## Kiedy pg_ctl, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| start, stop, restart, przeładowanie konfiguracji | `pg_ctl` |
| czy serwer przyjmuje połączenia (monitoring, pętla oczekiwania) | `pg_isready` |
| stan pliku kontrolnego zatrzymanego klastra | `pg_controldata` |
| nowy klaster | `initdb` |
| serwer na pierwszym planie, tryb jednoużytkownikowy | `postgres` |

## Składnia

```bash
pg_ctl -D KATALOG_DANYCH -l PLIK_LOGU -o "-p PORT -k KATALOG_GNIAZDA -h ''" start
pg_ctl -D KATALOG_DANYCH stop -m fast
pg_ctl -D KATALOG_DANYCH reload | status | restart
```

| Opcja | Znaczenie |
|---|---|
| `-l PLIK` | dziennik serwera; bez niego komunikaty idą na terminal i giną |
| `-o "OPCJE"` | opcje `postgres`: `-p` port, `-k` katalog gniazda, `-h ''` bez TCP, `-c nazwa=wartość` |
| `-m fast` / `smart` / `immediate` | przerwij sesje i zapisz punkt kontrolny / czekaj na rozłączenie / zabij bez zapisu |
| `-w` / `-W`, `-t S` | czekaj / nie czekaj na wynik, limit czekania w sekundach |
| `-s` | tylko błędy |

Kody `status`: 0 działa, 3 nie działa, 4 brak katalogu danych.

## Zasady i pułapki

- Zawsze podawaj `-o "-p PORT -k KATALOG -h ''"`: bez tego serwer próbuje portu 5432 i gniazda
  `/var/run/postgresql`, które należą do usług serwera; skończy się kolizją albo odmową dostępu.
- Ścieżka gniazda (`KATALOG/.s.PGSQL.PORT`) ma limit 107 bajtów. Za długa daje `could not start server`,
  a w dzienniku `Unix-domain socket path ... is too long` — wybierz krótszy katalog gniazda.
- Po `could not start server` czytaj plik z `-l`: tam jest przyczyna (zajęty port, gniazdo, uprawnienia, konfiguracja).
- `reload` wystarcza dla `pg_hba.conf` i większości parametrów; parametry typu `postmaster`
  (`shared_buffers`, `port`, `shared_preload_libraries`) wymagają `restart`.
- `-m immediate` zostawia klaster w stanie `in production` i wymusza odtwarzanie WAL przy starcie — tylko awaryjnie.
- Klastry projektów i próbne zatrzymuj po pracy; nie zostawiaj serwerów uruchomionych bez właściciela.

## Przepisy

Klaster próbny zakłada `initdb` w katalogu przepisu (gniazdo w tym katalogu, bez TCP); pułapka `trap`
zatrzymuje serwer także po błędzie.

Start, status i zatrzymanie z kodami wyjścia:

```bash przepis
initdb -D dane -U admin -A trust > initdb.log 2>&1
trap 'pg_ctl -D dane -m fast stop > /dev/null 2>&1 || true' EXIT
pg_ctl -D dane -l serwer.log -o "-p 17105 -k $PWD -h ''" start
pg_ctl -D dane status | head -1
pg_ctl -D dane -m fast stop
pg_ctl -D dane status || echo "status=$?"
# oczekiwane: server started
# oczekiwane: server is running
# oczekiwane: server stopped
# oczekiwane: status=3
```

Przeładowanie konfiguracji bez przerwy i restart z nowym parametrem serwera:

```bash przepis
initdb -D dane -U admin -A trust > initdb.log 2>&1
trap 'pg_ctl -D dane -m fast stop > /dev/null 2>&1 || true' EXIT
pg_ctl -D dane -l serwer.log -o "-p 17106 -k $PWD -h ''" start > /dev/null
echo "work_mem = '8MB'" >> dane/postgresql.conf
pg_ctl -D dane reload
sleep 1
psql -X -h "$PWD" -p 17106 -U admin -d postgres -Atc "SELECT 'work_mem=' || current_setting('work_mem')"
pg_ctl -D dane -m fast restart -o "-p 17106 -k $PWD -h '' -c shared_buffers=32MB" > /dev/null
psql -X -h "$PWD" -p 17106 -U admin -d postgres -Atc "SELECT 'shared_buffers=' || current_setting('shared_buffers')"
# oczekiwane: server signaled
# oczekiwane: work_mem=8MB
# oczekiwane: shared_buffers=32MB
```

Diagnoza nieudanego startu — przyczyna jest w dzienniku `-l`:

```bash przepis
initdb -D dane -U admin -A trust > initdb.log 2>&1
GNIAZDO="$PWD/$(printf 'k%.0s' $(seq 1 100))"
mkdir "$GNIAZDO"
pg_ctl -D dane -l serwer.log -o "-p 17107 -k $GNIAZDO -h ''" start > start.log 2>&1 || echo "start: kod $?"
grep -o 'could not start server' start.log
grep -o 'is too long (maximum 107 bytes)' serwer.log
# oczekiwane: start: kod 1
# oczekiwane: could not start server
# oczekiwane: is too long (maximum 107 bytes)
```

Klaster projektu (ilustracja, wartości ze zlecenia):

```bash
pg_ctl -D /danaco-nexus/danaco-projects/sklep/pg/dane -l /danaco-nexus/danaco-projects/sklep/pg/serwer.log \
  -o "-p 55432 -k /danaco-nexus/danaco-projects/sklep/pg -h ''" start
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest gotowy klaster próbny jednym poleceniem: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ICU `pl-PL`, superużytkownik `admin`, gniazdo w `KATALOG` |

Zakładanie klastra: skill `initdb`; stan pliku kontrolnego: skill `pg-controldata`; dostępność: skill `pg-isready`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-ctl` · danaco-id-0170 · plik `SKILL.md`
