---
name: vikunja
description: "Stawia i obsługuje menedżer zadań i projektów Vikunja 2.6 w jednej binarce Go: listy, kanban, Gantt, tabela, etykiety, filtry, przypomnienia, REST API z tokenami o ograniczonych uprawnieniach, webhooki podpisane HMAC, CalDAV, kopie dump i restore, baza SQLite albo PostgreSQL. Używaj zawsze, gdy zadanie brzmi: lista zadań albo kanban dla klienta, prosty tracker projektów bez Dockera, zadania zakładane z API przez inny system, powiadomienie o nowym zadaniu do innej aplikacji, kalendarz zadań w telefonie, także gdy użytkownik nie wymienia Vikunji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1113
  program: vikunja
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "2.6.0"
---

# vikunja — zadania i projekty

Vikunja to jedna binarka: REST API, wbudowany interfejs WWW (Vue), CalDAV, webhooki i import
z innych narzędzi (`vikunja-file`, `ticktick`, `wekan`, `csv`, `planka`). Na serwerze nie działa
żadna stała instancja — każdy projekt ma własny `config.yml`, bazę SQLite i katalog plików, a
binarka leży w `/danaco-nexus/danaco-programs/aplikacje/vikunja/program` (tylko do odczytu).

## Kiedy vikunja, a kiedy inny program

- **vikunja** — lista zadań, kanban, harmonogram dla małej firmy lub zespołu projektowego; zadania
  z API i webhooki do innych systemów; kalendarz zadań przez CalDAV.
- **openproject-run** — czas pracy, budżety, wiki, zależności w dużych projektach, raporty.
- **bench** (Frappe Helpdesk, CRM) — zgłoszenia klientów z SLA albo lejek sprzedaży.
- **odoo** — zadania jako część ERP (sprzedaż, faktury, projekty rozliczane).
- **pocketbase** — gdy model zadań ma być częścią własnej aplikacji, a nie osobnym narzędziem.

## Zasady pracy

1. **Instancję zakładaj skryptem** `$SKILL_DIR/scripts/vikunja-instancja.sh przygotuj <katalog>`:
   tworzy `config.yml` (600) z wolnym portem na 127.0.0.1, `publicurl`, losowym sekretem,
   wyłączoną rejestracją, strefą `Europe/Warsaw`, SQLite i katalogiem plików, potem wykonuje migracje.
   Bez `service.publicurl` każde polecenie kończy się kodem 1:
   `service.publicurl is required when cors.enable is true`.
2. **Zawsze `--config` z pełną ścieżką.** Bez niej Vikunja szuka `config.yml` w bieżącym katalogu
   i obok binarki, a ścieżki bazy i plików względne liczy od katalogu uruchomienia.
3. **Hasło konta podawaj `-p` z pliku**, bo bez terminala pytanie o hasło kończy się błędem
   `inappropriate ioctl for device`. Hasło generuj losowo do pliku 600, nie wypisuj go.
4. **Integracje tylko na tokenach `tk_…` z uprawnieniami i datą ważności**, nie na haśle ani JWT
   użytkownika; operacja poza zakresem tokenu dostaje 401.
5. **Zdrowie sprawdzaj `vikunja healthcheck --config …` albo `GET /api/v1/info`**; ścieżka
   `/api/v1/health` nie istnieje (404).
6. **Serwer w tle zawsze zatrzymuj** (`vikunja-instancja.sh stop` w `trap`): trzyma port i bazę WAL.

## Przepisy

Instancja, konto bez publicznej rejestracji, serwer i kontrola zdrowia:

```bash przepis
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" przygotuj inst
umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(16))' > haslo
vikunja user create --config "$PWD/inst/config.yml" -u anna -e anna@example.com -p "$(cat haslo)"
trap 'bash "$SKILL_DIR/scripts/vikunja-instancja.sh" stop inst' EXIT
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" start inst
vikunja healthcheck --config "$PWD/inst/config.yml"
python3 "$SKILL_DIR/scripts/vikunja-api.py" "http://127.0.0.1:$(cat inst/vikunja.port)" GET /info | cut -c1-40
# oczekiwane: User was created successfully.
# oczekiwane: API server is healthy
# oczekiwane: "version":"v2.6.0"
```

Projekt, zadania z priorytetem i filtr „niezrobione z priorytetem co najmniej 3” (etykietę
w filtrze API podaje się numerem id, nazwa daje kod 4019):

```bash przepis
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" przygotuj inst >/dev/null
umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(16))' > haslo
vikunja user create --config "$PWD/inst/config.yml" -u anna -e anna@example.com -p "$(cat haslo)" >/dev/null 2>&1
trap 'bash "$SKILL_DIR/scripts/vikunja-instancja.sh" stop inst' EXIT
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" start inst >/dev/null
api() { python3 "$SKILL_DIR/scripts/vikunja-api.py" "http://127.0.0.1:$(cat inst/vikunja.port)" "$@"; }
api --login anna haslo jwt
api --token jwt PUT /projects '{"title":"Wdrożenie sklepu"}' | cut -c1-40
api --token jwt PUT /projects/2/tasks '{"title":"Zdjęcia produktów","priority":4}' >/dev/null
api --token jwt PUT /projects/2/tasks '{"title":"Archiwum faktur","priority":1}' >/dev/null
api --token jwt GET '/tasks?filter=done+%3D+false+%26%26+priority+%3E%3D+3' | grep -o '"title":"[^"]*"'
api --token jwt GET '/tasks?filter=labels+in+pilne' | cut -c1-30
# oczekiwane: 201 {"id":2,"title":"Wdrożenie sklepu"
# oczekiwane: "title":"Zdjęcia produktów"
# oczekiwane: "code":4019
```

Token integracji z samym odczytem zadań: odczyt 200, tworzenie projektu i usuwanie zadania 401:

```bash przepis
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" przygotuj inst >/dev/null
umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(16))' > haslo
vikunja user create --config "$PWD/inst/config.yml" -u anna -e anna@example.com -p "$(cat haslo)" >/dev/null 2>&1
trap 'bash "$SKILL_DIR/scripts/vikunja-instancja.sh" stop inst' EXIT
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" start inst >/dev/null
api() { python3 "$SKILL_DIR/scripts/vikunja-api.py" "http://127.0.0.1:$(cat inst/vikunja.port)" "$@"; }
api --login anna haslo jwt >/dev/null
api --token jwt PUT /tokens '{"title":"integracja-sklep","expires_at":"2030-12-31T23:59:59+01:00","permissions":{"tasks":["read_all"]}}' --pole-do-pliku token api.token
api --token api.token GET /tasks | cut -c1-3 | sed 's/^/odczyt: /'
api --token api.token PUT /projects '{"title":"x"}' | cut -c1-3 | sed 's/^/tworzenie projektu: /'
# oczekiwane: pole token zapisane w api.token
# oczekiwane: odczyt: 200
# oczekiwane: tworzenie projektu: 401
```

Kopia `dump` (zawiera sekret z konfiguracji) i diagnoza `doctor`; brak `publicurl` daje kod 1:

```bash przepis
bash "$SKILL_DIR/scripts/vikunja-instancja.sh" przygotuj inst >/dev/null
vikunja dump --config "$PWD/inst/config.yml" -p . -f kopia >/dev/null 2>&1
python3 -m zipfile -l kopia.zip | grep -c '^database/' | sed 's/^/tabel w kopii: /'
python3 -m zipfile -l kopia.zip | grep -o '^config.yml'
vikunja doctor --config "$PWD/inst/config.yml" 2>&1 | tail -1
grep -v publicurl inst/config.yml > bez-publicurl.yml
if vikunja migrate --config "$PWD/bez-publicurl.yml" >blad.txt 2>&1; then echo "bez publicurl: kod 0"; else echo "bez publicurl: kod $?"; fi
grep -o 'service.publicurl is required[^"]*' blad.txt
# oczekiwane: config.yml
# oczekiwane: All checks passed
# oczekiwane: bez publicurl: kod 1
# oczekiwane: service.publicurl is required when cors.enable is true
```

## Polecenia

| Polecenie | Działanie |
|---|---|
| `web` | serwer API i interfejsu WWW na `service.interface` |
| `migrate` (`list`, `rollback`) | migracje bazy; przy pierwszym starcie wykonuje je też `web` |
| `user create -u -e -p`, `user list`, `user set-admin`, `user reset-password` | konta z wiersza poleceń |
| `healthcheck` | kod 0, gdy API odpowiada |
| `doctor` | system, konfiguracja, baza, katalog plików ze znacznikiem wyniku każdej kontroli |
| `dump -p KATALOG -f NAZWA`, `restore PLIK` | kopia i odtworzenie całej instancji |
| `repair`, `testmail ADRES` | naprawy danych, próba poczty |
| `--config PLIK` | plik konfiguracji (opcja globalna, każde podpolecenie) |

## Pułapki

- Każdy start zapisuje `Pro features have been disabled.` — to informacja, rdzeń działa
  bez funkcji Pro.
- Archiwum `dump` zawiera `config.yml` z sekretem JWT i hasłami — przechowuj je jak sekret.
- Webhook na adres lokalny (`127.0.0.1`, sieć prywatna) nie dochodzi: ochrona SSRF blokuje go
  w dzienniku `prohibited IP address`; świadome wyłączenie opisuje plik w `references/`.
- SQLite w trybie WAL tworzy `vikunja.db-wal` i `vikunja.db-shm`; kopiuj bazę po zatrzymaniu
  serwera albo `dump`, a usuwając bazę usuń też te pliki.
- JWT z `/login` i token `tk_…` z `/tokens` zapisuj do pliku 600 (`--pole-do-pliku`), nie na ekran.

## Weryfikacja wyniku

`vikunja doctor` („All checks passed”) → `healthcheck` → logowanie i założenie projektu przez
API → token integracji z próbą operacji spoza zakresu (401) → `dump` i próbne `restore` → Caddy
z TLS przed `127.0.0.1:<port>`, `publicurl` = adres domeny.

## Pliki paczki

- `scripts/vikunja-instancja.sh` — `przygotuj|start|stop <katalog> [port]`: konfiguracja,
  migracje i serwer w tle; używaj przy każdej nowej instancji i próbie.
- `scripts/vikunja-api.py` — logowanie do pliku tokenu i wywołania REST z tokenem z pliku
  (`--pole-do-pliku` zapisuje sekret z odpowiedzi bez wypisywania); używaj w skryptach integracji.
- `references/api-integracje-i-utrzymanie.md` — czytaj przy strukturze projektów, filtrach,
  tokenach, webhookach HMAC, CalDAV, poczcie, konfiguracji produkcyjnej i odtwarzaniu kopii.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vikunja` · danaco-id-1113 · plik `SKILL.md`
