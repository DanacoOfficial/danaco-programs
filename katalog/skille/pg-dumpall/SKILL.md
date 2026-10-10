---
name: pg-dumpall
description: "Zrzuca cały klaster PostgreSQL 18.6 do jednego skryptu SQL: role z hasłami (skróty SCRAM), członkostwa, tablespace'y i wszystkie bazy; -g tylko obiekty globalne, -r tylko role, --no-role-passwords bez haseł, --exclude-database pomija bazy. Odtwarzanie przez psql. Używaj zawsze, gdy zlecenie brzmi: zrób kopię ról i uprawnień klastra, uzupełnij kopie pg_dump o role, przenieś cały mały klaster na inny serwer lub do nowej wersji, sprawdź, jakie role i członkostwa ma klaster, albo gdy odtworzenie bazy kończy się role does not exist. Pojedynczą bazę z wyborem obiektów zrzuca pg_dump -Fc, fizyczną kopię klastra pg_basebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0172
  program: pg_dumpall
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_dumpall

`pg_dumpall` (PostgreSQL 18.6) zapisuje obiekty globalne klastra (role, członkostwa, ustawienia ról,
tablespace'y), a następnie wywołuje `pg_dump` dla każdej bazy i skleja wynik w jeden skrypt SQL z
poleceniami `\connect`. Wynik jest zawsze czystym SQL, odtwarzanym przez `psql`.

## Kiedy pg_dumpall, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| role, hasła, członkostwa, tablespace'y (uzupełnienie kopii baz) | `pg_dumpall -g` |
| przeniesienie małego klastra w całości jednym plikiem | `pg_dumpall` + `psql -f` |
| duża baza, odtwarzanie równoległe lub wybiórcze | `pg_dump -Fc` każdej bazy + `pg_dumpall -g` |
| fizyczna kopia klastra, odtwarzanie na punkt w czasie | `pg_basebackup` |
| aktualizacja wersji dużego klastra bez zrzutu | `pg_upgrade` |

## Składnia

```bash
pg_dumpall -h KATALOG_GNIAZDA -p PORT -U ROLA -g -f role.sql
pg_dumpall -h KATALOG_GNIAZDA -p PORT -U ROLA -f klaster.sql
psql -X -h KATALOG_GNIAZDA_DOCELOWEGO -p PORT -d postgres -f klaster.sql
```

| Opcja | Znaczenie |
|---|---|
| `-g` | tylko obiekty globalne: role i tablespace'y |
| `-r`, `-t` | tylko role / tylko tablespace'y |
| `--no-role-passwords` | bez skrótów haseł (np. zrzut do repozytorium konfiguracji) |
| `--exclude-database=WZORZEC` | pomiń bazy pasujące do wzorca |
| `-c --if-exists` | usuń bazy i role przed odtworzeniem |
| `-O`, `-x` | bez właścicieli / bez uprawnień obiektów |
| `-s`, `-a` | tylko schemat / tylko dane |

## Zasady i pułapki

- Plik `-g` zawiera skróty haseł SCRAM ról: traktuj go jak sekret (prawa 0600, katalog projektu, nie
  repozytorium, nie `~`). Gdy hasła nie są potrzebne, dodaj `--no-role-passwords`.
- Zrzut zawsze zawiera `CREATE ROLE` dla superużytkownika, który już istnieje w klastrze docelowym, więc
  odtworzenie zgłasza `role "admin" already exists`. Ten jeden błąd jest oczekiwany — dlatego plik całego
  klastra odtwarza się `psql` bez `ON_ERROR_STOP` i potem przegląda błędy w dzienniku; pozostałe muszą być zerem.
- Nie ma formatu archiwum ani równoległości: duże bazy zrzucaj `pg_dump -Fc` osobno, a `pg_dumpall` tylko z `-g`.
- Bazy `template0` i `postgres` nie są odtwarzane jako nowe; ustawienia samego klastra (`postgresql.conf`,
  `pg_hba.conf`) nie trafiają do zrzutu — skopiuj je osobno.
- Łączy się z każdą bazą po kolei, więc rola wykonująca zrzut musi mieć do nich dostęp (superużytkownik).
- Podawaj `-h` i `-p` klastra projektu; bez nich trafisz w `/var/run/postgresql` usług serwera.

## Przepisy

Przepisy zakładają klastry próbne skryptem `scripts/klaster-probny.sh` (gniazdo w podanym katalogu, bez TCP,
superużytkownik `admin`) i zatrzymują je pułapką `trap` także po błędzie.

Role, członkostwa i skróty haseł w zrzucie `-g`; wersja bez haseł:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17431
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17431 PGUSER=admin
psql -X -q -d postgres -c "CREATE ROLE raporty NOLOGIN" -c "CREATE ROLE sklep_app LOGIN" \
  -c "GRANT raporty TO sklep_app" -c "ALTER ROLE sklep_app PASSWORD '$(date +%s%N)'"
pg_dumpall -g -f role.sql
grep -o '^GRANT raporty TO sklep_app' role.sql
echo "skroty=$(grep -c 'SCRAM-SHA-256' role.sql)"
echo "bez_hasel=$(pg_dumpall -g --no-role-passwords | grep -c 'SCRAM-SHA-256')"
# oczekiwane: GRANT raporty TO sklep_app
# oczekiwane: skroty=1
# oczekiwane: bez_hasel=0
```

Przeniesienie całego klastra do drugiego klastra; jedyny błąd to istniejący superużytkownik:

```bash przepis
mkdir a b
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/a" 17432
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/b" 17433
trap 'for k in a b; do sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/$k"; done' EXIT
export PGUSER=admin
psql -X -q -h "$PWD/a" -p 17432 -d postgres -c "CREATE ROLE sklep_app LOGIN" -c "CREATE DATABASE sklep OWNER sklep_app"
psql -X -q -h "$PWD/a" -p 17432 -U sklep_app -d sklep -c "CREATE TABLE t AS SELECT generate_series(1, 250) AS id"
pg_dumpall -h "$PWD/a" -p 17432 -f klaster.sql
psql -X -q -h "$PWD/b" -p 17433 -d postgres -f klaster.sql > odtworzenie.log 2>&1
echo "bledy=$(grep -c 'ERROR' odtworzenie.log)"; grep -o 'role "admin" already exists' odtworzenie.log
psql -X -h "$PWD/b" -p 17433 -d sklep -Atc "SELECT tableowner || '|' || (SELECT count(*) FROM t) FROM pg_tables WHERE tablename = 't'"
# oczekiwane: bledy=1
# oczekiwane: role "admin" already exists
# oczekiwane: sklep_app|250
```

Pominięcie bazy i same role (`-r`):

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17434
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17434 PGUSER=admin
psql -X -q -d postgres -c "CREATE DATABASE sklep" -c "CREATE DATABASE archiwum" -c "CREATE ROLE ksiegowa LOGIN"
pg_dumpall --exclude-database=archiwum | grep -o '^CREATE DATABASE [a-z]*' | sort
pg_dumpall -r | grep -c '^CREATE ROLE'
# oczekiwane: CREATE DATABASE sklep
# oczekiwane: 2
```

Kopia ról klastra projektu obok kopii baz (ilustracja, wartości ze zlecenia):

```bash
pg_dumpall -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -g \
  -f /danaco-nexus/danaco-projects/sklep/kopie/role-2026-10-10.sql
chmod 600 /danaco-nexus/danaco-projects/sklep/kopie/role-2026-10-10.sql
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny (źródło albo cel przeniesienia): `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-dumpall` · danaco-id-0172 · plik `SKILL.md`
