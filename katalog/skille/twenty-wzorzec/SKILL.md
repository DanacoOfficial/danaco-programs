---
name: twenty-wzorzec
description: "Twenty CRM 2.41.0 (kopia wzorcowa źródeł — TS/React/NestJS/PostgreSQL) — nowoczesny, otwarty CRM: firmy, osoby, szanse, lejki sprzedaży, zadania, poczta i kalendarz, API REST/GraphQL, webhooki. Sięgaj po ten skill, gdy klient potrzebuje modernego, lekkiego CRM webowego (nie enterprise/ERP) i akceptuje samodzielne wdrożenie (server+worker+front, własna baza PostgreSQL). Do CRM na platformie Frappe (głębsza integracja z ERP/HR/księgowością) użyj skilla `bench`/Frappe CRM — inny stos technologiczny, inny kompromis. Na serwerze leży TYLKO archiwum źródeł (nie zbudowane) — budowa (`nx build`) trwa 5–20 min i potrzebuje 4–8 GB RAM na wydanie; nie buduj bez wyraźnej potrzeby na tym współdzielonym serwerze."
---

# twenty-wzorzec — CRM Twenty 2.41.0 (kopia wzorcowa źródeł, TS/React/NestJS)

## 1. Do czego służy, mocne strony, kiedy NIE używać

Twenty to open-source CRM budowany na nowoczesnym stosie webowym: **NestJS** (backend, TypeScript),
**React** (frontend), **PostgreSQL** (baza), **Redis/Valkey** (kolejka/cache), zarządzany monorepo przez
**Nx**. Na serwerze leży **archiwum źródeł wydania `v2.41.0`** —
`/danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz` (41 180 wpisów, sprawdzone `tar -tzf`) —
**NIE zbudowane** (świadoma decyzja poprzedniego autora, patrz `README.md` programu: budowa nx to
5–20 min i 4–8 GB RAM PER WYDANIE, oficjalnie wspierany sposób uruchomienia to Docker).

**Mocne strony (z treści archiwum i dokumentacji projektu, sprawdzone przez rozpakowanie fragmentów):**
- **Model danych CRM czytelny dla klienta końcowego** — firmy, osoby, szanse (deals), lejki, zadania,
  integracja poczty/kalendarza, API REST i GraphQL, webhooki — pokrywa typowe potrzeby CRM bez narzutu
  całego ekosystemu ERP.
- **Konfiguracja przez zmienne środowiskowe jest w pełni jawna** — sprawdzone: wyciągnięty
  `packages/twenty-server/.env.example` pokazuje WSZYSTKIE opcjonalne integracje (Google/Microsoft OAuth,
  SMTP, Sentry, billing Stripe...) jako jasno skomentowane, domyślnie wyłączone — łatwo ocenić zakres
  wdrożenia dla konkretnego klienta bez czytania kodu.
- **`docker-compose.yml` z pakietu `twenty-docker`** (sprawdzone, wyciągnięty z archiwum) dokumentuje
  PRECYZYJNIE wymagany zestaw usług i zmiennych — dobra podstawa do napisania jednostek systemd
  dla wdrożenia bez Dockera (zgodnie z notatką programu „bez Dockera” na tym serwerze).
- **Skrypt startowy (`entrypoint.sh`, sprawdzony, wyciągnięty z archiwum) daje GOTOWĄ sekwencję** kroków
  startowych produkcyjnych: sprawdzenie czy schemat `core` istnieje w bazie → `yarn database:init:prod`
  (pierwszy raz) → `command:prod cache:flush` → `command:prod upgrade` → `cache:flush` → rejestracja
  cronów (`command:prod cron:register:all`) → start serwera. To jest właściwa kolejność operacji przy
  aktualizacji/pierwszym wdrożeniu, nie trzeba jej zgadywać z dokumentacji online.

**Kiedy NIE używać / czym zastąpić:**
- **Gdy klient potrzebuje modułów ERP/HR/księgowości obok CRM** — Twenty jest skupiony wyłącznie na CRM;
  do szerszego ekosystemu użyj `bench`/Frappe (ERPNext + CRM na jednej platformie).
- **Budowa na tym serwerze bez realnej potrzeby wdrożenia** — patrz ostrzeżenie w opisie: 5–20 min i
  4–8 GB RAM per wydanie na współdzielonym serwerze produkcyjnym to realny koszt; testuj/planuj na
  podstawie samego archiwum źródeł (konfiguracja, model danych, skrypty) bez budowania, dopóki nie jest
  to konkretne zadanie wdrożeniowe z przydzielonym oknem czasowym/zasobami.
- **Gdy klient wymaga wsparcia komercyjnego/SLA** — Twenty ma płatny plan Cloud/Enterprise (poza
  zakresem tej kopii wzorcowej, która jest czystym AGPL-3.0 self-hosted).
- **Do integracji telefonii/WhatsApp „z pudełka”** — sprawdzone we `.env.example`: obsługiwane są
  Gmail/Microsoft (poczta, kalendarz) i SMTP/IMAP/CalDAV ogólnie, BRAK gotowej integracji telefonii/
  WhatsApp widocznej w zmiennych środowiskowych bazowego wydania (w odróżnieniu np. od Frappe CRM, który
  ją ma — patrz skill `bench`) — jeśli to wymóg klienta, zweryfikuj dostępność wtyczki/rozszerzenia PRZED
  wyborem Twenty.

## 2. Uruchamianie na serwerze Nexusa

**Sprawdzenie obecności (bezpieczne, natychmiastowe, bez rozpakowywania całości):**
```bash
test -d /danaco-nexus/danaco-programs/aplikacje/twenty/program && echo OK
tar -tzf /danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz | wc -l    # 41180, < 1 s
```
**Wypakowanie CAŁEGO archiwum** do katalogu projektu klienta (kiedy realnie planowane jest wdrożenie):
```bash
mkdir -p /sciezka/projektu/twenty && cd /sciezka/projektu/twenty
tar -xzf /danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz --strip-components=1
```
(`--strip-components=1` usuwa poziom katalogu `twenty-twenty-v2.41.0/` z archiwum, żeby projekt zaczynał
się bezpośrednio od `packages/`).

**Wypakowanie TYLKO konkretnych plików** (do analizy/planowania bez pełnej rozpakowanej kopii — patrz
przepis 1) — dużo szybsze i nie zajmuje miejsca na dysku:
```bash
tar -xzf ARCHIWUM --wildcards '*/nazwa/pliku' -O   # -O = na stdout, bez zapisu na dysk
```

Budowa (`npx nx build twenty-server && npx nx build twenty-front`) wymaga **Node 24**, NIE domyślnego
Node 26 z PATH — sprawdzone w archiwum: `.nvmrc` = `24.16.0`, `package.json` → `"engines": {"node":
"^24.5.0", "npm": "please-use-yarn", "yarn": ">=4.0.2"}`, `"packageManager": "yarn@4.13.0"`; domyślny
`node` na serwerze to `v26.8.2` — poza zakresem `^24.5.0`. Użyj Node 24 z
`/danaco-nexus/danaco-programs/kod/node24/program/bin` (v24.21.0 — w zakresie) + `corepack yarn` (4.13.0) — pełny
przebieg budowy i uruchomienia sprawdzony 01.10.2026 (przepis 7).

## 3. Przegląd zawartości istotnej w praktyce

Struktura monorepo (Nx, katalog `packages/`) — najważniejsze pakiety (potwierdzone w spisie archiwum):
- `packages/twenty-server` — backend NestJS + TypeORM; skrypty produkcyjne w `package.json`:
  `start:prod` (`node dist/main`), `command:prod` (polecenia administracyjne — migracje, cron),
  `worker:prod` (kolejka zadań w tle), `database:init:prod` (pierwsza inicjalizacja schematu + migracja
  z flagą `--include-slow`).
- `packages/twenty-front` — frontend React.
- `packages/twenty-docker` — `docker-compose.yml` (referencyjny zestaw usług: `server`, `worker`, `db`
  [PostgreSQL], `redis`) i `twenty/entrypoint.sh` (sekwencja startowa produkcyjna — patrz sekcja 1).
- `packages/create-twenty-app` — generator szkieletu integracji/rozszerzenia (nie testowany).
- `packages/twenty-apps/` — przykładowe i wewnętrzne „aplikacje” Twenty (integracje: Discord, call-
  recorder, real-estate...) — punkt wyjścia, jeśli klient potrzebuje niestandardowej integracji.

**Zmienne środowiskowe krytyczne** (z `packages/twenty-server/.env.example`, sprawdzone):
- `PG_DATABASE_URL` — connection string PostgreSQL (`postgres://user:pass@host:5432/baza`).
- `REDIS_URL` — Redis/Valkey.
- `APP_SECRET` — sekret podpisujący sesje/tokeny — **wygeneruj losowy, długi ciąg dla każdego klienta**,
  nigdy nie zostawiaj wartości przykładowej.
- `SERVER_URL`/`FRONTEND_URL` — adresy publiczne backendu i frontendu (różne porty domyślnie: 3000/3001).
- `SIGN_IN_PREFILLED=true` (domyślnie w przykładzie) — WYŁĄCZ dla wdrożenia klienckiego (to wygoda dla
  środowiska deweloperskiego, wypełnia formularz logowania danymi testowymi).
- `IS_WORKSPACE_CREATION_LIMITED_TO_SERVER_ADMINS` — kontrola, kto może tworzyć nowe „workspace”
  (odpowiednik organizacji/tenantów) — dla wdrożenia jednoklienckiego ustaw `true`.

## 4. Przetestowane przepisy

Próby w `/danaco/nexus/skille-robocze/twenty-wzorzec/proby/` (tylko odczyt z archiwum, bez pełnego
rozpakowania — zero trwałych plików większych niż kilka KB).

### Przepis 1 — szybka inwentaryzacja archiwum bez rozpakowania
```bash
time tar -tzf /danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz | wc -l
```
**Wynik próby:** `41180` wpisów w **0,56 s**. Bezpieczny, natychmiastowy sposób potwierdzenia integralności
archiwum przed jakąkolwiek dalszą pracą (uszkodzone archiwum `.tar.gz` zwróciłoby błąd dekompresji tutaj,
zanim zaczniesz cokolwiek wypakowywać).

### Przepis 2 — wyciągnięcie jednego pliku konfiguracyjnego bez rozpakowania całości
```bash
tar -xzf ARCHIWUM --wildcards '*/twenty-server/.env.example' -O
```
**Wynik próby:** pełna treść pliku (60+ linii) na stdout w < 1 s — sprawdzone jako sposób szybkiego
przeglądu WYMAGANYCH i opcjonalnych zmiennych środowiskowych bez zajmowania miejsca na dysku
rozpakowaną kopią całego monorepo (setki MB).

### Przepis 3 — wyciągnięcie referencyjnego `docker-compose.yml`
```bash
tar -xzf ARCHIWUM --wildcards '*/twenty-docker/docker-compose.yml' -O
```
**Wynik próby:** pełna treść pliku — sekcja `server` pokazuje kompletną listę zmiennych środowiskowych,
`depends_on` z `condition: service_healthy` (serwer NIE startuje, dopóki `db`/`redis` nie zdrowe),
`healthcheck` na `/healthz`. Podstawa do przepisania na jednostki systemd bez Dockera.

### Przepis 4 — wyciągnięcie skryptu startowego produkcyjnego
```bash
tar -xzf ARCHIWUM --wildcards '*/twenty-docker/twenty/entrypoint.sh' -O
```
**Wynik próby:** pełna treść skryptu (sh) — logika: sprawdzenie istnienia schematu `core` w bazie przez
`psql -tAc "SELECT EXISTS (...)" $PG_DATABASE_URL` → jeśli puste, `yarn database:init:prod`; zawsze
`cache:flush` → `upgrade` → `cache:flush` → `cron:register:all` (z ostrzeżeniami, nie przerywa przy
błędzie pojedynczego kroku) → `exec "$@"` (przejście do właściwego polecenia startowego kontenera). To
JEST dokładna sekwencja do odtworzenia w skrypcie/jednostce systemd `ExecStartPre` dla wdrożenia bez
Dockera.

### Przepis 5 — spis skryptów `package.json` backendu
```bash
tar -xzf ARCHIWUM --wildcards '*/twenty-server/package.json' -O | python3 -c "import json,sys; print(json.load(sys.stdin)['scripts'])"
```
**Wynik próby:** pełna lista skryptów produkcyjnych (`start:prod`, `command:prod`, `worker:prod`,
`database:init:prod`, `database:migrate:prod`, `clickhouse:migrate:prod` — opcjonalna integracja
ClickHouse dla analityki, `typeorm`) — dokładne polecenia `node dist/...` do jednostek systemd (proces
`server` i osobny proces `worker`, zgodnie z notatką programu „trzy procesy pod systemd”).

### Przepis 6 — pełne rozpakowanie do katalogu projektu (wzorzec, nie wykonane w tej próbie)
```bash
mkdir -p /sciezka/projektu/twenty && cd /sciezka/projektu/twenty
tar -xzf /danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz --strip-components=1
```
**Status:** NIE wykonane w tej sesji (zajęłoby setki MB na dysku bez konkretnego celu wdrożeniowego —
zgodnie z zasadą „nie dociskaj na siłę”, poprzedni autor programu już przetestował samo rozpakowanie
przy instalacji programu, patrz `README.md` programu: „Archiwum pobrane i sprawdzone”). Wykonaj to jako
PIERWSZY krok realnego wdrożenia dla konkretnego klienta, nie jako ćwiczenie diagnostyczne.

### Przepis 7 — pełne wdrożenie lokalne end-to-end na danaco-nexus (sprawdzone 01.10.2026)

Cały przebieg od archiwum do działającego CRM (serwer, front, worker) w katalogu projektu, bez Dockera.
Czasy z próby – całość ok. 3 minut.
```bash
P=/ścieżka/projektu/twenty; mkdir -p $P && cd $P
tar -xzf /danaco-nexus/danaco-programs/aplikacje/twenty/program/twenty-v2.41.0.tar.gz --strip-components=1   # 0,7 s, 419 MB
export PATH=/danaco-nexus/danaco-programs/kod/node24/program/bin:$PATH            # Node 24.21.0 (wymóg ^24.5.0)
export COREPACK_HOME=/danaco-nexus/danaco-cache/konta/$(id -un)/corepack
export YARN_CACHE_FOLDER=/danaco-nexus/danaco-cache/konta/$(id -un)/yarn-cache YARN_ENABLE_GLOBAL_CACHE=false
corepack yarn --version                                               # 4.13.0
nice -n 19 corepack yarn install --mode=skip-build                    # 35 s → node_modules 4,4 GB, pamięć yarn 3,0 GB
export NX_DAEMON=false NX_NO_CLOUD=true
nice -n 19 corepack yarn nx build twenty-server                       # 36 s (SWC: 8905 plików w 0,75 s + 6 zależności)
NODE_OPTIONS=--max-old-space-size=8192 nice -n 19 corepack yarn nx build twenty-front   # 34 s, build 61 MB
```
Baza i kolejka – lokalne instancje w katalogu projektu (porty własne, tylko 127.0.0.1):
```bash
initdb -D pg -U twenty --auth=trust -E UTF8 --locale=C.UTF-8          # PostgreSQL 18.6 (compose używa 16 – działa)
pg_ctl -D pg -o "-p 25432 -k $P -c listen_addresses=127.0.0.1" -l pg.log start
psql -h 127.0.0.1 -p 25432 -U twenty -d postgres -c "create database twenty"
valkey-server --port 26379 --bind 127.0.0.1 --save '' --appendonly no --dir $P &   # zamiennik Redis
```
`packages/twenty-server/.env` (plik 600; `APP_SECRET` losowy – `python3 -c "import secrets;print(secrets.token_urlsafe(48))"`):
```
NODE_ENV=production
PG_DATABASE_URL=postgres://twenty@127.0.0.1:25432/twenty
REDIS_URL=redis://127.0.0.1:26379
APP_SECRET=<losowy>
SERVER_URL=http://127.0.0.1:3000
FRONTEND_URL=http://127.0.0.1:3001
SIGN_IN_PREFILLED=false
IS_WORKSPACE_CREATION_LIMITED_TO_SERVER_ADMINS=false
```
```bash
cd packages/twenty-server
corepack yarn database:init:prod        # 16 s: setup-db + migracje (… Instance commands completed)
cp -r ../twenty-front/build dist/front  # front serwowany przez serwer (jak w Dockerfile, cel „twenty”)
nice -n 19 node dist/main &             # gotowy po 5 s; RSS ok. 1,17 GB
curl -s 127.0.0.1:3000/healthz          # {"status":"ok","info":{},"error":{},"details":{}}
curl -s 127.0.0.1:3000/client-config | jq -c '{signInPrefilled, authProviders}'
# {"signInPrefilled":false,"authProviders":{"google":false,"magicLink":false,"password":true,…}}
curl -s -X POST 127.0.0.1:3000/graphql -H 'content-type: application/json' -d '{"query":"{ __typename }"}'   # {"data":{"__typename":"Query"}}
curl -s -o /dev/null -w '%{http_code}\n' 127.0.0.1:3000/rest/companies     # 403 – REST wymaga klucza API
nice -n 19 node dist/queue-worker/queue-worker &    # … QueueWorkerModule dependencies initialized
```
Zrzut `playwright screenshot --wait-for-timeout 5000 http://127.0.0.1:3000/welcome twenty.png` (obejrzany):
ekran logowania **po polsku** – „Witaj w twojej przestrzeni roboczej”, „Kontynuuj z E-mailem”, „Polityka
prywatności • Warunki świadczenia usługi”. Klucz API do REST/GraphQL tworzy się w ustawieniach
przestrzeni roboczej po założeniu pierwszego konta (Ustawienia → API i webhooki).

Wnioski do wdrożenia u klienta: serwer (`dist/main`) i worker (`dist/queue-worker/queue-worker`) jako dwie
usługi, front w `dist/front`, PostgreSQL + Valkey/Redis, Caddy przed portem 3000 z TLS; `SERVER_URL`
i `FRONTEND_URL` – adres publiczny (przy froncie serwowanym przez serwer oba takie same). Pamięć: serwer
ok. 1,2 GB + worker ok. 0,5–1 GB + baza – planuj VPS z co najmniej 4 GB RAM.

## 5. Jakość, wydajność, limity

- **Inwentaryzacja/wyciąganie pojedynczych plików z archiwum** — poniżej 1 s każde, zero ryzyka dla
  dysku współdzielonego serwera — bezpieczne do rutynowego używania przy planowaniu wdrożenia.
- **Pełne rozpakowanie** — 41 180 plików, prawdopodobnie kilkaset MB–1 GB na dysku (niezmierzone w tej
  sesji, bo nie wykonane — zmierz przy realnym wdrożeniu przez `du -sh` po rozpakowaniu).
- **Budowa (`nx build`)** — wg dokumentacji programu (nieprzetestowana w TEJ sesji, ale to jest
  udokumentowana, świadoma decyzja poprzedniego autora, nie założenie): 5–20 min, 4–8 GB RAM per wydanie
  — na serwerze WSPÓŁDZIELONYM zawsze planuj to jako zadanie z przydzielonym oknem czasowym, informuj
  innych autorów/Operatora przed startem takiej budowy.
- **Aktualizacje** — `entrypoint.sh` (przepis 4) pokazuje, że proces aktualizacji (`command:prod upgrade`)
  jest WBUDOWANY i uruchamiany przy każdym starcie kontenera/procesu — to ułatwia utrzymanie (nie trzeba
  osobnego kroku „migracja” przy każdej aktualizacji wersji), ale oznacza też, że restart procesu
  produkcyjnego MOŻE wywołać migrację bazy — planuj restart w oknie serwisowym, nie w godzinach pracy
  klienta.

## 6. Pułapki i ich naprawa

- **`yarn install` bez `--mode=skip-build`** uruchamia skrypty budowania zależności natywnych – dłużej i z
  ryzykiem błędów kompilatora; budowę pakietów Twenty i tak wykonuje `nx build` (przepis 7).
- **Front bez tłumaczeń**: Dockerfile przed budową frontu uruchamia `nx run twenty-front:lingui:extract`
  i `lingui:compile`; w próbie z archiwum polskie teksty były już w źródłach (ekran logowania po polsku),
  ale po własnych zmianach w tekstach interfejsu wykonaj oba kroki przed `nx build twenty-front`.

1. **Próba budowy „na spróbowanie” bez celu wdrożeniowego** — kosztowna (czas, RAM) na współdzielonym
   serwerze bez korzyści — użyj przepisów 1–5 (odczyt z archiwum) do planowania/oceny, zamiast budować.
2. **`SIGN_IN_PREFILLED=true` pozostawione w produkcji** — to ustawienie deweloperskie z
   `.env.example`; dla klienta końcowego ZAWSZE wyłącz i wymuszaj prawdziwe logowanie.
3. **Brak integracji telefonii/WhatsApp z pudełka** — sprawdź wymagania klienta PRZED obiecaniem takiej
   funkcji; bazowe wydanie Twenty jej nie ma (patrz sekcja 1) — może wymagać własnej integracji przez
   `packages/twenty-apps` albo webhook do zewnętrznego systemu telefonii.
4. **Katalog `.claude/` wewnątrz archiwum** (obecny w spisie plików, sprawdzone `tar -tzf`) — to
   pozostałość repozytorium źródłowego projektu (skille/ustawienia developerskie oryginalnego projektu
   Twenty na GitHub), nie ma znaczenia dla wdrożenia — można go pominąć/usunąć po rozpakowaniu, jeśli
   rozpakowujesz do repozytorium projektu klienta (żeby nie mieszać konfiguracji narzędziowej dwóch
   różnych projektów).

## 7. Łączenie z innymi programami serwera

- **`psql`/PostgreSQL 18** — baza wymagana przez `PG_DATABASE_URL`; utwórz dedykowaną bazę/użytkownika
  per projekt klienta (`createdb`/`createuser`), nie współdzielony klaster bez izolacji.
- **`valkey-server`** — pod `REDIS_URL` (kompatybilny z Redis, jak w innych skillach tego serwera).
- **`node24` (Node 24, NIE domyślny `node` 26)/`corepack`(yarn)** — budowa (`nx build`), gdy realnie potrzebna.
- **`caddy`/`frankenphp`** — odwrotne proxy przed frontendem statycznym (`twenty-front` po budowie) i
  backendem (`twenty-server`, port 3000) z automatycznym HTTPS.
- **`systemctl`** — trzy jednostki produkcyjne (server, worker, front-static) — sekwencja startowa
  `entrypoint.sh` (przepis 4) jako podstawa `ExecStartPre` jednostki `server`.
- **`bench`** — alternatywny stos CRM (Frappe) dla klientów potrzebujących szerszego ekosystemu ERP/HR;
  porównaj oba skille przy wyborze technologii dla konkretnego projektu.

## Checklista

- [ ] Node 24 z `/danaco-nexus/danaco-programs/kod/node24/program/bin` na początku `PATH`, `corepack yarn` (nie npm),
      `COREPACK_HOME` i `YARN_CACHE_FOLDER` w pamięci podręcznej konta (nie w `~`).
- [ ] Miejsce na dysku: źródła 0,4 GB + `node_modules` 4,4 GB + pamięć yarn 3,0 GB + buildy ok. 0,1 GB.
- [ ] PostgreSQL i Valkey/Redis tylko na 127.0.0.1, własne porty; `.env` z losowym `APP_SECRET`,
      `SIGN_IN_PREFILLED=false`, plik 600.
- [ ] `database:init:prod` przed pierwszym startem; przy aktualizacji wersji – `database:migrate:prod`.
- [ ] Serwer + worker uruchomione, `healthz` = ok, zrzut ekranu logowania obejrzany.
- [ ] Po próbie: zatrzymane procesy (`node dist/main`, worker, `pg_ctl stop`, `valkey`), katalog próbny
      usunięty, pamięć yarn usunięta, jeśli nie będzie kolejnych wdrożeń.

## Ścieżka nauki

1. Przepisy 1–5 – rozpoznanie archiwum bez rozpakowania (konfiguracja, compose, skrypty).
2. Przepis 6 i sekcja 2 – rozpakowanie i wymagania (Node 24, yarn 4).
3. Przepis 7 – pełne wdrożenie lokalne: budowa, baza, serwer, front, worker.
4. Sekcje 5–7 – jakość, pułapki, integracja (Caddy, kopie bazy, aktualizacje).

Zasada: najpierw pełny przebieg lokalnie (jak w przepisie 7), potem ten sam zestaw poleceń na serwerze
klienta – bez improwizacji przy produkcji.

## 8. Licencja

Twenty CRM — licencja **AGPL-3.0**. To licencja typu copyleft z klauzulą sieciową: jeśli zmodyfikowana
wersja Twenty jest udostępniana użytkownikom przez sieć (np. jako usługa SaaS dla wielu klientów), kod
źródłowy modyfikacji musi być również udostępniony na tej samej licencji. Dla wdrożenia jednoklienckiego
(instancja dedykowana jednemu klientowi, bez dalszej redystrybucji jako produkt) to zwykle nie stanowi
praktycznego problemu, ale warto to zaznaczyć klientowi PRZED wyborem tej platformy, szczególnie jeśli
planuje własne, zamknięte modyfikacje kodu Twenty oferowane dalej jako usługa.
