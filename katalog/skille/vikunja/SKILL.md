---
name: vikunja
description: "Vikunja 2.6 — menedżer zadań i projektów w jednej binarce Go (front wbudowany, REST API, CalDAV, webhooki), baza SQLite/PostgreSQL/MariaDB. Uczy, jak postawić i zorganizować pracę klienta: projekty z podprojektami, cztery widoki (lista, Gantt, tabela, kanban), etykiety, filtry i zapisane filtry (składnia `done = false && priority >= 3 && due_date < now+7d`, etykiety po ID), integracje bezpieczne — tokeny API z uprawnieniami (`tk_…`, 401 poza zakresem), webhooki podpisane HMAC-SHA256 (`X-Vikunja-Signature`, ochrona SSRF blokuje adresy lokalne), CalDAV dla kalendarzy, kopie `dump` (zawierają sekret konfiguracji). Sięgaj po ten skill przy „lista zadań/kanban/Gantt dla klienta”, „prosty tracker projektów bez CRM”, „zadania z API do automatyzacji”, „powiadomienie o nowym zadaniu do innego systemu”. Zarządzanie projektami z czasem pracy i wiki → OpenProject (`aplikacje-referencyjne`); CRM → `bench`/Krayin."
license: Vikunja — AGPL-3.0-or-later (zmodyfikowany kod udostępniany także użytkownikom usługi sieciowej).
---

# vikunja — zadania i projekty

## 1. Do czego i kiedy

Vikunja to jedna binarka: API, front (Vue), CalDAV, webhooki, import z innych narzędzi
(`vikunja-file`, `ticktick`, `wekan`, `csv`, `planka`). Dla małej firmy lub zespołu projektowego:
listy zadań, kanban, harmonogram, etykiety, przypomnienia, udostępnianie projektów.

Kiedy NIE: czas pracy, budżety, wiki, zależności w dużych projektach → OpenProject; lejek sprzedaży →
CRM; zgłoszenia klientów z SLA → Helpdesk (Frappe, `bench`).

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/vikunja` → `/danaco-nexus/danaco-programs/aplikacje/vikunja/program` (`config.yml.sample` z opisem wszystkich opcji) |
| Wersja | `vikunja version` → `v2.6.0` |
| Podpolecenia | `web`, `migrate` (`list`, `rollback`), `user` (`create`, `list`, `update`, `delete`, `set-admin`, `change-status`, `reset-password`), `doctor`, `healthcheck`, `dump`, `restore`, `repair`, `testmail` |

## 3. Konfiguracja produkcyjna — co i dlaczego

```yaml
service:
  interface: "127.0.0.1:18150"          # tylko lokalnie; domena przez Caddy
  secret: "<32+ losowych znaków>"        # podpis JWT; `jwtsecret` jest przestarzałe
  publicurl: "https://zadania.klient.pl" # WYMAGANE: bez niego każde polecenie kończy się błędem CORS
  enableregistration: false              # konta zakłada administrator
  timezone: "Europe/Warsaw"
database:
  type: "sqlite"                         # małe zespoły; większe: postgres
  path: "./vikunja.db"
files:
  basepath: "./pliki"                    # załączniki; katalog musi istnieć (doctor: „Directory exists ✗”)
webhooks:
  enabled: true
mailer:                                   # przypomnienia i powiadomienia; sprawdź `vikunja testmail adres`
  enabled: true
log:
  level: "warning"
```

`config.yml` ma prawa 600 (sekret). Bez `publicurl` każde polecenie (`migrate`, `doctor`,
`user`, `web`) kończy się `service.publicurl is required when cors.enable is true`.

## 4. Przepisy (sprawdzone 02.10.2026, port 18150)

### Przepis 1. Start i konto bez rejestracji publicznej

```bash
mkdir -p pliki && chmod 600 config.yml
vikunja migrate --config config.yml                       # 0,27 s
vikunja user create --config config.yml -u anna -e anna@example.com -p "$(< haslo)"   # „User was created successfully.”
vikunja web --config config.yml &
curl -s http://127.0.0.1:18150/api/v1/info | jq -c '{version, caldav_enabled, webhooks_enabled, available_migrators}'
# {"version":"v2.6.0","caldav_enabled":true,"webhooks_enabled":true,"available_migrators":["vikunja-file","ticktick","wekan","csv","planka"]}
vikunja healthcheck --config config.yml; echo $?          # 0 = działa (właściwa kontrola; /api/v1/health → 404)
```

Logowanie użytkownika: `POST /api/v1/login` → JWT (293 znaki). Zapisuj token do pliku 600, nie
wypisuj go. `GET /api/v1/routes` (z tokenem) zwraca mapę wszystkich operacji — źródło nazw do
uprawnień tokenów (przepis 4).

### Przepis 2. Struktura pracy: projekt, podprojekt, etykiety, zadania

```bash
B=http://127.0.0.1:18150/api/v1; J="Authorization: Bearer $(< jwt)"; H='Content-Type: application/json'
curl -s -X PUT $B/projects -H "$J" -H "$H" -d '{"title":"Wdrożenie sklepu","description":"Klient: Kawa i Spółka"}'   # id 2 (1 = Inbox)
curl -s -X PUT $B/projects -H "$J" -H "$H" -d '{"title":"Treści","parent_project_id":2}'                          # id 3
curl -s -X PUT $B/labels -H "$J" -H "$H" -d '{"title":"pilne","hex_color":"e8452c"}'                              # id 1
curl -s -X PUT $B/projects/3/tasks -H "$J" -H "$H" -d '{"title":"Zdjęcia produktów","priority":4,"due_date":"2026-10-05T12:00:00+02:00"}'
curl -s -X PUT $B/tasks/1/labels -H "$J" -H "$H" -d '{"label_id":1}'
```

Każdy projekt dostaje cztery widoki: List (filtr `done = false`), Gantt, Table, Kanban; kubełki
kanbana: `PUT /projects/{id}/views/{view}/buckets`. Zadania mają identyfikatory `#1`, `#2`
w obrębie projektu. Priorytet 1–5 (5 — „zrób teraz”). Zasady organizacji dla klienta:
projekt = rezultat (wdrożenie, kampania), podprojekty = obszary, etykiety = przekrojowe cechy
(pilne, klient, blokada), terminy tylko tam, gdzie naprawdę są.

### Przepis 3. Filtry i zapisane filtry

```bash
curl -s -G $B/tasks --data-urlencode 'filter=done = false && priority >= 3' --data-urlencode 'filter_timezone=Europe/Warsaw' -H "$J"
#   → [Zdjęcia produktów]           (zadanie zrobione z priorytetem 5 pominięte)
curl -s -G $B/tasks --data-urlencode 'filter=due_date < now+7d && done = false' -H "$J"    # → [Zdjęcia produktów]
curl -s -G $B/tasks --data-urlencode 'filter=labels in 1' -H "$J"                            # → [Zdjęcia produktów]
curl -s -G $B/tasks --data-urlencode 'filter=labels in pilne' -H "$J"
#   {"code":4019,"message":"The task filter value 'pilne' for field 'labels' is invalid."}
curl -s -G $B/tasks --data-urlencode 's=opisy' -H "$J"                                       # wyszukiwanie tekstu → [Opisy kategorii]
curl -s -X PUT $B/filters -H "$J" -H "$H" \
  -d '{"title":"Pilne na ten tydzień","filters":{"filter":"done = false && priority >= 3 && due_date < now+7d","filter_include_nulls":false}}'
# zapisany filtr pojawia się na liście projektów jako {"id":-2,"title":"Pilne na ten tydzień"}
```

W API etykiety w filtrze podaje się **numerem ID** (interfejs zamienia nazwy sam). Sprawdzone tu: `=`, `>=`, `<`, `in`, `&&`, `now+7d`; według dokumentacji Vikunji działają też `!=`,
`>`, `<=`, `like`, `not in`, `||`, nawiasy i zaokrąglanie dat (`now/d`). Zapisany filtr to wirtualny projekt (ujemne ID) — działa jak
lista „Mój tydzień” dla zespołu.

### Przepis 4. Token API z uprawnieniami dla integracji

```bash
umask 077
curl -s -X PUT $B/tokens -H "$J" -H "$H" -d '{"title":"integracja-sklep","expires_at":"2026-12-31T23:59:59+01:00",
  "permissions":{"tasks":["read_all","create"],"projects":["read_all"]}}' \
  | python3 -c "import json,sys; open('api.token','w').write(json.load(sys.stdin)['token'])"     # token zaczyna się od tk_
A="Authorization: Bearer $(< api.token)"
curl -s -o /dev/null -w '%{http_code}\n' $B/tasks -H "$A"                                       # 200
curl -s -o /dev/null -w '%{http_code}\n' -X PUT $B/projects/3/tasks -H "$A" -H "$H" -d '{"title":"Z integracji"}'   # 201
curl -s -o /dev/null -w '%{http_code}\n' -X PUT $B/projects -H "$A" -H "$H" -d '{"title":"x"}'  # 401
curl -s -o /dev/null -w '%{http_code}\n' -X DELETE $B/tasks/1 -H "$A"                           # 401
```

Integracje (sklep, formularz, skrypt) dostają **token z minimalnymi uprawnieniami i datą
wygaśnięcia**, nie hasło ani JWT użytkownika. Nazwy uprawnień = klucze z `GET /api/v1/routes`
(np. `tasks`: `create`, `read_all`, `update`, `delete`, `create_bulk`…). Operacja poza zakresem:
401 `missing, malformed, expired or otherwise invalid token provided`.

### Przepis 5. Webhook do innego systemu

```bash
curl -s -X PUT $B/projects/3/webhooks -H "$J" -H "$H" \
  -d '{"target_url":"https://system.klient.pl/vikunja","events":["task.created","task.updated"],"secret":"<wspólny sekret>"}'
```

Zdarzenie przychodzi jako `POST` z treścią `{"event_name":"task.created","time":…,"data":{"task":{…}}}`
i nagłówkiem `X-Vikunja-Signature` = **HMAC-SHA256(sekret, surowa treść)** szesnastkowo
(sprawdzone: zgodność `hmac.new(sekret, raw, sha256).hexdigest()` — `True`). Odbiornik weryfikuje
podpis na surowych bajtach (wzorzec: skill `stripe`, `references/odbiornik_webhookow.py`).

**Pułapka sprawdzona:** webhook na `http://127.0.0.1:…` nie dochodzi — w logu:
`prohibited IP address: 127.0.0.1 is not a permitted destination (denied by: 127.0.0.0/8)`.
Vikunja domyślnie blokuje adresy niepubliczne (ochrona SSRF). Dla odbiornika w sieci wewnętrznej:
`outgoingrequests: { allownonroutableips: true }` (stara nazwa `webhooks.allownonroutableips`
jest przestarzała) — tylko gdy użytkownicy instancji są zaufani; inaczej pośrednik
`outgoingrequests.proxyurl`. Dostarczanie jest asynchroniczne (próba: ok. 2 s po zdarzeniu).

### Przepis 6. CalDAV

```bash
curl -s -X PROPFIND -u "anna:$(< haslo)" -H 'Depth: 1' http://127.0.0.1:18150/dav/projects/   # 207, /dav/projects/1, /2, /3
```

Projekty są kalendarzami zadań (VTODO) — w Thunderbirdzie, Apple Przypomnieniach, DAVx⁵ adres
`https://zadania.klient.pl/dav/`. Dla aplikacji zamiast hasła konta używaj osobnego tokenu CalDAV z ustawień użytkownika
(Ustawienia → CalDAV; tu sprawdzono dostęp hasłem).

### Przepis 7. Kopia, odtworzenie, naprawa

```bash
vikunja dump --config config.yml            # 0,2 s → vikunja-dump_<data>.zip: database/*.json (39 plików), config.yml, VERSION
vikunja restore --config config.yml vikunja-dump_….zip
vikunja repair --help                       # task-positions, file-mime-types, orphan-positions, projects
vikunja doctor --config config.yml          # System, Configuration, Database, Files — ✓/✗, kod ≠ 0 przy błędzie
```

Archiwum `dump` zawiera **`config.yml` z sekretem JWT i hasłami** — przechowuj jak sekret (600,
poza repozytorium). SQLite w trybie WAL: przy kopiowaniu plikiem zatrzymaj serwer albo użyj
`dump`; usuwając bazę usuń też `vikunja.db-wal` i `-shm`.

## 5. Kryteria dobrego wdrożenia

1. `publicurl` = adres domeny, `interface` na 127.0.0.1, Caddy z TLS.
2. Rejestracja wyłączona, konta przez `vikunja user create`, administrator `user set-admin`.
3. Poczta skonfigurowana i sprawdzona `testmail` (przypomnienia).
4. Integracje na tokenach z uprawnieniami i datą ważności; webhooki z sekretem.
5. Kopia `dump` codziennie, poza serwerem; próba `restore` na kopii.
6. Struktura projektów i etykiet uzgodniona z klientem przed importem danych.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `service.publicurl is required when cors.enable is true` | brak `publicurl` | dodaj |
| `doctor`: `Directory exists ✗` | brak katalogu plików | `mkdir` `files.basepath` |
| `/api/v1/health` → 404 | brak takiego punktu | `vikunja healthcheck` albo `GET /api/v1/info` |
| filtr `labels in nazwa` → kod 4019 | API oczekuje ID | `labels in 1` |
| integracja dostaje 401 | operacja poza uprawnieniami tokenu | dodaj uprawnienie z `/routes` |
| webhook nie dochodzi, `prohibited IP address` | ochrona SSRF | `outgoingrequests.allownonroutableips` (świadomie) |
| `warning: jwtsecret is deprecated` | stara nazwa | `service.secret` |
| `No license key configured. Pro features have been disabled.` | wersja bez Pro | informacja; rdzeń działa |

## 7. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `caddy` | domena i TLS |
| `pocketbase`, `python-web`, `frankenphp` | systemy wysyłające zadania przez token API |
| `stripe` (`odbiornik_webhookow.py`) | wzorzec weryfikacji podpisu webhooka |
| PostgreSQL | baza dla większych zespołów |
| `playwright-mcp` | test interfejsu po wdrożeniu |

## 8. Licencja

Vikunja — AGPL-3.0-or-later. Zmodyfikowaną wersję udostępnianą jako usługa trzeba udostępnić
w kodzie źródłowym jej użytkownikom.
