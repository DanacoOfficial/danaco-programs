---
name: listmonk
description: "listmonk 6.2.0 — samodzielny menedżer newsletterów i list mailingowych (jedna binarka Go z panelem WWW i API, baza PostgreSQL): listy, subskrybenci z atrybutami JSON, segmenty zapytaniem SQL, szablony, kampanie z personalizacją, wysyłka testowa, API transakcyjne, import CSV, statystyki. Na serwerze Danaco to kopia wzorcowa — instancję stawia się w katalogu projektu (własny config.toml, własna baza, SMTP projektu); do prób prywatny PostgreSQL w $TMPDIR i Mailpit zamiast prawdziwej poczty. Sięgaj po ten skill przy „newsletter albo lista mailingowa klienta”, „kampanie e-mail z segmentacją subskrybentów”, „API do wysyłki wiadomości transakcyjnych”, „test kampanii z przechwyceniem poczty w Mailpit”, „import subskrybentów z CSV”, „własny system zamiast Mailchimpa”."
license: AGPL-3.0 — dla klienta oznacza obowiązek udostępnienia kodu źródłowego (w tym modyfikacji) użytkownikom usługi dostępnej przez sieć; sprawdź zgodność z modelem biznesowym klienta przed wdrożeniem jako część płatnej usługi zamkniętej.
---

# listmonk 6.2.0 — newslettery i listy mailingowe

Jedna binarka Go (20 MB) z wbudowanym panelem Vue i API REST; cały stan (subskrybenci, listy, kampanie,
ustawienia, szablony) trzyma w PostgreSQL. Na serwerze Danaco **nie działa jako stała usługa** — to
wzorzec do instancji w katalogu projektu klienta.

## 1. Do czego służy i kiedy go używać

- **Newsletter i listy mailingowe klienta** z pełną kontrolą nad danymi (RODO: dane w bazie projektu,
  nie w zewnętrznym SaaS).
- **Kampanie z segmentacją**: atrybuty subskrybentów w JSON (`attribs`), wybór odbiorców zapytaniem SQL
  (przepis 9), personalizacja szablonami Go (`{{ .Subscriber.FirstName }}`, `{{ .Subscriber.Attribs.miasto }}`).
- **Wiadomości transakcyjne z aplikacji** (potwierdzenie zamówienia, reset hasła) przez `POST /api/tx`
  z szablonem typu `tx` (przepis 12).
- **Test kampanii bez wysyłki na zewnątrz**: SMTP skierowane na Mailpit — sprawdzone od `--install` do
  odebranej wiadomości (przepisy 7–11).
- **Import subskrybentów z CSV** z raportem błędnych wierszy (przepis 13).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Newsletter jako dodatek do bloga lub płatnych treści | `ghost` (Ghost-CLI, Node 24 — skill `node24-i-ghost`) |
| Pojedyncze powiadomienia z serwera, skrypty | `msmtp` (wysyłka SMTP z wiersza poleceń) |
| Testowe przechwycenie poczty z dowolnej aplikacji | `mailpit` |
| Klient akceptuje usługę zewnętrzną i nie chce utrzymywać bazy | usługa zewnętrzna (poza serwerem) |
| Model biznesowy wymaga zamkniętych modyfikacji kodu | AGPL-3.0 może to wykluczać (sekcja 11) — ustal przed wdrożeniem |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `listmonk` → `/danaco-nexus/danaco-programs/bin/listmonk` (skrypt `sh`: `exec /danaco-nexus/danaco-programs/aplikacje/listmonk/program/listmonk "$@"`) |
| Program | `/danaco-nexus/danaco-programs/aplikacje/listmonk/program/listmonk` (+ `LICENSE`, `README.md`); identyczna kopia w `/danaco-nexus/danaco-programs/web/listmonk/program` |
| Wersja | `listmonk --version` → `v6.2.0 (ef0a7587 2026-06-26T10:21:29Z, linux/amd64)` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/devops.json`, wpis `listmonk` (dział `devops`); `kiedy_NIE_uzywac`: nie uruchamiać na stałe z katalogu programów |
| Opis | `/danaco-nexus/danaco-programs/aplikacje/listmonk/README.md` (kroki instancji projektu) |
| PostgreSQL | `initdb`, `pg_ctl`, `psql`, `createdb`, `pg_dump`, `pg_restore` (PostgreSQL 18.6) w `/danaco-nexus/danaco-programs/bin` |
| Poczta testowa | `mailpit` 1.31.3 (`/danaco-nexus/danaco-programs/bin/mailpit`) |
| Konfiguracja instancji | `config.toml` w katalogu instancji (`[app] address`, `[db] host/port/user/password/database/ssl_mode`); zmienne `LISTMONK_app__address`, `LISTMONK_db__host` itd. nadpisują plik |
| Konto administratora | tylko przy `--install`: `LISTMONK_ADMIN_USER`, `LISTMONK_ADMIN_PASSWORD` (nie w pliku) |

## 3. Pliki tymczasowe i pamięć podręczna

- listmonk nie ma pamięci podręcznej; wszystko jest w bazie. W katalogu instancji leżą tylko `config.toml`,
  dziennik (jeśli go przekierujesz) i — przy przechowywaniu mediów na dysku — katalog `uploads`
  (dostawca `filesystem`, komunikat `media upload provider: filesystem` przy starcie).
- Instancje próbne: katalog w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), prywatny klaster PostgreSQL
  tamże (pusty klaster z bazą listmonk zajął 49 MB), Mailpit z plikiem bazy w tym samym katalogu.
  Po próbie: zatrzymaj listmonk, Mailpit i `pg_ctl stop`, usuń katalog klastra.
- Instancja projektu: katalog projektu (np. `…/projekt/listmonk/`), baza PostgreSQL projektu, stałe
  uruchomienie przez jednostkę systemd projektu i Caddy przed nią (według README; tego wariantu nie
  sprawdzano w tej sesji). Nigdy z `/danaco-nexus/danaco-programs` ani z `~`.
- Hasła (bazy, tokeny API) trzymaj w plikach z prawami 600 w katalogu instancji albo w menedżerze sekretów
  projektu — nie w poleceniach zapisywanych do historii.

## 4. Przegląd opcji i podkomend

| Opcja | Działanie (`listmonk --help` 6.2.0) |
|---|---|
| `--config PLIK[,PLIK]` | plik(i) konfiguracji, łączone w kolejności; domyślnie `config.toml` |
| `--new-config` | zapisuje przykładowy plik pod ścieżką z `--config` |
| `--install` | zakłada schemat i konto administratora — **usuwa istniejące tabele listmonk** |
| `--idempotent` | z `--install`: nic nie robi, jeśli baza jest już zainstalowana |
| `--upgrade` | migracje schematu po zmianie wersji binarki |
| `--yes` | bez pytań przy `--install`/`--upgrade` |
| `--passive` | serwer bez przetwarzania kampanii (np. druga instancja do podglądu) |
| `--static-dir`, `--i18n-dir` | własne pliki statyczne (motyw strony publicznej), własne tłumaczenia |
| `--version` | wersja |
| (bez `--install`/`--upgrade`) | uruchamia serwer: panel `/admin`, API `/api/…`, strony publiczne |

Najważniejsze punkty API (sprawdzone): `GET /health` (bez logowania), `GET/POST /api/lists`,
`GET/POST /api/subscribers` (`query=` — warunek SQL), `POST /api/campaigns`, `POST /api/campaigns/{id}/test`,
`PUT /api/campaigns/{id}/status`, `GET /api/campaigns/{id}`, `POST /api/templates`, `POST /api/tx`,
`POST/GET /api/import/subscribers` (+ `/logs`), `GET/PUT /api/settings`, `POST /api/users`.
Uwierzytelnianie API: **użytkownik typu `api`** i jego token — nagłówek `Authorization: token UŻYTKOWNIK:TOKEN`
albo Basic Auth tymi danymi. Hasło administratora do API nie działa (`{"message":"invalid API credentials"}`).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/listmonk`: PostgreSQL 18.6 na porcie 18541, listmonk na 18540,
Mailpit SMTP 18025 i HTTP 18026 — wszystko na 127.0.0.1, po próbie zatrzymane i usunięte.

### Przepis 1. Prywatny PostgreSQL do prób

```bash
W="$TMPDIR/listmonk" && mkdir -p "$W" && cd "$W"
initdb -D pg/dane -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >/dev/null
pg_ctl -D pg/dane -l pg/log.txt -o "-p 18541 -k $W/pg -c listen_addresses=127.0.0.1" -w start
psql -h 127.0.0.1 -p 18541 -U postgres -qc "CREATE ROLE listmonk_rola LOGIN PASSWORD 'haslo-bazy'" \
  -c "CREATE DATABASE listmonk_baza OWNER listmonk_rola"
```

Gniazdo uniksowe w katalogu próby (`-k`), nasłuch tylko na 127.0.0.1, `trust` wyłącznie dla klastra próbnego.
Do produkcji — baza projektu z hasłem i `ssl_mode` zgodnym z jej konfiguracją.

### Przepis 2. Plik konfiguracji

```bash
mkdir lm && cd lm && listmonk --new-config --config config.toml
python3 - <<'PY'
import re
s = open('config.toml').read()
for wzor, nowe in [(r'address = "[^"]*"', 'address = "127.0.0.1:18540"'), (r'port = \d+', 'port = 18541'),
                   (r'user = "[^"]*"', 'user = "listmonk_rola"'), (r'password = "[^"]*"', 'password = "haslo-bazy"'),
                   (r'database = "[^"]*"', 'database = "listmonk_baza"'), (r'ssl_mode = "[^"]*"', 'ssl_mode = "disable"')]:
    s = re.sub(wzor, nowe, s, count=1)
s = re.sub(r'(\[db\][^\[]*?)host = "[^"]*"', r'\1host = "127.0.0.1"', s, flags=re.S)
open('config.toml', 'w').write(s)
PY
```

Wynik (bez komentarzy): `[app] address = "127.0.0.1:18540"`, `[db] host = "127.0.0.1" port = 18541
user = "listmonk_rola" password = "haslo-bazy" database = "listmonk_baza" ssl_mode = "disable" max_open = 25
max_idle = 25 max_lifetime = "300s" params = ""`. Adres zawsze jawnie na 127.0.0.1 — na zewnątrz wystawia go Caddy.

### Przepis 3. Instalacja schematu i administratora

```bash
LISTMONK_ADMIN_USER=admin LISTMONK_ADMIN_PASSWORD='Haslo-Proby-2026' listmonk --install --yes --config config.toml
LISTMONK_ADMIN_USER=admin LISTMONK_ADMIN_PASSWORD='x' listmonk --install --idempotent --yes --config config.toml
```

Wynik: `connecting to db: 127.0.0.1:18541/listmonk_baza`, ostrzeżenie `** This will wipe existing listmonk tables
and types in the DB 'listmonk_baza' **`, `creating superadmin user 'admin'`, `setup complete` — 0,1 s. Drugie
wywołanie z `--idempotent`: `skipping install as database appears to be already setup`, kod 0. W skryptach
wdrożeniowych używaj wyłącznie `--install --idempotent` (tak jak wywołanie z rejestru) — gołe `--install --yes`
na bazie z danymi je kasuje.

### Przepis 4. Uruchomienie i kontrola zdrowia

```bash
nohup listmonk --config config.toml > listmonk.log 2>&1 & echo $! > listmonk.pid
curl -s http://127.0.0.1:18540/health                                   # {"data":true}
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18540/admin/   # 307
```

Serwer wstaje w ok. 1 s (`http server started on 127.0.0.1:18540`). `/health` nie wymaga logowania i sprawdza
też bazę; `/admin/` bez sesji przekierowuje (307) na stronę logowania (200). Do monitoringu używaj `/health`.

### Przepis 5. Użytkownik API i token

```bash
curl -s -c jar.txt -b jar.txt -o login.html http://127.0.0.1:18540/admin/login
N=$(grep -o 'name="nonce" value="[^"]*"' login.html | sed 's/.*value="//;s/"$//')
curl -s -c jar.txt -b jar.txt -o /dev/null -w '%{http_code}\n' --data-urlencode username=admin \
  --data-urlencode 'password=Haslo-Proby-2026' --data-urlencode "nonce=$N" --data-urlencode next=/admin \
  http://127.0.0.1:18540/admin/login                                     # 302
curl -s -b jar.txt -H 'Content-Type: application/json' \
  -d '{"username":"agent-api","type":"api","status":"enabled","user_role_id":1,"name":"Agent"}' \
  http://127.0.0.1:18540/api/users > api-user.json
echo "agent-api:$(jq -r .data.password api-user.json)" > api.cred && chmod 600 api.cred
```

Formularz logowania wymaga pola `nonce` z tej samej sesji (ciasteczko). Utworzony użytkownik typu `api` dostał
token w polu `password` odpowiedzi (48 znaków) — zapisz go od razu, drugi raz go nie zobaczysz. W panelu to
samo robi się w Użytkownicy → Nowy (typ API). `user_role_id: 1` to pełne uprawnienia; do integracji
załóż rolę z węższymi prawami.

### Przepis 6. Wywołania API tokenem

```bash
H="Authorization: token $(cat api.cred)"
curl -s -H "$H" http://127.0.0.1:18540/api/lists | jq -c '[.data.results[] | {id, name, type, optin}]'
curl -s -u "$(cat api.cred)" 'http://127.0.0.1:18540/api/lists?per_page=1' | jq '.data.total'
curl -s -u 'admin:Haslo-Proby-2026' http://127.0.0.1:18540/api/lists    # invalid API credentials
```

Wynik: dwie listy startowe (`Opt-in list` public/double, `Default list` private/single), `total` 2 także przez
Basic Auth z tokenem. Hasło administratora do API zostało odrzucone.

### Przepis 7. SMTP na Mailpit przez API ustawień

```bash
nohup mailpit --smtp 127.0.0.1:18025 --listen 127.0.0.1:18026 --database "$W/lm/mailpit.db" > mailpit.log 2>&1 &
curl -s -H "$H" http://127.0.0.1:18540/api/settings > ustawienia.json
jq '.data | .smtp[0].host="127.0.0.1" | .smtp[0].port=18025 | .smtp[0].auth_protocol="none" | .smtp[0].tls_type="none"
    | .smtp[0].enabled=true | .["app.from_email"]="Danaco <newsletter@danaco.test>" | .["app.root_url"]="http://127.0.0.1:18540"' \
  ustawienia.json > nowe.json
curl -s -X PUT -H "$H" -H 'Content-Type: application/json' --data @nowe.json http://127.0.0.1:18540/api/settings
```

Domyślny SMTP to `smtp.yoursite.com:25`, `cram`, `STARTTLS`. Po `PUT` odpowiedź `{"data":true}`, listmonk
przeładował się sam (w dzienniku `initialized email (SMTP) messenger: username@127.0.0.1`), `/health` od razu
znów `true`. `app.root_url` trafia do linków rezygnacji i „zobacz w przeglądarce” — w produkcji to publiczny adres
za Caddy.

### Przepis 8. Lista i subskrybenci z atrybutami

```bash
J='Content-Type: application/json'
curl -s -H "$H" -H "$J" -d '{"name":"Klienci Danaco","type":"private","optin":"single","tags":["proba"]}' http://127.0.0.1:18540/api/lists
curl -s -H "$H" -H "$J" -d '{"email":"osoba2@przyklad.test","name":"Osoba 2","status":"enabled","lists":[3],
  "attribs":{"miasto":"Kraków"},"preconfirm_subscriptions":true}' http://127.0.0.1:18540/api/subscribers
```

Wynik: lista `id 3`; subskrybenci `id 3–5` z `attribs` (`Warszawa`, `Kraków`, `Kraków`). `preconfirm_subscriptions`
potwierdza zapis od razu (bez e-maila double opt-in) — tylko gdy masz udokumentowaną zgodę.

### Przepis 9. Segment zapytaniem SQL

```bash
curl -s -G -H "$H" --data-urlencode "query=subscribers.attribs->>'miasto' = 'Kraków'" \
  http://127.0.0.1:18540/api/subscribers | jq -c '[.data.results[].email], .data.total'
```

Wynik: `["osoba3@przyklad.test","osoba2@przyklad.test"]`, `2`. Warunek to fragment SQL na tabeli
`subscribers` (operatory JSON PostgreSQL) — ten sam mechanizm działa w panelu (wyszukiwanie zaawansowane)
i przy kampaniach do segmentu.

### Przepis 10. Kampania: utworzenie, wysyłka testowa, start

```bash
cat > kampania.json <<'EOF'
{"name":"Wrzesień 2026","subject":"Nowości Danaco, {{ .Subscriber.FirstName }}","lists":[3],"content_type":"richtext",
 "body":"<p>Cześć {{ .Subscriber.FirstName }} z miasta {{ .Subscriber.Attribs.miasto }}!</p><p>Zażółć gęślą jaźń.</p>",
 "type":"regular","messenger":"email"}
EOF
curl -s -H "$H" -H "$J" --data @kampania.json http://127.0.0.1:18540/api/campaigns | jq -c '.data | {id, status}'
curl -s -H "$H" -H "$J" --data @<(jq '. + {subscribers:["osoba1@przyklad.test"]}' kampania.json) \
  http://127.0.0.1:18540/api/campaigns/2/test
curl -s -X PUT -H "$H" -H "$J" -d '{"status":"running"}' http://127.0.0.1:18540/api/campaigns/2/status
curl -s -H "$H" http://127.0.0.1:18540/api/campaigns/2 | jq -c '.data | {status, sent, to_send}'
```

Wynik: kampania `id 2`, `draft`; test dotarł do Mailpit (`Nowości Danaco, Osoba`); po starcie w 8 s
`{"status":"finished","sent":3,"to_send":3}`. Wysyłka testowa wymaga pełnego obiektu kampanii
w treści żądania plus listy adresów `subscribers` — adresy muszą istnieć jako subskrybenci.

### Przepis 11. Kontrola wiadomości w Mailpit

```bash
ID=$(curl -s 'http://127.0.0.1:18026/api/v1/search?query=to:osoba2@przyklad.test' | jq -r '.messages[0].ID')
curl -s http://127.0.0.1:18026/api/v1/message/$ID | jq -r '.Text' | head -4
curl -s http://127.0.0.1:18026/api/v1/message/$ID/headers | jq -c '{"List-Unsubscribe", "X-Listmonk-Campaign", "From"}'
```

Wynik: `Cześć Osoba z miasta Kraków!`, `Zażółć gęślą jaźń.`, stopka `Unsubscribe (http://127.0.0.1:18540/subscription/…)`
i `View in browser (…)`; nagłówki `List-Unsubscribe`, `X-Listmonk-Campaign`, `From: "Danaco" <newsletter@danaco.test>`.
`FirstName` to pierwszy wyraz pola `name` („Osoba 2” → „Osoba”). Polskie znaki przeszły poprawnie.

### Przepis 12. Wiadomość transakcyjna z aplikacji

```bash
TID=$(curl -s -H "$H" -H "$J" -d '{"name":"Potwierdzenie zamówienia","type":"tx","subject":"Zamówienie {{ .Tx.Data.numer }}",
  "body":"<p>Dziękujemy, {{ .Subscriber.Name }}. Zamówienie {{ .Tx.Data.numer }} na kwotę {{ .Tx.Data.kwota }} zł przyjęte.</p>"}' \
  http://127.0.0.1:18540/api/templates | jq '.data.id')
curl -s -H "$H" -H "$J" -d "{\"subscriber_email\":\"osoba1@przyklad.test\",\"template_id\":$TID,
  \"data\":{\"numer\":\"ZAM-2026-0042\",\"kwota\":\"149,90\"},\"content_type\":\"html\"}" http://127.0.0.1:18540/api/tx
```

Wynik: szablon `tx` o `id 5`, odpowiedź `{"data":true}`, w Mailpit wiadomość `Zamówienie ZAM-2026-0042` do
`osoba1@przyklad.test` w ciągu sekundy. Dane z aplikacji trafiają do `{{ .Tx.Data.… }}`; odbiorca musi być
subskrybentem.

### Przepis 13. Import subskrybentów z CSV

```bash
printf 'email,name,attributes\nanna@przyklad.test,Anna Nowak,"{""miasto"": ""Gdańsk""}"\npiotr@przyklad.test,Piotr Wiśniewski,"{""miasto"": ""Łódź""}"\nzly-adres,Błędny,{}\n' > import.csv
curl -s -H "$H" -F 'params={"mode":"subscribe","subscription_status":"confirmed","delim":",","lists":[3],"overwrite":true}' \
  -F 'file=@import.csv' http://127.0.0.1:18540/api/import/subscribers
curl -s -H "$H" http://127.0.0.1:18540/api/import/subscribers | jq -c '.data | {status, total, imported}'
curl -s -H "$H" http://127.0.0.1:18540/api/import/subscribers/logs | jq -r .data | tail -3
```

Wynik: `{"status":"finished","total":3,"imported":2}`, w dzienniku importu
`skipping line 3: Invalid email.: [zly-adres Błędny {}]`. Kolumna `attributes` to JSON w cudzysłowach CSV.
Import działa w tle — sprawdzaj stan, zanim uruchomisz kampanię.

### Przepis 14. Aktualizacja, nadpisanie adresu zmienną, tryb pasywny

```bash
kill $(cat listmonk.pid)
listmonk --upgrade --yes --config config.toml       # no upgrades to run. Database is up to date.
LISTMONK_app__address=127.0.0.1:18542 listmonk --config config.toml --passive &
curl -s http://127.0.0.1:18542/health                # {"data":true}
```

`--upgrade` na aktualnej bazie niczego nie zmienia (bezpieczne w każdym wdrożeniu). Zmienna
`LISTMONK_app__address` (dwa podkreślenia oddzielają sekcję od klucza) nadpisała adres z pliku; `--passive`
wypisał `running in passive mode. won't process campaigns.` — do instancji podglądowej obok produkcyjnej.

### Przepis 15. Kopia bazy i sprzątanie po próbie

```bash
pg_dump -h 127.0.0.1 -p 18541 -U listmonk_rola -Fc -f listmonk.dump listmonk_baza
pg_restore -l listmonk.dump | grep -c 'TABLE DATA'                                   # 16
psql -h 127.0.0.1 -p 18541 -U listmonk_rola -d listmonk_baza -Atc "select pg_size_pretty(pg_database_size('listmonk_baza'))"
kill $(cat mailpit.pid); pg_ctl -D "$W/pg/dane" -m fast -w stop; rm -rf "$W/pg"
ss -ltn | grep -E ':1854|:1802'      # nic — porty zwolnione
```

Wynik: kopia 73 KB (16 tabel z danymi), baza 9,6 MB (7 subskrybentów, 2 kampanie). Kopia bazy to pełna
kopia instancji — `config.toml` zawiera tylko połączenie, a ustawienia SMTP, szablony i użytkownicy są w bazie.

## 6. Integracja z innymi programami serwera

- **PostgreSQL** (`initdb`, `pg_ctl`, `psql`, `pg_dump`/`pg_restore`, skill `administracja-baz-danych`):
  baza instancji, kopie, zapytania do statystyk poza panelem.
- **`mailpit`**: przechwytywanie poczty w testach (przepisy 7, 10–12), jego API (`/api/v1/messages`,
  `/api/v1/search`, `/api/v1/message/ID`, `/headers`) do automatycznej kontroli treści i nagłówków.
- **`caddy`**: HTTPS i odwrotne proxy przed `127.0.0.1:PORT` instancji w produkcji (niesprawdzone w tej sesji).
- **`hurl`**: testy HTTP instancji jako plik (`GET /health` → `jsonpath "$.data" == true`, `GET /admin/` → 307).
- **`msmtp`**: pojedyncze wiadomości ze skryptów, gdy listmonk nie jest potrzebny.
- **Aplikacja klienta**: `POST /api/tx` z tokenem użytkownika API (przepis 12); zapisy z formularza strony —
  publiczny formularz listy albo `POST /api/subscribers` z backendu.
- `bramka` nie dotyczy (listmonk nie jest narzędziem do kodu); własne integracje z API testuj w projekcie.

## 7. Wydajność

| Pomiar (29.09.2026, próba lokalna) | Wynik |
|---|---|
| `--install` na pustej bazie | 0,1 s |
| start serwera do `/health` = true | ok. 1 s |
| kampania do 3 odbiorców przez Mailpit | zakończona w < 8 s |
| import CSV 3 wierszy | < 3 s (asynchronicznie) |
| baza po próbie / kopia `pg_dump -Fc` | 9,6 MB / 73 KB |

- Tempo wysyłki zależy od ustawień (`app.concurrency` i `app.message_rate` — domyślnie po 10, odczytane z `GET /api/settings`; limity SMTP) i od serwera
  pocztowego projektu — przy dużych listach ustaw je według limitów dostawcy SMTP, żeby nie trafić na blokady.
- Proces jest bezstanowy — restart nie traci danych (stan w bazie); kopia bazy wystarcza do odtworzenia.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `{"message":"invalid API credentials"}` | API wołane hasłem administratora | użytkownik typu `api` i jego token (przepis 5) |
| Po `--install` zniknęły dane | `--install --yes` czyści tabele listmonk | zawsze `--install --idempotent`; do aktualizacji `--upgrade` |
| `error connecting to DB: dial tcp 127.0.0.1:…: connect: connection refused`, kod 1 | baza nie działa albo zły port w `[db]` | uruchom PostgreSQL, popraw `config.toml` |
| Logowanie formularzem zwraca błąd | brak `nonce` z tej samej sesji | pobierz stronę logowania z tym samym plikiem ciasteczek |
| Wysyłka testowa nie dociera | adres nie jest subskrybentem albo SMTP nieustawiony | dodaj subskrybenta; `GET /api/settings` → `.data.smtp` |
| Linki w stopce wskazują `localhost:9000` | domyślne `app.root_url` | ustaw publiczny adres w ustawieniach |
| Import pomija wiersze | niepoprawny e-mail, zły JSON w `attributes` | `GET /api/import/subscribers/logs` |
| Port instancji zajęty | poprzedni proces nie został zatrzymany | `kill $(cat listmonk.pid)`, `ss -ltn` |
| Kampania „stoi” w `running` | brak połączenia SMTP albo limity | dziennik listmonk, test SMTP (Mailpit), `app.message_rate` |

## 9. Checklista

- [ ] Instancja w katalogu projektu (nie w `/danaco-nexus/danaco-programs`, nie w `~`), `address` na 127.0.0.1, Caddy przed nią.
- [ ] Baza PostgreSQL projektu z hasłem; `config.toml` z prawami 600.
- [ ] Instalacja tylko `--install --idempotent`; po zmianie wersji `--upgrade --yes`.
- [ ] Hasło administratora ze zmiennych; token API w pliku 600, rola z minimalnymi uprawnieniami.
- [ ] SMTP projektu i `app.root_url` ustawione; kampania najpierw wysłana testowo (Mailpit albo adres testowy).
- [ ] Zgody subskrybentów udokumentowane (double opt-in albo `preconfirm_subscriptions` tylko ze zgodą).
- [ ] Monitoring `/health`, regularny `pg_dump`.
- [ ] Po próbach: listmonk, Mailpit i klaster PostgreSQL zatrzymane, katalogi usunięte, porty wolne.

## 10. Ścieżka nauki

1. **Instancja próbna.** Przepisy 1–4: klaster PostgreSQL w `$TMPDIR`, `config.toml`, `--install --idempotent`,
   start, `/health`; zatrzymaj i uruchom ponownie — dane zostają.
2. **API.** Przepisy 5–6: użytkownik API, token, pierwsze zapytania; porównaj z odmową dla hasła administratora.
3. **Poczta bez ryzyka.** Przepis 7 i 11: Mailpit jako SMTP, odczyt wiadomości i nagłówków przez API Mailpit.
4. **Kampanie.** Przepisy 8–10: lista, subskrybenci z atrybutami, segment SQL, szablon z personalizacją,
   wysyłka testowa, start i statystyka `sent`.
5. **Integracje.** Przepisy 12–13: wiadomości transakcyjne z aplikacji, import CSV z kontrolą dziennika.
6. **Produkcja.** Przepisy 14–15: `--upgrade`, zmienne `LISTMONK_…`, tryb pasywny, kopie bazy; potem jednostka
   systemd projektu i Caddy według `/danaco-nexus/danaco-programs/aplikacje/listmonk/README.md`.

## 11. Licencja

listmonk — AGPL-3.0 (`/danaco-nexus/danaco-programs/aplikacje/listmonk/program/LICENSE`). Udostępnienie zmodyfikowanej
wersji jako usługi sieciowej wymaga udostępnienia jej kodu użytkownikom; zwykłe użycie niezmienionej binarki
do wysyłki newslettera nie nakłada licencji na treści ani dane klienta. Materiały pomocnicze:
`references/kampanie-i-wdrozenie.md`, `references/porownanie-i-bezpieczenstwo.md`.
