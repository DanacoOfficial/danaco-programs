---
name: bench
description: "frappe-bench 5.31 (polecenie bench) zakłada i obsługuje środowisko platformy Frappe 15 w katalogu projektu: bench init, aplikacje (Frappe CRM, Helpdesk, ERPNext, HRMS) z lokalnej kopii, witryny, build, serve, migrate, kopie i odtworzenie, klucze API, jednostki systemd. Używaj zawsze, gdy zadanie brzmi: postaw Frappe CRM, Helpdesk albo ERPNext, nowa witryna Frappe, kopia lub odtworzenie Frappe, integracja z API Frappe, porty i procesy bencha na serwerze współdzielonym, także gdy użytkownik nie wymienia bench. ERP z polską księgowością to odoo, lekki backend z kontami pocketbase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run. bench init pobiera Frappe z GitHub (sieć, ok. 1,1 GB)."
metadata:
  danaco-id: danaco-id-1062
  program: bench
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "5.31.0"
---

# bench — środowisko platformy Frappe

Frappe to framework (Python, MariaDB lub PostgreSQL, Redis, Node), na którym działają Frappe CRM,
Helpdesk, ERPNext i HRMS. `bench` zarządza całością:

| Pojęcie | Co to jest | Gdzie |
|---|---|---|
| bench | katalog z frameworkiem, aplikacjami, venv i node_modules (ok. 1,1 GB, z CRM 1,8 GB) | `frappe-bench/` |
| aplikacja | pakiet Python i JS (`frappe`, `crm`, `erpnext`) | `apps/<nazwa>` |
| witryna | instancja z własną bazą i plikami, wybierana po nagłówku `Host` | `sites/<domena>/` |
| procesy | web (gunicorn), kolejki RQ, scheduler, socketio, Redis | `Procfile`, jednostki systemd |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| `bench` | frappe-bench 5.31.0 z `/danaco-nexus/danaco-programs/applications/frappe-crm/srodowisko`, Node 24 na PATH |
| Python dla `init` | `/danaco-nexus/danaco-programs/code/python/interpretery/cpython-3.12-linux-x86_64-gnu/bin/python3.12` |
| Frappe po `init` | 15.122.0 (`--frappe-branch version-15`, z GitHub), 80 s przy obciążonym serwerze |
| kopia Frappe CRM | `/danaco-nexus/danaco-programs/applications/frappe-crm/program` (1.85.1) |
| Redis | `valkey-server` pod nazwą `redis-server` w katalogu `bin` projektu (skrypt paczki) |
| bazy | MariaDB tylko jako usługa systemowa; PostgreSQL bez Frappe CRM (szczegóły w references) |

Kiedy co innego: ERP z polską księgowością i KSeF — `odoo`; lekki backend z kontami i REST —
`pocketbase`; aplikacja Django — `python-web`.

## Przebieg pracy

1. Przygotuj katalog `bin` projektu: `eval "$($SKILL_DIR/scripts/przygotuj-bin.sh <projekt>)"` —
   bench szuka `redis-server` i `yarn`, których pod tymi nazwami na serwerze nie ma. Nie używaj
   `~/bin`: dom konta jest zamknięty do zapisu.
2. `bench init frappe-bench --frappe-branch version-15 --python <python3.12> --skip-redis-config-generation --skip-assets --no-backups`
   z `nice -n 10`.
3. W `frappe-bench/`: `$SKILL_DIR/scripts/ustaw-porty.sh <pierwszy port>` — domyślne
   `gunicorn_workers: 65`, Redis 13000 i 11000, web 8000, socketio 9000 kolidują z innymi zadaniami.
4. Valkey dla bencha: `valkey-server --port <p> --bind 127.0.0.1 --save '' --appendonly no --daemonize yes`.
5. Aplikacja, witryna, polskie ustawienia, `bench build`, API — `references/witryna-crm-i-utrzymanie.md`.

## Przepisy

### Wersja i polecenia bencha

```bash przepis
bench --version
bench --help | grep -oE '^  (init|get-app|backup|migrate)\b' | sort
# oczekiwane: 5.31.0
# oczekiwane: get-app
# oczekiwane: init
```

`new-site`, `set-config`, `list-apps` należą do Frappe — działają dopiero w katalogu `frappe-bench`.
Poza nim bench wypisuje `WARN: Command not being executed in bench directory`.

### Katalog bin projektu: redis-server i yarn

```bash przepis
eval "$("$SKILL_DIR/scripts/przygotuj-bin.sh" .)"
redis-server --version | grep -o 'Valkey server'
yarn --version
# oczekiwane: Valkey server
# oczekiwane: 1.22.22
```

### `init` do istniejącego katalogu kończy się kodem 0

```bash przepis
mkdir frappe-bench
bench init frappe-bench --skip-assets > log.txt 2>&1; echo "kod $?"
grep -o 'ERROR: Bench instance already exists at frappe-bench' log.txt
# oczekiwane: kod 0
# oczekiwane: ERROR: Bench instance already exists at frappe-bench
```

W skryptach nie polegaj na kodzie wyjścia `bench init`: sprawdź wiersz `SUCCESS: Bench … initialized`
albo obecność `frappe-bench/apps/frappe`.

### Pełny `init` z portami serwera

```bash przepis-bez-uruchomienia
# powód: pobiera Frappe z GitHub i instaluje ok. 1,1 GB zależności; sprawdzone ręcznie 10.10.2026 (80 s, SUCCESS)
eval "$("$SKILL_DIR/scripts/przygotuj-bin.sh" .)"
nice -n 10 bench init frappe-bench --frappe-branch version-15 \
  --python /danaco-nexus/danaco-programs/code/python/interpretery/cpython-3.12-linux-x86_64-gnu/bin/python3.12 \
  --skip-redis-config-generation --skip-assets --no-backups
cd frappe-bench && "$SKILL_DIR/scripts/ustaw-porty.sh" 18051
```

Ostrzeżenie yarn `Cannot find a suitable global folder … ~/.yarn` jest nieszkodliwe. Po `init`
`sites/common_site_config.json` ma porty z przydzielonego zakresu i `gunicorn_workers: 2`.

## Kryteria dobrej instancji

1. Porty z przydzielonego zakresu, nasłuch 127.0.0.1, domena przez `caddy` (`reverse_proxy` na web
   i `/socket.io` na socketio).
2. `gunicorn_workers` 2–4, scheduler włączony tylko w produkcji.
3. System Settings: strefa `Europe/Warsaw`, język, waluta, formaty — nowa witryna ma `Asia/Kolkata`.
4. Hasło Administratora z generatora, integracje na osobnym użytkowniku z kluczem API.
5. `backup --with-files` przed każdą zmianą, próba odtworzenia przynajmniej raz.
6. `bench build` po zmianie aplikacji, `migrate` po aktualizacji.
7. Frappe CRM, Helpdesk, ERPNext na MariaDB.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `redis-server: command not found` | brak dowiązania | `scripts/przygotuj-bin.sh` |
| `yarn: command not found` przy `init` | corepack nie włączony | `scripts/przygotuj-bin.sh` |
| porty 13000, 11000, 8000 zajęte, 65 procesów gunicorn | wartości domyślne | `scripts/ustaw-porty.sh` |
| czasy rekordów przesunięte o +5:30 | strefa `Asia/Kolkata` | System Settings (references) |
| `/crm` → 500, `bundled_assets … NoneType` | brak `bench build` | `bench build` |
| `DatatypeMismatch … smallint` | Frappe CRM na PostgreSQL | MariaDB |
| `ERROR: Bench instance already exists`, kod 0 | katalog istnieje | nowa nazwa; sprawdzaj `SUCCESS` |

## Pliki paczki

- `scripts/przygotuj-bin.sh` — katalog `bin` projektu z `redis-server` (Valkey) i `yarn`; uruchom przed `bench init`.
- `scripts/ustaw-porty.sh` — porty i liczba procesów dla serwera współdzielonego; uruchom w `frappe-bench/` zaraz po `init`.
- `references/witryna-crm-i-utrzymanie.md` — czytaj przy stawianiu Frappe CRM, witryny, ustawień polskich,
  API, kopii, systemd i wyborze bazy danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bench` · danaco-id-1062 · plik `SKILL.md`
