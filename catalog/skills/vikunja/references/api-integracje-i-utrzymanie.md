---
skill: vikunja
danaco-id: danaco-id-1113
program: vikunja
plik: references/api-integracje-i-utrzymanie.md
temat: "Struktura pracy, filtry, tokeny API, webhooki HMAC, CalDAV, kopie, naprawa i konfiguracja produkcyjna"
---

# Vikunja — API, integracje i utrzymanie

Kiedy czytać ten plik: gdy układasz strukturę projektów dla klienta, piszesz filtry albo zapisane
filtry, podłączasz integrację tokenem lub webhookiem, konfigurujesz CalDAV, pocztę i instancję
produkcyjną albo odtwarzasz kopię. Start instancji i podstawowe przepisy są w `SKILL.md`.

## Konfiguracja produkcyjna

```yaml
service:
  interface: "127.0.0.1:18150"          # tylko lokalnie; domena przez Caddy
  secret: "<32+ losowych znaków>"        # podpis JWT; stara nazwa jwtsecret jest przestarzała
  publicurl: "https://zadania.klient.pl" # wymagane przy włączonym CORS (domyślnie)
  enableregistration: false              # konta zakłada administrator
  timezone: "Europe/Warsaw"
database:
  type: "sqlite"                         # większe zespoły: postgres
  path: "/sciezka/projektu/vikunja.db"
files:
  basepath: "/sciezka/projektu/pliki"    # katalog musi istnieć
webhooks:
  enabled: true
mailer:
  enabled: true                          # przypomnienia; sprawdź: vikunja testmail adres
log:
  level: "WARNING"
```

`config.yml` ma prawa 600 (sekret). Pełny opis opcji:
`/danaco-nexus/danaco-programs/applications/vikunja/program/config.yml.sample`.

## Struktura pracy dla klienta

- Projekt = rezultat (wdrożenie, kampania), podprojekty (`parent_project_id`) = obszary, etykiety =
  cechy przekrojowe (pilne, blokada), terminy tylko tam, gdzie naprawdę są.
- Każdy projekt ma cztery widoki: List (filtr `done = false`), Gantt, Table, Kanban; kubełki kanbana:
  `PUT /projects/{id}/views/{widok}/buckets`. Projekt o id 1 to „Inbox” użytkownika.
- Priorytet 1–5 (5 — „zrób teraz”); zadania mają numery `#1`, `#2` w obrębie projektu.
- Etykieta: `PUT /labels` z `{"title", "hex_color"}`, przypięcie: `PUT /tasks/{id}/labels` z `{"label_id"}`.

## Filtry

```bash
curl -s -G "$B/tasks" --data-urlencode 'filter=done = false && priority >= 3' -H "$J"
curl -s -G "$B/tasks" --data-urlencode 'filter=due_date < now+7d && done = false' -H "$J"
curl -s -G "$B/tasks" --data-urlencode 'filter=labels in 1' -H "$J"
curl -s -G "$B/tasks" --data-urlencode 's=opisy' -H "$J"
```

- W API etykietę w filtrze podaje się numerem id; nazwa daje 400, kod 4019
  `The task filter value 'pilne' for field 'labels' is invalid.` (interfejs WWW zamienia nazwy sam).
- Operatory: `=`, `!=`, `>`, `>=`, `<`, `<=`, `like`, `in`, `not in`, `&&`, `||`, nawiasy; daty
  względne `now+7d`, zaokrąglenie `now/d`. Strefę podaj `filter_timezone=Europe/Warsaw`.
- Zapisany filtr (`PUT /filters` z `{"title", "filters": {"filter": …}}`) staje się wirtualnym
  projektem o ujemnym id — wspólna lista „Mój tydzień” dla zespołu.

## Tokeny API dla integracji

`PUT /tokens` z `{"title", "expires_at", "permissions": {"tasks": ["read_all", "create"]}}` zwraca
token `tk_…` widoczny tylko raz — zapisz go do pliku 600 (`scripts/vikunja-api.py --pole-do-pliku`).
Nazwy uprawnień to klucze z `GET /routes` (z tokenem użytkownika). Operacja poza zakresem: 401,
kod 11 `missing, malformed, expired or otherwise invalid token provided`. Integracje (sklep,
formularz, skrypt) dostają token z minimalnymi uprawnieniami i datą ważności, nigdy hasło ani JWT.

## Webhooki

```bash
curl -s -X PUT "$B/projects/3/webhooks" -H "$J" -H 'Content-Type: application/json' \
  -d '{"target_url":"https://system.klient.pl/vikunja","events":["task.created","task.updated"],"secret":"<wspólny sekret>"}'
```

- Zdarzenie przychodzi jako `POST` z treścią `{"event_name", "time", "data"}` i nagłówkiem
  `X-Vikunja-Signature` = HMAC-SHA256(sekret, surowa treść) szesnastkowo. Odbiornik weryfikuje podpis
  na surowych bajtach, przed parsowaniem JSON.
- Adresy niepubliczne są blokowane (ochrona SSRF): w dzienniku `prohibited IP address: 127.0.0.1 is
  not a permitted destination`. Dla odbiornika w sieci wewnętrznej: `outgoingrequests:
  { allownonroutableips: true }` — tylko gdy użytkownicy instancji są zaufani; inaczej
  `outgoingrequests.proxyurl`.
- Dostarczanie jest asynchroniczne (około 2 s po zdarzeniu).

## CalDAV

`PROPFIND` na `https://zadania.klient.pl/dav/projects/` (Depth: 1) zwraca 207 z projektami jako
kalendarzami zadań (VTODO). Thunderbird, Przypomnienia Apple i DAVx⁵ łączą się adresem
`https://zadania.klient.pl/dav/`; w aplikacjach używaj osobnego tokenu CalDAV z ustawień
użytkownika zamiast hasła konta.

## Kopia, odtworzenie, naprawa

- `vikunja dump --config config.yml -p KATALOG -f NAZWA` → archiwum z `database/*.json`,
  `config.yml`, `VERSION` i plikami. Archiwum zawiera sekret JWT i hasła z konfiguracji —
  przechowuj jak sekret (600, poza repozytorium).
- `vikunja restore --config config.yml plik.zip` odtwarza całość do pustej instancji.
- `vikunja doctor --config config.yml` sprawdza system, konfigurację, bazę i katalog plików
  (kod różny od 0 przy błędzie); `vikunja repair --help` — naprawy pozycji zadań, typów MIME,
  osieroconych pozycji i projektów.
- SQLite w trybie WAL: kopiując plik bazy, zatrzymaj serwer albo użyj `dump`; usuwając bazę usuń też
  `vikunja.db-wal` i `vikunja.db-shm`.

## Kryteria dobrego wdrożenia

1. `publicurl` = adres domeny, `interface` na 127.0.0.1, Caddy z TLS.
2. Rejestracja wyłączona, konta przez `vikunja user create`, administrator `user set-admin`.
3. Poczta skonfigurowana i sprawdzona `vikunja testmail`.
4. Integracje na tokenach z uprawnieniami i datą ważności; webhooki z sekretem.
5. Codzienny `dump` poza serwer i próba `restore` na kopii.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `service.publicurl is required when cors.enable is true`, kod 1 | brak `publicurl` | dodaj w `service` |
| `doctor`: kontrola `Directory exists` niespełniona | brak katalogu `files.basepath` | utwórz katalog |
| `/api/v1/health` → 404 | taki punkt nie istnieje | `vikunja healthcheck` albo `GET /api/v1/info` |
| `Error reading password: inappropriate ioctl for device` | `user create` bez `-p` i bez terminala | hasło opcją `-p` z pliku |
| filtr `labels in nazwa` → 4019 | API oczekuje id | `labels in 1` |
| integracja dostaje 401 | operacja poza uprawnieniami tokenu | dodaj uprawnienie z `/routes` |
| webhook nie dochodzi, `prohibited IP address` | ochrona SSRF | `outgoingrequests.allownonroutableips` świadomie |
| `Pro features have been disabled.` | wydanie bez funkcji Pro | informacja; rdzeń działa |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vikunja` · danaco-id-1113 · plik `references/api-integracje-i-utrzymanie.md`
