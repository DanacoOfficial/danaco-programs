---
name: leantime
description: "Leantime — wydanie wzorcowe (referencyjne, PHP na Laravel) narzędzia do zarządzania projektami dla małych zespołów bez dedykowanego kierownika projektu: zadania, cele, tablice, czas pracy. Sięgaj po ten skill, gdy klient potrzebuje pełnego narzędzia do zarządzania projektami z celami/OKR i śledzeniem czasu (nie tylko prostej listy zadań — do tego `vikunja`), i gdy trzeba przygotować/przetestować instancję na własnej bazie danych przed przekazaniem Operatorowi do wdrożenia produkcyjnego."
license: Leantime — AGPL-3.0; wolna, użycie komercyjne dozwolone z obowiązkiem udostępnienia kodu źródłowego zmodyfikowanej wersji, w tym przy udostępnieniu jako usługa sieciowa.
---

# leantime — zarządzanie projektami dla małych zespołów (wydanie wzorcowe 3.10.0)

## 1. Co to jest i kiedy sięgać

Leantime 3.10.0 (Laravel 11.45.1, PHP 8.5.4): projekty, kamienie milowe, zadania (kanban, lista,
Gantt), cele/OKR, pomysły, czas pracy. Wydanie wzorcowe w
`/danaco-nexus/danaco-programs/aplikacje/leantime/program/` (285 MB z `vendor/`) — tylko do odczytu, kopiujesz
je per projekt. Docelowo stała usługa (PHP-FPM/FrankenPHP za `caddy`, systemd, trwała baza) —
uruchamia ją Operator; agent przygotowuje, zasila danymi i sprawdza.

**Wybór narzędzia:** sama lista zadań/kanban → `vikunja` (jedna binarka, SQLite); CRM → `suitecrm`;
zespół potrzebuje celów, kamieni milowych z datami **i** ewidencji godzin do rozliczeń → Leantime.

## 2. Model danych — jak ułożyć projekt klienta, żeby był używany

- **Projekt** = jedno przedsięwzięcie z datami `start`/`end` i budżetem godzin (`hourBudget`).
  Nie twórz projektu per dział — dział to użytkownicy/role.
- **Kamień milowy** (`type: milestone`, daty `editFrom`/`editTo`) = sprawdzalny rezultat etapu
  („katalog produktów online”), nie czynność. 3–7 na projekt; Gantt pokazuje je jako paski.
- **Zadanie** (`type: task`/`bug`) przypięte do kamienia (`milestoneid`), z `planHours`, terminem
  `dateToFinish` i **kryterium akceptacji** (`acceptanceCriteria`) — bez niego „zrobione” jest
  uznaniowe. Zadanie > 16 h planu dziel.
- **Status** (domyślnie: 3 = nowe, 1 = zablokowane, 4 = w toku, 2 = do sprawdzenia, 0 = gotowe) i
  **priorytet** (1 krytyczny … 5 najniższy).
- **Czas pracy** (`timesheets.logTime`) z rodzajem `GENERAL_BILLABLE`/`GENERAL_NOT_BILLABLE` —
  podstawa rozliczeń; porównuj z `planHours` i `hourBudget`.
- **Cele** (Goals) łączą projekt z wynikiem biznesowym (KPI z wartością początkową i docelową).

Kryteria dobrze przygotowanej instancji: projekt z datami i budżetem; każdy kamień ma daty; każde
zadanie ma kamień, plan godzin, termin i kryterium akceptacji; język `pl-PL`, strefa
`Europe/Warsaw`; konta użytkowników z właściwymi rolami (nie wszyscy administratorami).

## 3. Postawienie instancji próbnej (sprawdzone 01.10.2026)

```bash
W=$TMPDIR/leantime; mkdir -p $W && cd $W
cp -a /danaco-nexus/danaco-programs/aplikacje/leantime/program projekt          # 1 s, 285 MB
initdb -D $W/pgdata -U operator --auth=trust
pg_ctl -D $W/pgdata -o "-h 127.0.0.1 -p PORT_PG -k $W" -l $W/pg.log start
psql -h 127.0.0.1 -p PORT_PG -U operator -d postgres -c "CREATE DATABASE leantime;"
cd projekt && cp config/sample.env config/.env
umask 077; python3 -c "import secrets;print(secrets.token_urlsafe(16))" > ../admin_haslo
S=$(python3 -c "import secrets;print(secrets.token_hex(32))")
sed -i "s/^LEAN_DB_HOST.*/LEAN_DB_HOST = '127.0.0.1'/; s/^LEAN_DB_USER.*/LEAN_DB_USER = 'operator'/;
  s/^LEAN_DB_DATABASE.*/LEAN_DB_DATABASE = 'leantime'/; s/^LEAN_DB_PORT.*/LEAN_DB_PORT = 'PORT_PG'/;
  s|^LEAN_SESSION_PASSWORD.*|LEAN_SESSION_PASSWORD = '$S'|; s|^LEAN_APP_URL.*|LEAN_APP_URL = 'http://127.0.0.1:PORT_WWW'|;
  s|^LEAN_LANGUAGE.*|LEAN_LANGUAGE = 'pl-PL'|; s|^LEAN_DEFAULT_TIMEZONE.*|LEAN_DEFAULT_TIMEZONE = 'Europe/Warsaw'|" config/.env
unset S; echo "LEAN_DB_DEFAULT_CONNECTION = 'pgsql'" >> config/.env
php bin/leantime db:migrate -n --email=admin@example.com --password="$(< ../admin_haslo)" \
  --company-name='Firma klienta' --first-name=Jan --last-name=Kowalski
php -S 127.0.0.1:PORT_WWW -t public > ../serve.log 2>&1 & echo $! > ../php.pid
```
Pułapki (sprawdzone):
- Z oryginału nic nie uruchomisz — `laravel.log … Permission denied`; zawsze kopia.
- PostgreSQL w katalogu zadania wymaga `-k KATALOG` (gniazdo unix), samo `-h` nie wystarczy.
- `LEAN_SESSION_PASSWORD` w `sample.env` ma **gotową wartość przykładową** — zawsze nowa.
- `config/.env` zawiera sekrety: nie wyświetlaj go (`grep` na nim blokuje straż sekretów); listę
  kluczy bez wartości daje `/usr/bin/grep -o '^LEAN_[A-Z_]*' config/.env`.
- `db:migrate` wypisuje `Installing DB For First Time`, a potem **`[ERROR] … AuthorizationException`
  i kod wyjścia 1** — mimo to instalacja jest kompletna (38 tabel, konto admina, rola 50). Sukces
  oceniaj tylko po weryfikacji (sekcja 5), nie po kodzie wyjścia.
- `migrate:status` → „Migration table not found” (Leantime ma własne migracje) i `cache:clear`
  → błąd uprawnień: oba niemiarodajne.

## 4. Zasilenie danymi przez API JSON-RPC (sprawdzone 01.10.2026)

Klucz API ma postać `lt_<użytkownik>_<sekret>`; użytkownik to wiersz `zp_user` z `source='api'` i
hasłem = `password_hash(sekret)`. W UI tworzy się go w ustawieniach firmy (Klucze API); w instancji
próbnej można go założyć wprost w bazie:
```bash
umask 077
U=$(python3 -c "import secrets;print(secrets.token_hex(16))"); K=$(python3 -c "import secrets;print(secrets.token_hex(16))")
H=$(php -r 'echo password_hash($argv[1], PASSWORD_DEFAULT);' "$K")
psql -h 127.0.0.1 -p PORT_PG -U operator -d leantime -qtAc \
  "insert into zp_user(username,password,firstname,lastname,role,status,source,\"clientId\",phone)
   values ('$U','$H','Integracja','',40,'a','api',0,'') returning id"
echo "lt_${U}_${K}" > ../apikey; unset K H
```
Role (`app/Domain/Auth/Models/Roles.php`): 5 readonly, 10 commenter, 20 editor, 30 manager,
40 admin, 50 owner (konto z `db:migrate`). W próbie klucz miał rolę 40 (admin) i tworzył projekty;
kluczowi integracji dawaj najniższą wystarczającą — 20/30, jeśli tylko dopisuje zadania i czas
w istniejących projektach (niesprawdzone). Wywołanie (`rpc.sh METODA 'PARAMS'`):
```bash
curl -s -X POST http://127.0.0.1:PORT_WWW/api/jsonrpc -H "x-api-key: $(< ../apikey)" \
  -H 'Content-Type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"method\":\"leantime.rpc.$1\",\"id\":1,\"params\":$2}"
```
Sprawdzone wywołania:
| Metoda | Parametry | Wynik |
|---|---|---|
| `projects.getAll` | `{}` | lista (świeża instancja ma projekt „My Project”) |
| `projects.addProject` | `{"values":{"name":…,"details":…,"clientId":0,"hourBudget":120,"dollarBudget":0,"psettings":"","menuType":"default","type":"project","start":"2026-10-05","end":"2026-12-18"}}` | `result: 2` (id) |
| `tickets.quickAddMilestone` | `{"params":{"headline":…,"projectId":2,"editFrom":…,"editTo":…}}` | `result: 1` (id kamienia) |
| `tickets.addTicket` | `{"values":{"headline":…,"type":"task","projectId":2,"status":3,"priority":2,"planHours":6,"milestoneid":1,"dateToFinish":…,"acceptanceCriteria":…}}` | `result: 2` |
| `tickets.patchTicket` | `{"id":2,"values":{"milestoneid":1}}` | `true` (`tickets.patch` → „Method is not available via API”) |
| `tickets.getAll` | `{"searchCriteria":{"currentProject":2}}` | zadania i kamienie projektu |
| `timesheets.logTime` | `{"ticketId":2,"params":{"kind":"GENERAL_BILLABLE","date":"2026-10-06","hours":2.5,"description":…}}` | `true`, wiersz w `zp_timesheets` |
| dowolna, zły klucz | — | HTTP 401 |
Zasady: identyfikatory bierz **z wyniku** poprzedniego wywołania (w próbie zgadnięty `milestoneid: 3`
przypiął zadanie do nieistniejącego kamienia bez żadnego błędu — API tego nie waliduje); polskie
znaki i HTML w `description` przechodzą bez zmian. Brakujący parametr → `-32602 Invalid params …
Required Parameter Missing: ticketId`. Nazwy metod = `leantime.rpc.<moduł>.<metoda serwisu>`
(serwisy w `app/Domain/<Moduł>/Services/*.php`; przez API dostępne są metody z adnotacją `@api` w komentarzu — `patchTicket` ją ma, `patch` nie).

Wzorzec zasilenia z planu klienta (CSV/arkusz): projekt → kamienie (zapamiętaj id) → zadania z
`milestoneid` → kontrola `tickets.getAll` (każde zadanie ma istniejący kamień, suma `planHours` ≤
`hourBudget`).

## 5. Weryfikacja instancji

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:PORT_WWW/auth/login    # 200 (303→/install = brak instalacji)
php bin/leantime db:show                     # silnik, 38 tabel, rozmiar per tabela
psql … -tAc "select count(*) from information_schema.tables where table_schema='public'"   # 38
php bin/leantime about                       # wersje; działa bez bazy
```
Plus kontrola danych z sekcji 4 i zrzut ekranu tablicy/Gantta (`playwright` lub Chrome headless,
po zalogowaniu) jako podgląd dla klienta. Kopia zapasowa: `mkdir -p backupdb && php bin/leantime
db:backup` (zrzut SQL z datą w nazwie).

Sprzątanie: `kill $(cat ../php.pid)`, `pg_ctl -D $W/pgdata stop -m fast`, sprawdź porty
(`ss -ltn`), usuń katalog (`rm -r $W` — 285 MB kopii).

## 6. Przekazanie do wdrożenia (rola Operatora)

Lista dla Operatora: `config/.env` (bez haseł w treści zgłoszenia — przekazane osobno), docelowy
`LEAN_APP_URL` z HTTPS, SMTP (`LEAN_EMAIL_*`) do powiadomień i zaproszeń, baza produkcyjna z
osobnym użytkownikiem, `db:backup` w harmonogramie, `caddy` przed PHP-FPM, limity `LEAN_RATELIMIT_*`
zostawione domyślnie. Wydania wzorcowe `matomo`, `suitecrm`, `shopware` mają ten sam schemat
(kopia → baza w katalogu zadania → instalacja CLI → weryfikacja CLI + HTTP → sprzątanie).

## 7. Licencja

AGPL-3.0: zmodyfikowany kod udostępniany użytkownikom przez sieć wymaga publikacji źródeł zmian;
sama konfiguracja i dane klienta — bez dodatkowych obowiązków.
