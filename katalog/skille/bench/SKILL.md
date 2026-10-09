---
name: bench
description: "frappe-bench 5.31 (`bench`) — zakłada i obsługuje środowisko platformy Frappe 15 (Frappe CRM, Helpdesk, ERPNext, HRMS) w katalogu projektu: `init`, `get-app` z lokalnej kopii, `new-site`, `build`, `serve`, `migrate`, `backup`/`restore`, klucze API, jednostki systemd. Uczy modelu bench → aplikacje → witryny → procesy, ustawień polskich (strefa w System Settings, nie `set-config`), portów i liczby procesów na serwerze współdzielonym, granic baz danych (MariaDB zablokowana przez AppArmor dla instancji prywatnych; PostgreSQL działa dla Frappe, ale Frappe CRM na nim zawodzi). Sięgaj po ten skill przy „postaw Frappe CRM/Helpdesk/ERPNext”, „bench init”, „nowa witryna Frappe”, „kopia i odtworzenie Frappe”, „API Frappe”. CRM na innym stosie → `twenty-wzorzec`; ERP Python bez Frappe → `odoo`."
---

# bench — środowisko platformy Frappe

## 1. Model i kiedy sięgać

Frappe to framework (Python + MariaDB/PostgreSQL + Redis + Node), na którym działają aplikacje:
Frappe CRM, Helpdesk, ERPNext, HRMS. `bench` zarządza całością:

| Pojęcie | Co to jest | Gdzie |
|---|---|---|
| **bench** | katalog z frameworkiem, aplikacjami, venv i node_modules (≈1,8 GB z CRM) | `frappe-bench/` |
| **aplikacja** | pakiet Python+JS (`frappe`, `crm`, `erpnext`) | `apps/<nazwa>` |
| **witryna (site)** | instancja z własną bazą i plikami; wybierana po nagłówku `Host` | `sites/<domena>/` |
| **DocType** | model danych + formularz + uprawnienia + API REST | definicje w aplikacjach |
| **procesy** | web (gunicorn), pracownicy kolejek (RQ: short/default/long), scheduler, socketio, Redis cache i queue | `Procfile`, jednostki systemd |

Jeden bench może obsługiwać wiele witryn (wielu klientów, jedna wersja kodu). Witryna = domena:
`crm.klient.pl` → `sites/crm.klient.pl`.

Kiedy NIE: lekki CRM bez ERP → `twenty-wzorzec`; ERP z polską księgowością i KSeF → `odoo`;
proste API z bazą → `pocketbase`/`python-web`.

## 2. Na serwerze (sprawdzone 02.10.2026)

| Element | Wartość |
|---|---|
| `bench` | nakładka: frappe-bench **5.31.0**, Node 24 z `/danaco-nexus/danaco-programs/kod/node24` na PATH |
| Python dla `init` | `/danaco-nexus/danaco-programs/kod/python/interpretery/cpython-3.12-linux-x86_64-gnu/bin/python3.12` |
| Frappe po `init` | **15.121.3** (`--frappe-branch version-15`) |
| Kopia Frappe CRM | `/danaco-nexus/danaco-programs/aplikacje/frappe-crm/program` (1.85.1, AGPL-3.0) |
| Redis | `valkey-server` pod nazwą `redis-server` (dowiązanie w katalogu projektu) |
| MariaDB | usługa systemowa `mariadb` **wyłączona**; prywatna instancja w `$TMPDIR` niemożliwa (rozdz. 6) |
| PostgreSQL | `initdb`/`pg_ctl` — klaster próbny działa |

Środowisko narzuca nazwy poleceń, których serwer nie ma pod tymi nazwami. Przygotuj katalog `bin`
projektu (nie `~/bin` — katalog domowy jest zamknięty do zapisu):

```bash
P=/sciezka/projektu; mkdir -p $P/bin && cd $P
ln -sf "$(readlink -f /danaco-nexus/danaco-programs/bin/valkey-server)" bin/redis-server
export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 PATH=$P/bin:/danaco-nexus/danaco-programs/kod/node24/program/bin:$PATH NPM_CONFIG_CACHE=$P/.cache/npm
corepack enable --install-directory "$P/bin"       # yarn 1.22.22, pnpm
```

`UV_CACHE_DIR` jest ustawione globalnie (`/danaco-nexus/danaco-cache`) — nie nadpisuj.

## 3. Przepis główny: bench, CRM, witryna, API (czasy z 02.10.2026)

### 3.1 `init` i ustawienia współdzielonego serwera

```bash
nice -n 19 ionice -c3 bench init frappe-bench --frappe-branch version-15 \
  --python /danaco-nexus/danaco-programs/kod/python/interpretery/cpython-3.12-linux-x86_64-gnu/bin/python3.12 \
  --skip-redis-config-generation --skip-assets --no-backups          # 11 s — SUCCESS: Bench frappe-bench initialized
cd frappe-bench
bench set-config -g redis_cache redis://127.0.0.1:18051
bench set-config -g redis_queue redis://127.0.0.1:18052
bench set-config -g redis_socketio redis://127.0.0.1:18051
bench set-config -g -p gunicorn_workers 2
bench set-config -g -p webserver_port 18055
bench set-config -g -p socketio_port 18056
bench set-config -g -p file_watcher_port 18057
```

Domyślne wartości po `init` są niebezpieczne na serwerze współdzielonym: `gunicorn_workers: 65`
(2 × 32 CPU + 1), Redis na **13000** i **11000**, web 8000, socketio 9000 — porty mogą należeć do
kogoś innego. Ustaw porty z przydzielonego zakresu przed pierwszym uruchomieniem (`-p` = wartość
jako liczba, nie napis). Ostrzeżenie yarn `Cannot find a suitable global folder … ~/.yarn` jest
nieszkodliwe.

Redis/Valkey dla bencha (dwie instancje, bez zapisu na dysk):

```bash
for p in 18051 18052; do valkey-server --port $p --bind 127.0.0.1 --save '' --appendonly no --daemonize yes \
  --pidfile $P/valkey-$p.pid --logfile $P/valkey-$p.log --dir $P; done
```

### 3.2 Aplikacja z lokalnej kopii

```bash
bench get-app crm /danaco-nexus/danaco-programs/aplikacje/frappe-crm/program --skip-assets     # 16,6 s, bez sieci
```

Lokalna ścieżka zamiast URL GitHub: szybciej i ta sama wersja co sprawdzona. Ostrzeżenie
`--depth is ignored in local clones` jest nieszkodliwe. Przy pierwszym wdrożeniu dla klienta dodaj
`--resolve-deps` (instaluje zależne aplikacje z `pyproject`/`hooks`).

### 3.3 Witryna

```bash
umask 077; AP=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))"); printf '%s' "$AP" > ../admin.haslo
bench new-site crm.klient.pl --db-type mariadb --db-host 127.0.0.1 --db-root-username ADMIN_BAZY \
  --db-root-password "$HASLO_ADMINA_BAZY" --admin-password "$AP" --install-app crm
bench use crm.klient.pl                     # witryna domyślna dla `bench serve`
```

Na PostgreSQL (próba): `--db-type postgres --db-port 18053 --db-root-username postgres` —
witryna z CRM powstała w **18 s**, z ostrzeżeniem `PostgreSQL support is limited to Frappe v16 and
above`. Ograniczenia w rozdz. 6.

### 3.4 Polskie ustawienia — w System Settings, nie w `site_config`

```bash
bench --site crm.klient.pl execute frappe.client.set_value \
  --args "['System Settings','System Settings','time_zone','Europe/Warsaw']"
bench --site crm.klient.pl execute frappe.utils.get_system_timezone        # "Europe/Warsaw"
```

Sprawdzone: nowa witryna ma strefę **`Asia/Kolkata`** (rekord ToDo utworzony o 00:49 UTC dostał
czas 06:19). `bench --site … set-config time_zone Europe/Warsaw` zapisuje tylko `site_config.json`
i **nie zmienia** strefy, której używa Frappe; po zmianie w System Settings czas rekordu to 02:49
(UTC+2). Tą samą metodą: `language` `pl`, `country` `Poland`, `currency` `PLN`, `date_format`
`dd.mm.yyyy`, `number_format` `#.###,##`. Kreator konfiguracji w przeglądarce ustawia to samo
przy pierwszym logowaniu.

### 3.5 Zasoby frontendu, serwer, logowanie

```bash
nice -n 19 bench build                       # 27 s (frappe + crm); bez tego /crm → 500 („bundled_assets … NoneType”)
bench serve --port 18055 &                   # serwer deweloperski
curl -s http://127.0.0.1:18055/api/method/ping                                  # {"message":"pong"}
curl -s -c ciastka -X POST http://127.0.0.1:18055/api/method/login -H 'Content-Type: application/json' \
  -d "{\"usr\":\"Administrator\",\"pwd\":\"$AP\"}"                              # {"message":"Logged In","home_page":"/crm",…}
curl -s -o /dev/null -w '%{http_code}\n' -b ciastka http://127.0.0.1:18055/crm   # 200 (po build)
```

`--skip-assets` przy `init`/`get-app` przyspiesza, ale przed pokazaniem interfejsu trzeba `bench build`.

### 3.6 API z kluczem (integracje)

```bash
umask 077
bench --site crm.klient.pl execute frappe.core.doctype.user.user.generate_keys --args "['Administrator']" \
  | python3 -c "import json,sys; open('api.sekret','w').write(json.load(sys.stdin)['api_secret'])"
KEY=$(bench --site crm.klient.pl execute frappe.db.get_value --args "['User','Administrator','api_key']" | tr -d '"')
curl -s -X POST http://127.0.0.1:18055/api/resource/ToDo -H "Authorization: token $KEY:$(< api.sekret)" \
  -H 'Content-Type: application/json' -d '{"description":"Zadzwonić do klienta"}'      # {"data":{"name":"uedti6ctcl",…}}
```

Integracje używają klucza **osobnego użytkownika z ograniczoną rolą**, nie Administratora. Sesja
z ciasteczka do żądań zapisu wymaga tokenu CSRF (`CSRFTokenError: Invalid Request`) — do skryptów
używaj `Authorization: token`. REST: `GET/POST /api/resource/<DocType>`, `PUT/DELETE
/api/resource/<DocType>/<name>`, metody: `/api/method/<ścieżka.funkcji>`.

## 4. Utrzymanie

| Zadanie | Polecenie | Próba 02.10.2026 |
|---|---|---|
| kopia z plikami | `bench --site S backup --with-files` | 0,6 s: baza `.sql.gz` 232 KiB, `files.tar`, `private-files.tar`, `site_config_backup.json` w `sites/S/private/backups/` |
| odtworzenie | `bench --site S2 --force restore /pełna/ścieżka/baza.sql.gz --db-root-username … --db-root-password …` (+ `--with-public-files`, `--with-private-files`) | 3,8 s; liczba rekordów zgodna z kopią |
| migracja po aktualizacji kodu | `bench --site S migrate` | 5,4 s |
| stan kolejek i schedulera | `bench --site S doctor` | „Scheduler disabled”, „Workers online: 0” na świeżej witrynie |
| włączenie schedulera | `bench --site S enable-scheduler` | (produkcja) |
| aplikacje witryny | `bench --site S list-apps` | `frappe 15.121.3 version-15` |
| jednostki systemd | `bench setup systemd --yes` | 12 plików w `config/systemd/` (web, 3 kolejki, schedule, socketio, 2× redis, targety); `--create-symlinks` instaluje je w systemie — to decyzja administratora |

Kopie: zanim zrobisz `migrate`, `get-app`, `update` — `backup --with-files`, a kopię przenieś poza
bench. Kopia z PostgreSQL odtwarza się tylko do PostgreSQL, z MariaDB — do MariaDB.

Wygenerowane jednostki wskazują ścieżki z chwili generowania (np. `redis-server` z katalogu `bin`
projektu, gunicorn `-b 127.0.0.1:<webserver_port> -w <gunicorn_workers>`) — generuj je z
docelowego katalogu i po ustawieniu portów.

## 5. Kryteria dobrej instancji Frappe

1. Porty z przydzielonego zakresu, nasłuch 127.0.0.1, domena przez `caddy` (`reverse_proxy` na port web
   i `/socket.io` na port socketio).
2. `gunicorn_workers` 2–4, jedna kolejka na typ (`short`, `default`, `long`), scheduler włączony
   tylko w produkcji.
3. System Settings: strefa, język, waluta, formaty — ustawione i sprawdzone (`get_system_timezone`).
4. Administrator z hasłem z generatora, integracje na osobnym użytkowniku z kluczem API.
5. Kopia `--with-files` cyklicznie i przed każdą zmianą; próba odtworzenia przynajmniej raz.
6. `bench build` po każdej zmianie aplikacji; `migrate` po każdej aktualizacji.
7. Baza: MariaDB dla Frappe CRM/ERPNext (rozdz. 6).

## 6. Bazy danych — co działa na tym serwerze

- **MariaDB prywatna (w `$TMPDIR`) — nie zadziała.** `mariadb-install-db --datadir=$TMPDIR/…` kończy
  się `Can't create/write to file './ddl_recovery.log' (Errcode: 13 "Permission denied")`, mimo
  poprawnych praw katalogu. Przyczyna potwierdzona w dzienniku jądra:
  `apparmor="DENIED" operation="mknod" profile="mariadbd" name="…/ddl_recovery.log"` — profil
  AppArmor `mariadbd` pozwala serwerowi pisać tylko w swoich katalogach systemowych. Nie obchodź
  tego. Witryna produkcyjna na MariaDB = usługa `mariadb` włączona przez właściciela serwera
  i konto z prawem tworzenia baz (README: `/danaco-nexus/danaco-programs/serwery/mariadb/README.md`).
- **PostgreSQL — Frappe działa, Frappe CRM nie.** Witryna na PostgreSQL: instalacja `frappe` i
  `crm`, logowanie, API, ToDo, kopia i odtworzenie — działają. Utworzenie leada
  (`POST /api/resource/CRM Lead`) kończy się `DatatypeMismatch: argument of AND must be type
  boolean, not type smallint` w zapytaniu o `CRM Service Level Agreement` — kod CRM zakłada MySQL.
  Frappe sam ostrzega, że PostgreSQL wspiera od v16. Wniosek: PostgreSQL tylko do prób frameworka;
  CRM, Helpdesk i ERPNext — MariaDB.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `redis-server: command not found` | brak dowiązania | `bin/redis-server` → valkey-server (rozdz. 2) |
| `yarn: command not found` przy `init` | corepack nie włączony | `corepack enable --install-directory $P/bin` |
| zapis do `~/bin` odrzucony | katalog domowy zamknięty | katalog `bin` projektu |
| `gunicorn_workers: 65`, porty 13000/11000/8000 | wartości domyślne | rozdz. 3.1 |
| czasy rekordów przesunięte o +5:30 | strefa `Asia/Kolkata` | rozdz. 3.4 |
| `/crm` → 500, `bundled_assets … 'NoneType' object has no attribute 'get'` | brak `bench build` | `bench build` |
| `CSRFTokenError` przy POST z ciasteczkiem | sesja bez tokenu CSRF | klucz API (`Authorization: token`) |
| `DatatypeMismatch … smallint` | CRM na PostgreSQL | MariaDB |
| `Permission denied` na `ddl_recovery.log` | AppArmor `mariadbd` | usługa systemowa MariaDB |
| `WARN: Command not being executed in bench directory` | polecenie poza `frappe-bench/` | `cd frappe-bench` |

## 8. Sprzątanie po próbie

Zatrzymaj `bench serve` (PID procesu `frappe.utils.bench_helper frappe serve` — `ss -ltnp` na
porcie web), Valkey (`kill $(< valkey-PORT.pid)`), PostgreSQL (`pg_ctl stop -m fast`), potem `rm -r`
katalogu projektu (≈1,9 GB). Nic nie zostaje w `~`.

## 9. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `valkey-server` | cache, kolejka i socketio Frappe |
| PostgreSQL / MariaDB | baza witryny (rozdz. 6) |
| `caddy` | domena i TLS przed gunicorn i socketio |
| `playwright-mcp` | test interfejsu `/crm` po wdrożeniu |
| `odoo`, `twenty-wzorzec` | alternatywy ERP/CRM |

## 10. Licencje

frappe-bench — GPL-3.0-only (`frappe_bench-5.31.0.dist-info/METADATA`); Frappe Framework — MIT;
Frappe CRM — AGPL-3.0 (plik `LICENSE` kopii); ERPNext i HRMS — GPL-3.0 (sprawdź przy wyborze).
AGPL wymaga udostępnienia zmodyfikowanego kodu także użytkownikom usługi sieciowej.
