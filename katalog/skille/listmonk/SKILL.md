---
name: listmonk
description: "listmonk 6.2.0: samodzielny menedżer newsletterów i list mailingowych (jedna binarka Go z panelem WWW i API REST, baza PostgreSQL): listy, subskrybenci z atrybutami JSON, segmenty zapytaniem SQL, szablony z personalizacją, kampanie z wysyłką testową, wiadomości transakcyjne z aplikacji (POST /api/tx), import CSV, statystyki. Używaj zawsze, gdy zadanie brzmi newsletter albo lista mailingowa klienta, kampania e-mail z segmentacją, API do wysyłki potwierdzeń zamówień, import subskrybentów z CSV, własny system zamiast Mailchimpa, test kampanii z przechwyceniem poczty w Mailpit. Pojedyncze wiadomości ze skryptu wysyła msmtp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; instancja w katalogu projektu z bazą PostgreSQL; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0294
  program: listmonk
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "6.2.0"
---

# listmonk

Jedna binarka Go z panelem Vue (`/admin`) i API REST (`/api`); cały stan — subskrybenci, listy, kampanie,
szablony, ustawienia SMTP i użytkownicy — leży w PostgreSQL. Na serwerze to kopia wzorcowa: instancję stawiasz
w katalogu projektu (własny `config.toml`, własna baza), do prób z prywatnym klastrem PostgreSQL i Mailpit
zamiast prawdziwej poczty.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `listmonk` → `/danaco-nexus/danaco-programs/bin/listmonk` → `aplikacje/listmonk/program/listmonk` |
| wersja | `v6.2.0 (ef0a7587 2026-06-26T10:21:29Z, linux/amd64)` |
| baza | PostgreSQL 18.6 (`initdb`, `pg_ctl`, `psql`, `pg_dump` w `bin/`) |
| poczta testowa | `mailpit` (SMTP i API HTTP na 127.0.0.1) |
| konfiguracja | `config.toml` (`[app] address`, `[db] …`); zmienne `LISTMONK_app__address`, `LISTMONK_db__host` nadpisują plik |
| administrator | tylko przy `--install`: `LISTMONK_ADMIN_USER`, `LISTMONK_ADMIN_PASSWORD` |

Kiedy co innego: pojedyncze powiadomienia ze skryptu — `msmtp`; przechwycenie poczty dowolnej aplikacji —
`mailpit`; newsletter jako dodatek do bloga — Ghost; klient woli usługę zewnętrzną bez utrzymania bazy —
SaaS poza serwerem.

## Opcje programu

| Opcja | Działanie |
|---|---|
| `--config PLIK[,PLIK]` | pliki konfiguracji łączone w kolejności (domyślnie `config.toml`) |
| `--new-config` | zapisuje przykładowy plik pod ścieżką z `--config` (adres `localhost:9000`) |
| `--install` | zakłada schemat i administratora — **kasuje istniejące tabele listmonk** |
| `--idempotent` | z `--install`: nic nie robi, gdy baza jest już zainstalowana |
| `--upgrade` | migracje schematu po zmianie wersji |
| `--yes` | bez pytań przy `--install`/`--upgrade` |
| `--passive` | serwer bez przetwarzania kampanii |
| bez `--install`/`--upgrade` | uruchamia serwer: `/admin`, `/api/…`, `/health`, strony publiczne |

## Zasady

- **Tylko `--install --idempotent`** w skryptach i wdrożeniach; gołe `--install --yes` na bazie z danymi je kasuje.
- **Adres na 127.0.0.1** i port powyżej 20000; na zewnątrz instancję wystawia `caddy` z HTTPS.
- **API tylko tokenem użytkownika typu `api`** (`scripts/token-api.sh`); hasło administratora daje
  `invalid API credentials`. Token widać raz — zapisz go do pliku 600.
- **Najpierw Mailpit.** Kampania wysyła do całej listy; do prób SMTP kieruj na Mailpit (`scripts/ustaw-smtp.sh`).
- **Po zmianie ustawień listmonk się przeładowuje** (około sekundy). Żądanie `/api/tx` wysłane w tym czasie
  zwraca `{"data":true}`, ale wiadomość ginie — skrypt `ustaw-smtp.sh` czeka na powrót instancji.
- **Hasła poza historią poleceń:** hasło administratora ze zmiennej albo pliku, `config.toml` z prawami 600.

## Przepisy

Instancje próbne stawia `scripts/instancja-prob.sh start PORT [z-mailpit]` w bieżącym katalogu: klaster
PostgreSQL na PORT+1, listmonk na PORT, Mailpit SMTP na PORT+2 i HTTP na PORT+3; `stop` zatrzymuje wszystko.

### Wersja i przykładowa konfiguracja

```bash przepis
listmonk --version
listmonk --new-config --config proba.toml 2>&1 | tail -1
grep -E '^address|^ssl_mode' proba.toml
# oczekiwane: v6.2.0
# oczekiwane: generated proba.toml
# oczekiwane: address = "localhost:9000"
```

Wygenerowany plik ma adres `localhost:9000` i przykładową bazę — zmień oba przed startem.

### Instalacja idempotentna i kontrola zdrowia

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/instancja-prob.sh" start 28540
. lm/instancja.env
curl -s "$URL/health"; echo
LISTMONK_ADMIN_USER=admin LISTMONK_ADMIN_PASSWORD=x listmonk --install --idempotent --yes --config lm/config.toml 2>&1 | grep -o 'skipping install.*'
curl -s -o /dev/null -w 'panel bez sesji: %{http_code}\n' "$URL/admin/"
bash "$SKILL_DIR/scripts/instancja-prob.sh" stop
# oczekiwane: listmonk gotowy
# oczekiwane: {"data":true}
# oczekiwane: skipping install as database appears to be already setup
# oczekiwane: panel bez sesji: 307
```

### Token API i odmowa dla hasła administratora

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/instancja-prob.sh" start 28545 > /dev/null
. lm/instancja.env
bash "$SKILL_DIR/scripts/token-api.sh" "$URL" lm/admin.haslo lm/api.cred
curl -s -u "$(cat lm/api.cred)" "$URL/api/lists" | jq -r '.data.results[].name'
curl -s -u "admin:$(cat lm/admin.haslo)" "$URL/api/lists"; echo
bash "$SKILL_DIR/scripts/instancja-prob.sh" stop
# oczekiwane: użytkownik API agent-api zapisany
# oczekiwane: Default list
# oczekiwane: invalid API credentials
```

### Segment SQL i wiadomość transakcyjna przechwycona w Mailpit

```bash przepis
# limit: 300
S="$SKILL_DIR/scripts"
bash "$S/instancja-prob.sh" start 28560 z-mailpit > /dev/null
. lm/instancja.env
bash "$S/token-api.sh" "$URL" lm/admin.haslo lm/api.cred > /dev/null
bash "$S/ustaw-smtp.sh" "$URL" lm/api.cred 127.0.0.1 "$MAILPIT_SMTP" 'Sklep <sklep@przyklad.test>'
H="Authorization: token $(cat lm/api.cred)"; J='Content-Type: application/json'
curl -s -H "$H" -H "$J" -d '{"email":"anna@przyklad.test","name":"Anna Nowak","status":"enabled","lists":[1],"attribs":{"miasto":"Kraków"},"preconfirm_subscriptions":true}' "$URL/api/subscribers" > /dev/null
curl -s -G -H "$H" --data-urlencode "query=subscribers.attribs->>'miasto' = 'Kraków'" "$URL/api/subscribers" | jq -r '"segment: " + (.data.results[].email)'
TID=$(curl -s -H "$H" -H "$J" -d '{"name":"Potwierdzenie","type":"tx","subject":"Zamówienie {{ .Tx.Data.numer }}","body":"<p>Dziękujemy, {{ .Subscriber.Name }}.</p>"}' "$URL/api/templates" | jq '.data.id')
curl -s -H "$H" -H "$J" -d "{\"subscriber_email\":\"anna@przyklad.test\",\"template_id\":$TID,\"data\":{\"numer\":\"ZAM-2026-0042\"}}" "$URL/api/tx" > /dev/null
sleep 2; curl -s "$MAILPIT_URL/api/v1/messages" | jq -r '"w skrzynce: " + .messages[0].Subject'
bash "$S/instancja-prob.sh" stop
# oczekiwane: SMTP ustawione
# oczekiwane: segment: anna@przyklad.test
# oczekiwane: w skrzynce: Zamówienie ZAM-2026-0042
```

Odbiorca wiadomości transakcyjnej musi istnieć jako subskrybent; dane aplikacji trafiają do `{{ .Tx.Data.… }}`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `invalid API credentials` | API wołane hasłem administratora | użytkownik typu `api` i token |
| po `--install` zniknęły dane | `--install --yes` czyści tabele | `--install --idempotent`; aktualizacja `--upgrade` |
| `error connecting to DB … connection refused`, kod 1 | baza nie działa albo zły port w `[db]` | uruchom PostgreSQL, popraw `config.toml` |
| logowanie formularzem odrzucone | brak `nonce` z tej samej sesji | pobierz stronę logowania z tym samym plikiem ciasteczek |
| `/api/tx` zwraca sukces, a wiadomości nie ma | wysłane w trakcie przeładowania po zmianie ustawień | odczekaj na `/health` po `PUT /api/settings` |
| linki w stopce na `localhost:9000` | domyślne `app.root_url` | ustaw publiczny adres w ustawieniach |
| kampania stoi w `running` | brak połączenia SMTP albo limity | dziennik listmonk, `app.message_rate` |

## Pliki paczki

- `scripts/instancja-prob.sh` — `start PORT [z-mailpit]` / `stop`: prywatny PostgreSQL, `config.toml`, instalacja idempotentna, serwer i opcjonalnie Mailpit; użyj do każdej próby.
- `scripts/token-api.sh` — logowanie administratora z `nonce` i utworzenie użytkownika API z tokenem w pliku 600; użyj przed wywołaniami API.
- `scripts/ustaw-smtp.sh` — ustawienie SMTP (Mailpit albo przekaźnik bez TLS) i czekanie na przeładowanie instancji.
- `references/api-i-kampanie.md` — listy, subskrybenci, segmenty, kampanie z wysyłką testową, kontrola w Mailpit, import CSV, aktualizacja, kopie i wdrożenie u klienta; czytaj przy budowie kampanii albo integracji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `listmonk` · danaco-id-0294 · plik `SKILL.md`
