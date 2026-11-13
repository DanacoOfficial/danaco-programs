---
name: openproject-run
description: "openproject-run uruchamia polecenia bundle exec (rake, rails, runner, good_job) w kopii OpenProject 17.8 z Ruby 4.0.6 z paczki: migracje, dane startowe, serwer Puma, konsola rails i token API. OpenProject to rozbudowane zarządzanie projektami: wykres Gantta, pakiety prac, tablice agile i Scrum, czas pracy, wiki, spotkania, API v3. Sięgaj po ten skill, gdy klient potrzebuje narzędzia do projektów, harmonogramu i czasu pracy, gdy trzeba postawić instancję OpenProject z własną bazą PostgreSQL, utworzyć token API, dodać projekt przez API albo gdy zwraca 400, 401 lub błąd migracji, także gdy mowa tylko o Gantcie dla klienta. Proste listy zadań to vikunja, ERP to odoo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1095
  program: openproject-run
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "17.8.0"
---

# openproject-run

`openproject-run` jest cienką nakładką: ustawia `BUNDLE_PATH`, `BUNDLE_GEMFILE`, `RAILS_ENV=production`, `BUNDLE_FROZEN=true` i PATH do Ruby 4.0.6 z paczki, wchodzi do katalogu aplikacji i wykonuje `bundle exec "$@"`. Wydanie wzorcowe w `/danaco-nexus/danaco-programs/applications/openproject/program/openproject` jest tylko do odczytu: instancja to kopia w katalogu projektu z własną bazą PostgreSQL.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| nakładka | `/danaco-nexus/danaco-programs/bin/openproject-run` |
| aplikacja | OpenProject 17.8.0, Ruby 4.0.6 w `vendor/ruby-4.0.6`, gemy w `vendor/bundle` (407 gemów) |
| kopia | 1,3 GB, `cp -a` ok. 3 s |
| baza | tylko PostgreSQL; klaster próbny zakłada `initdb` w katalogu zadania |
| czasy | `db:migrate` ok. 10 s, `db:seed` ok. 12 s, start Puma ok. 16 s, `rails runner` ok. 13 s |
| tryb | domyślnie `RAILS_ENV=production`, gemy zamrożone (`BUNDLE_FROZEN=true`) |

## Przepływ pracy

1. Skopiuj wydanie do katalogu projektu: `nice -n 19 ionice -c3 cp -a …/program/openproject projekt/openproject`.
2. Ustaw zmienne: `OPENPROJECT_DIR` (zawsze kopia, nigdy katalog programów), `DATABASE_URL`, `SECRET_KEY_BASE` (z `python3 -c "import secrets; print(secrets.token_hex(64))"`), `OPENPROJECT_DEFAULT__LANGUAGE=pl`, `OPENPROJECT_HOST__NAME` (adres z portem, pod którym przychodzą żądania), `OPENPROJECT_HTTPS`. Szablon: `assets/srodowisko.env.szablon`.
3. Dwa osobne wywołania: `openproject-run rake db:migrate`, potem `openproject-run rake db:seed`. Połączone w jednym wywołaniu przerwały seed danych demonstracyjnych.
4. Serwer: `openproject-run rails server -u puma -b 127.0.0.1 -p PORT -P puma.pid`; produkcyjnie Caddy z `reverse_proxy` przed Pumą i osobny proces `openproject-run good_job start` dla zadań w tle (e-maile).
5. Token API do skryptów: `scripts/token-api.sh KATALOG`; API v3 wymaga `apikey:TOKEN` w Basic, nie hasła konta.
6. Zmień hasło konta `danaco-official` od razu (seed ustawia `admin` i wymusza zmianę przy pierwszym logowaniu).
7. Po pracy zatrzymaj Pumę przez PID z pliku (`kill $(cat puma.pid)`) i klaster `pg_ctl -m fast stop`.

## Przepisy

### Nakładka i środowisko

```bash przepis
D=/danaco-nexus/danaco-programs/applications/openproject/program/openproject
OPENPROJECT_DIR=$D SECRET_KEY_BASE=x openproject-run ruby -v | cut -c1-10
OPENPROJECT_DIR=$D SECRET_KEY_BASE=x openproject-run env | grep -E "^(RAILS_ENV|BUNDLE_FROZEN)="
# oczekiwane: ruby 4.0.6
# oczekiwane: RAILS_ENV=production
# oczekiwane: BUNDLE_FROZEN=true
```

### Zadania rake bez bazy

```bash przepis
D=/danaco-nexus/danaco-programs/applications/openproject/program/openproject
OPENPROJECT_DIR=$D SECRET_KEY_BASE=x openproject-run rake -T db | grep -o "^rake db:migrate " | head -1
# oczekiwane: rake db:migrate
```

`rake -T` wypisuje zadania bez łączenia z bazą i bez zapisu, więc działa na wydaniu wzorcowym tylko do odczytu. Komendy zmieniające stan (`db:migrate`, `rails server`) uruchamiaj wyłącznie w kopii.

### Bez OPENPROJECT_DIR nakładka pracuje w bieżącym katalogu

```bash przepis
mkdir pusty && cd pusty
openproject-run rake -T > wynik.txt 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
```

Bez `OPENPROJECT_DIR` nakładka szuka `Gemfile` w bieżącym katalogu i kończy się błędem Bundlera. Zawsze ustawiaj zmienną na kopię.

### Pełna instancja: baza, migracje, serwer, token i API

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/postaw-instancje.sh" "$PWD/inst" 20905 20906 300 > postaw.log 2>&1 || { tail -5 postaw.log; exit 1; }
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-instancje.sh" "$PWD/inst" > /dev/null 2>&1' EXIT
tail -1 postaw.log | cut -c1-30
curl -s http://127.0.0.1:20906/login | grep -o "<title>[^<]*"
curl -s -o /dev/null -w "api bez klucza: %{http_code}\n" http://127.0.0.1:20906/api/v3
curl -s -o /dev/null -w "zły host: %{http_code}\n" -H "Host: inny.pl" http://127.0.0.1:20906/login
T=$(cat inst/op.token)
curl -s -u "apikey:$T" http://127.0.0.1:20906/api/v3/users/me | jq -r '.login + " " + .language'
curl -s -u "apikey:$T" -X POST http://127.0.0.1:20906/api/v3/projects -H "Content-Type: application/json" \
  -d '{"name":"Wdrożenie CRM","identifier":"wdrozenie-crm"}' | jq -r '._type + " " + .identifier'
curl -s -u "apikey:$T" http://127.0.0.1:20906/api/v3/projects | jq -r '.total'
curl -s -u "admin:admin" -o /dev/null -w "Basic z hasłem: %{http_code}\n" http://127.0.0.1:20906/api/v3/users/me
# oczekiwane: instancja gotowa
# oczekiwane: <title>Logowanie | OpenProject
# oczekiwane: api bez klucza: 401
# oczekiwane: zły host: 400
# oczekiwane: admin pl
# oczekiwane: Project wdrozenie-crm
# oczekiwane: 3
# oczekiwane: Basic z hasłem: 401
```

Przepis kopiuje 1,3 GB i trwa ok. 90 s. Seed zakłada projekty demonstracyjne (`demo-project`, `your-scrum-project`), więc po dodaniu własnego jest ich 3. Skrypt zatrzymuje serwer i klaster przez `trap`, a Puma sama kończy się po limicie czasu życia (300 s).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not locate Gemfile` albo błąd Bundlera | brak `OPENPROJECT_DIR`, nakładka pracuje w bieżącym katalogu | ustaw `OPENPROJECT_DIR` na kopię |
| pliki `tmp/`, `log/`, `files/` w katalogu programów | nakładka uruchomiona w wydaniu wzorcowym | zawsze kopia, wydanie wzorcowe tylko do `ruby -v` i `rake -T` |
| 400 na każdej stronie | `OPENPROJECT_HOST__NAME` różni się od adresu żądania | dokładnie host z portem; `curl -H "Host: inny.pl"` odtwarza błąd |
| API 401 z hasłem | API v3 wymaga tokenu | `-u "apikey:TOKEN"` |
| `rake db:migrate` uderza w cudzą bazę | `RAILS_ENV=production` i `DATABASE_URL` z otoczenia | sprawdź `echo "$DATABASE_URL" \| sed 's/:[^:@]*@/:***@/'` przed migracją |
| seed nie zakłada danych demonstracyjnych | migracja i seed w jednym wywołaniu | dwa osobne wywołania |
| `op.token` powstaje w katalogu aplikacji | `rails runner` pracuje w katalogu aplikacji | ścieżka bezwzględna, jak w `scripts/token-api.sh` |
| wtyczki nie da się dodać | gemy zamrożone | własna kopia aplikacji z odmrożonym Bundlerem, poza tym przepływem |
| powiadomienia e-mail nie wychodzą | brak procesu zadań w tle | `openproject-run good_job start` |
| wolny pierwszy start | ładowanie Rails ok. 16 s | cierpliwie, nie restartuj w pętli |

## Pliki paczki

- `references/instancja-i-baza.md` — kopia, klaster PostgreSQL, zmienne środowiska, migracje i seed, sprzątanie; sięgnij, gdy stawiasz instancję ręcznie albo dla klienta.
- `references/api-i-administracja.md` — token API, API v3 (projekty, użytkownicy), konsola rails, hasło administratora; sięgnij, gdy automatyzujesz OpenProject albo zakładasz konta i projekty.
- `references/produkcja-i-diagnoza.md` — Puma, Caddy, HTTPS, procesy w tle, kopie, aktualizacje, diagnoza błędów; sięgnij, gdy instancja ma działać u klienta albo coś nie działa.
- `scripts/postaw-instancje.sh` — kopia, klaster, migracje, seed, Puma i token w jednym wywołaniu.
- `scripts/zatrzymaj-instancje.sh` — zatrzymanie serwera i klastra.
- `scripts/token-api.sh` — token API konta `danaco-official` zapisany w pliku 600.
- `assets/srodowisko.env.szablon` — szablon zmiennych produkcyjnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openproject-run` · danaco-id-1095 · plik `SKILL.md`
