---
name: createdb
description: "Zakłada nową bazę w działającym klastrze PostgreSQL 18.6 bez wchodzenia w psql: właściciel (-O), szablon (-T), kodowanie (-E) i polskie sortowanie ICU (--locale-provider=icu --icu-locale=pl-PL z -T template0). Używaj zawsze, gdy zlecenie brzmi: załóż bazę w klastrze projektu, baza ma sortować po polsku, przypisz bazę do konta aplikacji, sklonuj bazę wzorcową do testów, albo gdy createdb zgłasza niezgodność kolacji z template1, brak roli właściciela lub brak serwera w /var/run/postgresql. Nowy klaster zakłada initdb, rolę createuser, bazę bez serwera sqlite3 lub duckdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0114
  program: createdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# createdb

`createdb` (PostgreSQL 18.6) łączy się z działającym klastrem i wykonuje `CREATE DATABASE`. Opcja `-e` pokazuje
wysłane polecenie SQL, co ułatwia sprawdzenie, co naprawdę zostało zrobione.

## Kiedy createdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nowa baza w istniejącym klastrze | `createdb` |
| nowy klaster (katalog danych) | `initdb`, potem `pg_ctl start` |
| rola właściciela | `createuser` przed `createdb -O` |
| baza z ustawieniami niedostępnymi w opcjach (np. `CONNECTION LIMIT`) | `CREATE DATABASE` w `psql` |
| baza w pliku, bez serwera | `sqlite3`, `duckdb` |

## Składnia

```bash
createdb -h KATALOG_GNIAZDA -p PORT [-O ROLA] [-T SZABLON] [-E UTF8] \
  [--locale-provider=icu --icu-locale=pl-PL] NAZWA [OPIS]
```

| Opcja | Znaczenie |
|---|---|
| `-h`, `-p`, `-U` | katalog gniazda, port, rola łącząca (albo `PGHOST`, `PGPORT`, `PGUSER`) |
| `-O ROLA` | właściciel bazy |
| `-T SZABLON` | baza kopiowana; `template0` przy zmianie kodowania lub kolacji |
| `-E`, `--locale-provider`, `--icu-locale` | kodowanie i kolacja nowej bazy |
| `-S wal_log` / `-S file_copy` | strategia kopiowania szablonu |
| `-e` | wypisz wysłany SQL |

## Zasady i pułapki

- Podawaj `-h` i `-p` (albo zmienne `PG*`). Klastry projektów mają gniazdo w katalogu projektu, a domyślne
  `/var/run/postgresql` należy do usług — bez tych parametrów polecenie trafi w złe miejsce albo nigdzie.
- Kolacja lub kodowanie inne niż w `template1` wymagają `-T template0`, bo `template1` mógł zostać zmieniony,
  a jego indeksy tekstowe są zbudowane w starej kolacji; serwer odmawia komunikatem `new ICU locale ... is
  incompatible with the ICU locale of the template database`.
- Rola z `-O` musi istnieć. Kolejność zawsze: `createuser`, potem `createdb -O`.
- Kopia z `-T baza_wzorcowa` wymaga, by nikt nie był połączony z bazą wzorcową — inaczej
  `source database ... is being accessed by other users`.
- Wybieraj ICU zamiast libc: kolejność sortowania nie zmieni się po aktualizacji glibc, która potrafi
  po cichu unieważnić indeksy tekstowe.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17155
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17155 PGUSER=admin
createuser sklep_app
createdb -O sklep_app -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
psql -X -d sklep -Atc "SELECT pg_get_userbyid(datdba), datlocale FROM pg_database WHERE datname = 'sklep'"
psql -X -d sklep -Atc "SELECT string_agg(x, ',' ORDER BY x) FROM unnest(ARRAY['Żaba','Zenon','Łódź','Ala']) x"
# oczekiwane: sklep_app|pl-PL
# oczekiwane: Ala,Łódź,Zenon,Żaba
```

Klon bazy wzorcowej z danymi:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17156
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17156 PGUSER=admin
createdb wzorzec
psql -X -d wzorzec -qc "CREATE TABLE t AS SELECT generate_series(1, 500) AS id"
createdb -T wzorzec kopia_testowa
echo "wiersze=$(psql -X -d kopia_testowa -Atc 'SELECT count(*) FROM t')"
# oczekiwane: wiersze=500
```

Typowe odmowy — brak roli właściciela i inna kolacja ICU bez `template0` (szablon klastra ma `pl-PL`):

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17157
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17157 PGUSER=admin
{ createdb -O nie_ma_roli sklep 2>&1 || true; } | grep -o 'role "nie_ma_roli" does not exist'
{ createdb --icu-locale=de-DE sklep 2>&1 || true; } | grep -o 'is incompatible with the ICU locale of the template database'
createdb --icu-locale=de-DE -T template0 sklep && echo zalozona-z-template0
# oczekiwane: role "nie_ma_roli" does not exist
# oczekiwane: is incompatible with the ICU locale of the template database
# oczekiwane: zalozona-z-template0
```

Baza w klastrze projektu (ilustracja, wartości ze zlecenia):

```bash
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -O sklep_app -E UTF8 \
  --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Klaster projektu na stałe, porty i gniazda: skill `initdb` i skill `pg-ctl`; zapytania i uprawnienia: skill `psql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createdb` · danaco-id-0114 · plik `SKILL.md`
