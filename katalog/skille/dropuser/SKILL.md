---
name: dropuser
description: "Usuwa rolę (użytkownika lub grupę) z klastra PostgreSQL 18.6 (DROP ROLE); --if-exists bez błędu, gdy roli nie ma. Odmawia, dopóki rola jest właścicielem bazy lub obiektów albo ma nadane uprawnienia, więc najpierw REASSIGN OWNED i DROP OWNED w każdej bazie. Używaj zawsze, gdy zlecenie brzmi: usuń użytkownika PostgreSQL, usuń konto aplikacji po wycofaniu usługi, posprzątaj role testowe, albo gdy dropuser zgłasza cannot be dropped because some objects depend on it. Zablokowanie konta bez usuwania to ALTER ROLE NOLOGIN w psql, usunięcie bazy to dropdb, założenie roli createuser."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0129
  program: dropuser
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# dropuser

`dropuser` (PostgreSQL 18.6) wykonuje `DROP ROLE`. Razem z rolą znikają jej hasło, ustawienia i członkostwa;
założenie roli o tej samej nazwie nie przywraca ich. Obiektów roli `dropuser` nie rusza — dlatego serwer odmawia,
dopóki jakakolwiek baza w klastrze zależy od tej roli.

## Kiedy dropuser, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| trwałe usunięcie roli bez obiektów | `dropuser` |
| przekazanie lub usunięcie obiektów roli | `REASSIGN OWNED BY` i `DROP OWNED BY` w `psql`, w każdej bazie |
| odebranie dostępu odwracalnie | `ALTER ROLE … NOLOGIN` w `psql` |
| usunięcie bazy należącej do roli | `dropdb` (po kopii `pg_dump`) |
| użytkownik MariaDB | `mariadb -e 'DROP USER …'` |

## Składnia

```bash
dropuser -h KATALOG_GNIAZDA -p PORT [--if-exists] [-e] NAZWA_ROLI
```

| Opcja | Znaczenie |
|---|---|
| `--if-exists` | brak roli nie jest błędem (kod 0) |
| `-i` | pyta o potwierdzenie i o nazwę roli (tylko w terminalu) |
| `-e` | wypisz wysłany SQL |
| `-h`, `-p`, `-U` | katalog gniazda, port, rola łącząca (albo `PGHOST`, `PGPORT`, `PGUSER`) |

## Zasady i pułapki

- `DROP OWNED` i `REASSIGN OWNED` działają tylko w bazie, z którą jesteś połączony (wyjątek: własność całych
  baz i obiektów wspólnych przekazuje `REASSIGN OWNED` z dowolnej bazy). Uprawnienia nadane roli w innej bazie
  nadal blokują `dropuser`, więc pętlę wykonuj po wszystkich bazach z `datallowconn`.
- Kolejność ma znaczenie: najpierw `REASSIGN OWNED BY rola TO nowy_wlasciciel` (obiekty zostają), potem
  `DROP OWNED BY rola` (usuwa pozostałe uprawnienia). Odwrotna kolejność skasuje obiekty, które miały przetrwać.
- Usunięcie jest nieodwracalne; przy wątpliwości wybierz `ALTER ROLE … NOLOGIN` i usuń rolę później.
- Nie można usunąć roli, jako która jesteś połączony, ani superużytkownika startowego klastra.
- Podawaj `-h` i `-p` (albo `PGHOST`, `PGPORT`): domyślne gniazdo `/var/run/postgresql` należy do usług.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Usunięcie roli testowej i `--if-exists`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17170
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17170 PGUSER=admin
createuser tester
dropuser -e tester
dropuser --if-exists tester && echo "if-exists: kod 0"
{ dropuser tester 2>&1 || true; } | grep -o 'role "tester" does not exist'
# oczekiwane: DROP ROLE tester;
# oczekiwane: if-exists: kod 0
# oczekiwane: role "tester" does not exist
```

Odmowa dla właściciela obiektów i pełna procedura w każdej bazie:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17171
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17171 PGUSER=admin
createuser sklep_app
createdb -O sklep_app sklep
psql -X -U sklep_app -d sklep -qc "CREATE TABLE zamowienia (id int)"
createdb raporty && psql -X -d raporty -qc "CREATE TABLE t (id int); GRANT SELECT ON t TO sklep_app"
{ dropuser sklep_app 2>&1 || true; } | grep -o 'owner of database sklep'
for baza in $(psql -X -d postgres -Atc "SELECT datname FROM pg_database WHERE datallowconn"); do
  psql -X -d "$baza" -qc "REASSIGN OWNED BY sklep_app TO admin; DROP OWNED BY sklep_app"
done
dropuser sklep_app
psql -X -d sklep -Atc "SELECT 'wlasciciel=' || tableowner FROM pg_tables WHERE tablename = 'zamowienia'"
# oczekiwane: owner of database sklep
# oczekiwane: wlasciciel=admin
```

Odwracalna blokada zamiast usunięcia:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17172
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17172 PGUSER=admin
createuser sklep_app
psql -X -d postgres -qc "ALTER ROLE sklep_app NOLOGIN"
{ psql -X -U sklep_app -d postgres -c "SELECT 1" 2>&1 || true; } | grep -o 'is not permitted to log in'
# oczekiwane: is not permitted to log in
```

Usunięcie roli w klastrze projektu (ilustracja, wartości ze zlecenia):

```bash
dropuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --if-exists sklep_test
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Zakładanie ról: skill `createuser`; usuwanie baz: skill `dropdb`; zapytania o role i uprawnienia: skill `psql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropuser` · danaco-id-0129 · plik `SKILL.md`
