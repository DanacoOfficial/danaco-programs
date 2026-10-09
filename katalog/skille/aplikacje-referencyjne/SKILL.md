---
name: aplikacje-referencyjne
description: "Sześć gotowych aplikacji biznesowych do skopiowania per projekt (`/danaco-nexus/danaco-programs/aplikacje/<nazwa>/program`): sklep Bagisto, rezerwacje Easy!Appointments, faktury InvoiceShelf, CRM Krayin, projekty OpenProject (`openproject-run`) i zbieranie błędów GlitchTip (`glitchtip-manage`). Uczy doboru aplikacji do potrzeby klienta, wzorca „kopia + własna baza + własny port”, oraz tego, co naprawdę działa na tym serwerze (sprawdzone 02.10.2026): InvoiceShelf, OpenProject i GlitchTip na PostgreSQL z klastra próbnego, Bagisto/Krayin/Easy!Appointments tylko na MariaDB (usługa systemowa właściciela; prywatną blokuje AppArmor). Sięgaj po ten skill przy „gotowy sklep/CRM/fakturowanie/rezerwacje/zarządzanie projektami/Sentry dla klienta”, „postaw aplikację z wydania wzorcowego”, „dlaczego instalator pada na PostgreSQL”. Frappe CRM → `bench`; ERP → `odoo`; zadania → `vikunja`."
---

# Aplikacje referencyjne — dobór, kopia, uruchomienie

## 1. Co jest i do czego

| Aplikacja | Do czego | Stos | Baza na tym serwerze | Licencja | Rozmiar kopii |
|---|---|---|---|---|---|
| **Bagisto** 2.4.7 | sklep B2C, wiele kanałów i języków, marketplace | Laravel 12.61 + Vue | **MariaDB** (na PostgreSQL migracje padają) | MIT | 390 MB |
| **Easy!Appointments** 1.6.0 | rezerwacje wizyt (gabinet, salon), Google Calendar | PHP/CodeIgniter | **MariaDB** (sterownik `mysqli` w kodzie) | GPL-3.0 | 32 MB |
| **InvoiceShelf** 2.4.6 | faktury, oferty, wydatki, panel klienta | Laravel 13.15 | PostgreSQL ✔, MariaDB, SQLite | AGPL-3.0 | 146 MB |
| **Krayin** 2.2.6 | prosty CRM: leady, lejek, oferty | Laravel 12.66 | **MariaDB** (na PostgreSQL migracje padają) | MIT | 507 MB |
| **OpenProject** 17.8.0 | projekty: Gantt, agile, czas pracy, wiki | Rails, Ruby 4.0.6 w paczce | PostgreSQL ✔ (tylko) | GPL-3.0 | 1,4 GB |
| **GlitchTip** 6.2.6 | błędy aplikacji zgodne z SDK Sentry, monitoring dostępności | Django 6.0.8 + Angular | PostgreSQL ✔ (tylko) | MIT | 25 MB (+ środowisko) |

`/danaco-nexus/danaco-programs/web/<nazwa>` to dowiązania do `/danaco-nexus/danaco-programs/aplikacje/<nazwa>`. Każda
aplikacja ma `README.md` z poleceniami i datą weryfikacji. Polecenia w PATH mają tylko OpenProject
i GlitchTip; pozostałe uruchamia się `php artisan` (`php` = PHP 8.5.4, `/danaco-nexus/danaco-programs/bin/php`).

### Jak dobrać aplikację

1. **Potrzeba klienta, nie lista funkcji.** Faktury z KSeF i księgowością → `odoo`, nie InvoiceShelf
   (w kodzie InvoiceShelf brak KSeF — `grep -ri ksef app/` nic nie znajduje). Prosty sklep z paroma produktami → WooCommerce
   (`wordpress-woocommerce`) zwykle tańszy w utrzymaniu niż Bagisto. CRM z ERP obok → `bench`
   (Frappe); sam lejek sprzedaży → Krayin albo Twenty.
2. **Baza danych, którą da się utrzymać.** Aplikacja wymagająca MariaDB oznacza usługę MariaDB
   w produkcji klienta. Na tym serwerze MariaDB włącza właściciel — zaplanuj to przed obietnicą
   terminu.
3. **Licencja.** AGPL (InvoiceShelf) — zmieniony kod trzeba udostępnić użytkownikom usługi
   sieciowej; MIT/GPL — bez tego wymogu dla oprogramowania działającego tylko na serwerze.
4. **Koszt utrzymania**: aktualizacje (migracje przy każdej wersji), kopie, procesy w tle
   (kolejki, cron), poczta wychodząca. OpenProject i GlitchTip potrzebują stale działającego
   procesu pracownika.
5. **Rozmiar i zasoby**: OpenProject — 1,4 GB kodu, Puma w trybie klastrowym (2 procesy), start
   ok. 24 s; GlitchTip — lekki.

## 2. Wzorzec pracy: kopia, własna baza, własny port

1. `cp -a /danaco-nexus/danaco-programs/aplikacje/<nazwa>/program <projekt>/<nazwa>` — oryginał jest tylko do
   odczytu i **nigdy** nie jest uruchamiany. Kopie trwają sekundy (InvoiceShelf 0,4 s, Bagisto
   0,8 s, OpenProject 4 s z `nice`/`ionice`).
2. Baza per aplikacja (osobna baza i osobne konto w produkcji).
3. Konfiguracja w `.env`/zmiennych środowiskowych; sekrety (`APP_KEY`, `SECRET_KEY`,
   `SECRET_KEY_BASE`) generowane, w plikach 600.
4. Port z przydzielonego zakresu, nasłuch tylko 127.0.0.1; domena przez `caddy` (`reverse_proxy`).
5. Po próbie: zatrzymaj procesy po PID, zatrzymaj klaster, `rm -r` kopii (do 1,9 GB).

`OPENPROJECT_DIR` i `GLITCHTIP_DIR` **zawsze** wskazują kopię — nakładki domyślnie biorą bieżący
katalog; uruchomione w katalogu programów próbowałyby pisać `tmp/`, `log/`, `static/` do oryginału.

### Baza danych na tym serwerze

- **PostgreSQL — klaster próbny** (sprawdzone):
  ```bash
  A=$TMPDIR/apl; mkdir -p $A
  initdb -D $A/pg -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >/dev/null
  pg_ctl -D $A/pg -l $A/pg.log -o "-p 18060 -k $A -c listen_addresses=127.0.0.1" -w start
  for d in invoiceshelf openproject glitchtip; do createdb -h 127.0.0.1 -p 18060 -U postgres $d; done
  ```
  `trust` tylko w próbie; w produkcji konto z hasłem.
- **MariaDB** — usługa `mariadb` jest wyłączona. Prywatna instancja w `$TMPDIR` nie wystartuje:
  profil AppArmor `mariadbd` blokuje zapis poza katalogami systemowymi (dziennik jądra:
  `apparmor="DENIED" … profile="mariadbd" name="…/ddl_recovery.log"`). Dla Bagisto, Krayina
  i Easy!Appointments: właściciel serwera włącza usługę i zakłada konto per projekt
  (`/danaco-nexus/danaco-programs/serwery/mariadb/README.md`). Nie obchodź profilu AppArmor.

## 3. Przepisy (sprawdzone 02.10.2026, klaster PostgreSQL na 127.0.0.1:18060)

### 3.1 InvoiceShelf na PostgreSQL

```bash
cp -a /danaco-nexus/danaco-programs/aplikacje/invoiceshelf/program inv && cd inv
cp .env.example .env
sed -i -E 's/^DB_CONNECTION=.*/DB_CONNECTION=pgsql/; s/^DB_HOST=.*/DB_HOST=127.0.0.1/; s/^DB_PORT=.*/DB_PORT=18060/;
  s/^DB_DATABASE=.*/DB_DATABASE=invoiceshelf/; s/^DB_USERNAME=.*/DB_USERNAME=postgres/; s/^DB_PASSWORD=.*/DB_PASSWORD=x/' .env
php artisan --version                   # Laravel Framework 13.15.0
php artisan key:generate --force
php artisan migrate --force             # 155 migracji, 44 tabele, 0,3 s
php artisan serve --host=127.0.0.1 --port=18061 &
curl -s http://127.0.0.1:18061/api/v1/app/version     # {"version":"2.4.6","channel":"stable","containerized":false}
curl -s http://127.0.0.1:18061/api/v1/installation/requirements   # PHP 8.5.4 ≥ 8.4.1, wszystkie rozszerzenia true
curl -s http://127.0.0.1:18061/api/v1/installation/permissions    # "errors":true — patrz niżej
```

`/` → 302, `/installation` → 200 (kreator w przeglądarce). Kreator sprawdza prawa:
`storage/framework/`, `storage/logs/`, `bootstrap/cache/` muszą mieć 775 — po `cp -a` z wydania mają
755 (`"isSet":false`, `"errors":true`). Napraw przed kreatorem: `chmod -R 775 storage bootstrap/cache`
(w produkcji właścicielem jest użytkownik procesu PHP). Kreator dalej: baza, domena, konto, firma
(`POST /api/v1/installation/...`). Produkcja: FrankenPHP zamiast `artisan serve` (skill `frankenphp`),
`APP_ENV=production`, `APP_DEBUG=false`, kolejka i harmonogram (`php artisan schedule:run` z crona).

### 3.2 Bagisto i Krayin — PostgreSQL nie przejdzie

```bash
php artisan bagisto:install -n --skip-env-check --skip-cloud-promotion     # kod 1
# 110 migracji DONE, potem: SQLSTATE[42703]: Undefined column: … column "locales/" does not exist
php artisan krayin-crm:install -n --skip-env-check                          # kod 1
# 42 migracje DONE, potem: SQLSTATE[42P01]: … missing FROM-clause entry for table "lead_stages"
```

Przyczyna: surowy SQL pod MySQL — w Bagisto `CONCAT("locales/", …)` (w PostgreSQL podwójny
cudzysłów oznacza kolumnę), w Krayinie `UPDATE … JOIN`. To nie konfiguracja; poprawianie migracji
oznacza utrzymywanie własnej odnogi kodu. Decyzja: MariaDB albo inna aplikacja.

Na MariaDB (wg README aplikacji, sprawdzone 28.09.2026 na serwerze testowym):
`DB_CONNECTION=mysql`, baza i konto per projekt, potem te same polecenia instalatora.

### 3.3 Easy!Appointments

```bash
grep -n dbdriver /danaco-nexus/danaco-programs/aplikacje/easyappointments/program/application/config/database.php
# 56:$db['default']['dbdriver'] = 'mysqli';
```

Sterownik bazy jest wpisany w kod, nie w `config.php` — tylko MySQL/MariaDB. Konfiguracja:
`config.php` z `config-sample.php` (`BASE_URL`, `DB_HOST`, `DB_NAME`, `DB_USERNAME`,
`DB_PASSWORD`). Bez działającej bazy już strona kreatora kończy się błędem 500.

### 3.4 OpenProject

```bash
nice -n 19 ionice -c3 cp -a /danaco-nexus/danaco-programs/aplikacje/openproject/program/openproject op      # 4 s
export OPENPROJECT_DIR=$PWD/op DATABASE_URL=postgres://postgres:x@127.0.0.1:18060/openproject \
  SECRET_KEY_BASE=$(openssl rand -hex 64) OPENPROJECT_DEFAULT__LANGUAGE=pl \
  OPENPROJECT_HOST__NAME=127.0.0.1:18063 OPENPROJECT_HTTPS=false
nice -n 19 openproject-run rake db:migrate          # 17 s
nice -n 19 openproject-run rake db:seed             # 23 s — osobno, nie w jednym wywołaniu z migrate (README)
openproject-run rails server -u puma -b 127.0.0.1 -p 18063 -P $PWD/op-puma.pid &   # gotowy po ok. 24 s
curl -s http://127.0.0.1:18063/login | grep -o '<title>[^<]*'      # <title>Logowanie | OpenProject
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18063/api/v3                   # 401
curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: inny.pl' http://127.0.0.1:18063/login  # 400 (blokada hosta)
kill $(< op-puma.pid)                                # mistrz Pumy zamyka oba procesy
```

Token API bez przeglądarki (wartość do pliku, nie na ekran):

```bash
umask 077
openproject-run rails runner 'u = User.find_by!(login: "admin"); File.write("op.token", Token::API.create!(user: u).plain_value)'   # 26 s (rozruch Rails)
curl -s -u "apikey:$(< op.token)" http://127.0.0.1:18063/api/v3/users/me          # _type User, login admin, language pl
curl -s -u "apikey:$(< op.token)" -X POST http://127.0.0.1:18063/api/v3/projects \
  -H 'Content-Type: application/json' -d '{"name":"Wdrożenie CRM","identifier":"wdrozenie-crm"}'   # _type Project
```

API v3 przyjmuje uwierzytelnianie `apikey:<token>` (Basic), nie `admin:hasło` (401). Konto
z seeda: `admin` z hasłem z ustawienia `seed_admin_user_password` (domyślnie `admin`) i wymuszoną
zmianą przy pierwszym logowaniu (`app/seeders/admin_user_seeder.rb`) — zmień od razu.
`OPENPROJECT_HOST__NAME` musi być dokładnie adresem, pod którym przychodzą żądania (z portem),
inaczej 400. Produkcja: `OPENPROJECT_HTTPS=true`, Caddy przed Pumą, drugi proces
`openproject-run good_job start` (zadania w tle, e-maile).

### 3.5 GlitchTip — pełny łańcuch przyjęcia błędu

```bash
cp -a /danaco-nexus/danaco-programs/aplikacje/glitchtip/program gt && cd gt/backend
export GLITCHTIP_DIR=$PWD DATABASE_URL=postgres://postgres:x@127.0.0.1:18060/glitchtip \
  SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))") \
  GLITCHTIP_DOMAIN=http://127.0.0.1:18062 VALKEY_URL="" ALLOWED_HOSTS=127.0.0.1,localhost
glitchtip-manage --version                 # 6.0.8 — to wersja Django; GlitchTip to 6.2.6
nice -n 10 glitchtip-manage migrate        # 8,9 s (z partycjami tygodniowymi tabel)
glitchtip-manage createcachetable          # obowiązkowe bez Valkey
glitchtip-manage collectstatic --noinput   # 1,2 s
/danaco-nexus/danaco-programs/aplikacje/glitchtip/srodowisko/bin/granian --interface asginl glitchtip.asgi:application \
  --host 127.0.0.1 --port 18062 &          # baner: Cache/Queue: Database
glitchtip-manage runworker --scheduler &   # BEZ pracownika zdarzenia nie stają się zgłoszeniami
glitchtip-manage shell < proby/utworz-projekt-glitchtip.py      # wypisuje PROJECT_ID i DSN_PUBLIC_KEY
proby/wyslij-zdarzenie-glitchtip.sh 127.0.0.1:18062 "$PROJECT_ID" "$DSN_PUBLIC_KEY"   # kod 200
```

Wynik: `/` 200, `/api/0/` 200; po kilku sekundach w bazie zgłoszenie `ValueError: Niepoprawny NIP
w fakturze FV/1/2026` (poziom error); drugie zdarzenie o tej samej treści zwiększa licznik
zgłoszenia do 2 (grupowanie). Bez `ALLOWED_HOSTS` każde polecenie ostrzega `ALLOWED_HOSTS is the
wildcard default`. DSN do SDK aplikacji klienta: `http://<DSN_PUBLIC_KEY>@<host>/<PROJECT_ID>`
(`sentry-sdk` w Pythonie, `@sentry/node`, `sentry/sentry-php`). Zatrzymanie: PID-y granian
(główny i pracownik) oraz `manage.py runworker` — szukaj po ścieżce kopii, nie wzorcem pasującym
do własnej powłoki.

## 4. Kryteria gotowości instancji dla klienta

1. Baza i konto per projekt, hasła w plikach 600, kopia bazy i plików (`storage/`, załączniki)
   cyklicznie i przed aktualizacją; próba odtworzenia.
2. Tryb produkcyjny: Laravel `APP_ENV=production`, `APP_DEBUG=false`, `php artisan optimize`;
   OpenProject `RAILS_ENV=production` (nakładka ustawia); GlitchTip z `ALLOWED_HOSTS`.
3. Procesy w tle uruchomione i nadzorowane (systemd projektu): kolejki Laravela, `schedule:run`,
   `good_job`, `runworker --scheduler`.
4. Poczta wychodząca skonfigurowana i sprawdzona (powiadomienia, reset hasła).
5. Konto administratora z silnym hasłem, domyślne konta (`admin/admin`) zmienione.
6. Domena przez Caddy z TLS; aplikacja na 127.0.0.1.
7. Język polski, strefa `Europe/Warsaw`, waluta PLN tam, gdzie aplikacja to ma.
8. Test dymny (`playwright-mcp`): logowanie, główna ścieżka (zamówienie, faktura, zgłoszenie).

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `column "locales/" does not exist` (Bagisto) | MySQL-owy SQL w migracji | MariaDB |
| `missing FROM-clause entry for table "lead_stages"` (Krayin) | `UPDATE … JOIN` | MariaDB |
| 500 na kreatorze Easy!Appointments | brak MySQL/MariaDB | MariaDB |
| `ddl_recovery.log … Permission denied` przy prywatnej MariaDB | AppArmor `mariadbd` | usługa systemowa (właściciel) |
| kreator InvoiceShelf: błąd praw | 755 po `cp -a` | `chmod -R 775 storage bootstrap/cache` |
| OpenProject 400 | `OPENPROJECT_HOST__NAME` ≠ adres żądania | ustaw z portem |
| OpenProject API 401 z hasłem | API wymaga tokenu | `apikey:<token>` |
| GlitchTip przyjmuje (200), ale brak zgłoszeń | nie działa `runworker` | uruchom pracownika |
| błędy cache GlitchTip bez Valkey | brak tabeli cache | `createcachetable` |
| pliki `tmp/`, `log/` w katalogu programów | brak `OPENPROJECT_DIR`/`GLITCHTIP_DIR` | zmienna zawsze na kopię |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `frankenphp`, `php`, `composer` | produkcyjne serwowanie aplikacji Laravel/PHP |
| PostgreSQL (`initdb`, `pg_ctl`, `psql`) | baza InvoiceShelf, OpenProject, GlitchTip |
| `caddy` | domena i TLS przed aplikacją |
| `playwright-mcp` | test dymny po wdrożeniu |
| `odoo`, `bench`, `vikunja`, `wordpress-woocommerce` | alternatywy (ERP, Frappe CRM, zadania, sklep) |
| SDK Sentry w aplikacjach klienta | źródło zdarzeń dla GlitchTip |

## 7. Licencje

Bagisto, Krayin, GlitchTip — MIT; Easy!Appointments, OpenProject — GPL-3.0; InvoiceShelf —
AGPL-3.0 (udostępnienie zmienionego kodu użytkownikom usługi sieciowej — omów z klientem przed
modyfikacjami).
