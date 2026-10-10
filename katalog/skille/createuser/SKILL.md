---
name: createuser
description: "Zakłada rolę (użytkownika lub grupę) w działającym klastrze PostgreSQL 18.6 bez pisania SQL: logowanie (-l, -L), prawo tworzenia baz (-d), członkostwo (-g), limit połączeń (-c), hasło (-P tylko z terminalem). Używaj zawsze, gdy zlecenie brzmi: załóż konto aplikacji dla bazy, nowy użytkownik PostgreSQL, rola grupowa do raportów tylko do odczytu, konto z prawem tworzenia baz, albo gdy rola założona skryptem nie ma hasła lub createuser zgłasza already exists czy brak serwera w /var/run/postgresql. Uprawnienia do tabel nadaje GRANT w psql, bazę zakłada createdb, usuwa dropuser."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0115
  program: createuser
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# createuser

`createuser` (PostgreSQL 18.6) wykonuje `CREATE ROLE` w działającym klastrze. W PostgreSQL użytkownik i grupa
to ta sama rzecz — rola; konto to rola z `LOGIN`, grupa to rola bez niego. Domyślnie nowa rola może się logować
i nie ma żadnych uprawnień specjalnych.

## Kiedy createuser, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| konto aplikacji, konto osoby, rola grupowa | `createuser` |
| hasło w skrypcie, zmiana atrybutów istniejącej roli | `ALTER ROLE` w `psql` |
| uprawnienia do schematów i tabel | `GRANT` w `psql` |
| baza należąca do roli | `createdb -O` |
| usunięcie roli | `dropuser` |
| użytkownik MariaDB | `mariadb -e 'CREATE USER …'` |

## Składnia

```bash
createuser -h KATALOG_GNIAZDA -p PORT [OPCJE] NAZWA_ROLI
```

| Opcja | Znaczenie |
|---|---|
| `-l` / `-L` | może / nie może się logować (domyślnie może) |
| `-d`, `-r`, `-s` | prawo tworzenia baz, tworzenia ról, superużytkownik — nadawaj tylko świadomie |
| `-g ROLA` | nowa rola zostaje członkiem roli `ROLA` |
| `-c N` | limit jednoczesnych połączeń |
| `-v ZNACZNIK_CZASU` | data wygaśnięcia hasła |
| `-P` | zapytaj o hasło (wymaga terminala) |
| `-e` | wypisz wysłany SQL |

## Zasady i pułapki

- `-P` bez terminala (skrypt, przepis, zadanie w tle) czyta puste hasło i zakłada rolę bez hasła z kodem 0.
  W automatyzacji zakładaj rolę bez `-P`, a hasło ustaw `psql -c "ALTER ROLE … PASSWORD …"` z wartością ze
  zmiennej środowiskowej, nigdy wpisaną w polecenie zapisane w repozytorium.
- Rola bez hasła zaloguje się tylko metodą niewymagającą hasła (`peer`, `trust`); przez TCP ze
  `scram-sha-256` dostanie odmowę.
- Konto aplikacji nie powinno mieć `-s` ani `-d`: przejęta aplikacja z takimi prawami może przejąć cały klaster.
- Ponowne założenie tej samej roli kończy się `role "…" already exists` (kod 1) — w skryptach sprawdzaj
  `pg_roles` przed wywołaniem.
- Podawaj `-h` i `-p` (albo `PGHOST`, `PGPORT`): domyślne gniazdo `/var/run/postgresql` należy do usług.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Konto aplikacji i konto z prawem tworzenia baz:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17160
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17160 PGUSER=admin
createuser -e sklep_app
createuser -d -c 5 migracje
psql -X -d postgres -Atc "SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolconnlimit FROM pg_roles WHERE rolname IN ('sklep_app','migracje') ORDER BY 1"
# oczekiwane: CREATE ROLE sklep_app NOSUPERUSER NOCREATEDB NOCREATEROLE INHERIT LOGIN
# oczekiwane: migracje|t|f|t|5
# oczekiwane: sklep_app|t|f|f|-1
```

Rola grupowa bez logowania i konto będące jej członkiem:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17161
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17161 PGUSER=admin
createuser -L raporty
createuser -g raporty raport_jan
psql -X -d postgres -Atc "SELECT pg_has_role('raport_jan', 'raporty', 'MEMBER'), (SELECT rolcanlogin FROM pg_roles WHERE rolname = 'raporty')"
# oczekiwane: t|f
```

Hasło ustawione w skrypcie i pułapka `-P` bez terminala:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17162
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17162 PGUSER=admin
createuser -P bez_terminala < /dev/null > /dev/null 2>&1
createuser sklep_app
HASLO_PROBNE="$(od -An -N8 -tx8 /dev/urandom | tr -d ' ')"
psql -X -d postgres -qc "ALTER ROLE sklep_app PASSWORD '$HASLO_PROBNE'"
psql -X -d postgres -Atc "SELECT rolname || '=' || (rolpassword IS NOT NULL) FROM pg_authid WHERE rolname IN ('bez_terminala','sklep_app') ORDER BY 1"
{ createuser sklep_app 2>&1 || true; } | grep -o 'already exists'
# oczekiwane: bez_terminala=false
# oczekiwane: sklep_app=true
# oczekiwane: already exists
```

Konto w klastrze projektu, z pytaniem o hasło w terminalu (ilustracja):

```bash
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -P sklep_app
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Nadawanie uprawnień i zmiana ról: skill `psql`; baza dla roli: skill `createdb`; usuwanie: skill `dropuser`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createuser` · danaco-id-0115 · plik `SKILL.md`
