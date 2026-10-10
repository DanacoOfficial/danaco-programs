---
name: laravel
description: "Zakłada nowe projekty Laravel 13 instalatorem Laravel 5.32 (laravel new): baza SQLite, MySQL, MariaDB albo PostgreSQL, zestaw startowy React, Vue, Svelte albo Livewire, PHPUnit albo Pest, bez pytań w automatyzacji; uczy pierwszych kroków po instalacji (artisan, testy, tryb produkcyjny), serwowania przez FrankenPHP i trybu worker przez Octane. Używaj zawsze, gdy zadanie brzmi: nowy projekt Laravel, panel albo API na Laravelu, zestaw startowy z logowaniem, Laravel Octane, przyspiesz aplikację Laravel, także gdy użytkownik nie wymienia instalatora."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom; laravel new wymaga sieci (Packagist, npm)"
metadata:
  danaco-id: danaco-id-1089
  program: laravel
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "5.32.0"
---

# laravel — nowe projekty Laravel

`laravel` to instalator Laravel 5.32.0 (`web/laravel-installer`, uruchamiany przez `php` 8.5
z pakietów, z Node z `kod/node` w PATH). `laravel new` pobiera szkielet przez Composer (cache
w `/danaco-nexus/danaco-cache`), ustawia bazę, testy i opcjonalnie zestaw startowy z frontendem.
Projekt dostaje Laravel Framework 13.

Instalator tylko zakłada projekt; dalsza praca idzie przez `php artisan` (migracje, generowanie
klas, testy, pamięć podręczna konfiguracji) i `composer` (zależności). Gotową aplikację serwuje
FrankenPHP — w trybie klasycznym albo, po świadomej decyzji, w trybie worker przez Octane. Każdą
zmianę kończy przejście testów i sprawdzenie odpowiedzi serwera, a nie samo powodzenie instalacji.

## Kiedy laravel, a kiedy inny program

- **laravel** — nowy projekt Laravel: aplikacja, panel, API, zestaw startowy z logowaniem.
- **frankenphp** — serwowanie gotowego projektu i tryb worker (serwer Octane).
- **symfony** — projekt Symfony; **rails** — Ruby on Rails; **python-web**, **django-admin** — Django.
- **composer** — zależności istniejącego projektu (`composer create-project` bez instalatora).

## Zasady pracy

1. **W automatyzacji zawsze `-n`** i jawne wybory: `--database`, `--phpunit` albo `--pest`,
   `--no-node` albo menedżer npm, `--no-boost` albo `--boost`, zestaw startowy albo
   `--no-authentication`. Bez `-n` instalator zadaje pytania i w skrypcie wisi.
2. **`--no-node` skraca instalację** do ok. 20 s (bez budowy frontendu); zestaw startowy
   (`--react`, `--vue`, `--svelte`, `--livewire`) buduje frontend przez npm — dłużej i z siecią.
3. **W środowisku agenta artisan i instalator piszą JSON.** Przy zmiennych `AI_AGENT`, `CLAUDECODE`
   `php artisan test` zwraca `{"tool":"phpunit","result":"passed",…}`, a `laravel new` —
   `{"success":true,…}`; pełny raport tekstowy daje `env -u AI_AGENT -u CLAUDECODE …`.
4. **Nowy projekt jest w trybie deweloperskim** (`APP_ENV=local`, `APP_DEBUG=true`) i zawiera
   `AGENTS.md` i `CLAUDE.md` od Laravela — przed pokazaniem klientowi ustaw `.env` produkcyjne
   (`php artisan optimize`) i przejrzyj te pliki.
5. **Serwuj przez FrankenPHP z `public/` jako korzeniem**, nie `php artisan serve` w produkcji.
6. **Octane (tryb worker) dopiero po przeglądzie stanu statycznego** — singletony i zmienne
   statyczne przeżywają żądanie; `--max-requests` ogranicza wycieki pamięci. Zysk z pomiaru
   02.10.2026 (`/up`, k6): 3 497 → 8 797 żądań/s.

## Przepisy

Wersja instalatora i dostępne bazy:

```bash przepis
laravel --version
laravel new --help | grep -o 'Possible values are: [a-z, ]*'
# oczekiwane: Laravel Installer 5.32.0
# oczekiwane: Possible values are: mysql, mariadb, pgsql, sqlite, sqlsrv
```

Nowy projekt bez pytań (SQLite, PHPUnit, bez frontendu), testy i serwowanie przez FrankenPHP:

```bash przepis
# limit: 400
timeout 300 nice -n 10 laravel new demo -n --database=sqlite --phpunit --no-node --no-boost --no-authentication > new.log 2>&1
cd demo && php artisan --version | grep -o 'Laravel Framework 13'
env -u AI_AGENT -u CLAUDECODE php artisan test 2>&1 | grep -o '2 passed'
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
frankenphp php-server --listen "127.0.0.1:$P" --root public > serwer.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT; sleep 2
curl -s -o /dev/null -w '/up %{http_code}\n' "http://127.0.0.1:$P/up"
curl -s -o /dev/null -w '/nie-ma %{http_code}\n' "http://127.0.0.1:$P/nie-ma"
# oczekiwane: Laravel Framework 13
# oczekiwane: 2 passed
# oczekiwane: /up 200
# oczekiwane: /nie-ma 404
```

Octane na FrankenPHP: instalacja pakietu, start z workerami, zatrzymanie:

```bash przepis
# limit: 500
timeout 300 nice -n 10 laravel new demo -n --database=sqlite --phpunit --no-node --no-boost --no-authentication > new.log 2>&1 && cd demo
timeout 120 composer require laravel/octane -n > octane.log 2>&1
php artisan octane:install --server=frankenphp -n > /dev/null 2>&1; grep OCTANE_SERVER .env
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
php artisan octane:start --server=frankenphp --host=127.0.0.1 --port="$P" --workers=2 --max-requests=500 > start.log 2>&1 &
sleep 10; curl -s -o /dev/null -w 'octane /up %{http_code}\n' "http://127.0.0.1:$P/up"
php artisan octane:stop --server=frankenphp | grep -o 'Stopping server'
# oczekiwane: OCTANE_SERVER=frankenphp
# oczekiwane: octane /up 200
# oczekiwane: Stopping server
```

## Opcje `laravel new`

| Opcja | Działanie |
|---|---|
| `-n` | bez pytań (wymaga jawnych wyborów) |
| `--database=sqlite\|mysql\|mariadb\|pgsql\|sqlsrv` | sterownik bazy w `.env` |
| `--react`, `--vue`, `--svelte`, `--livewire` | zestaw startowy z logowaniem i frontendem |
| `--no-authentication` | bez szkieletu logowania |
| `--phpunit`, `--pest` | framework testów |
| `--no-node`, `--npm`, `--pnpm`, `--bun`, `--yarn` | budowa frontendu |
| `--boost`, `--no-boost` | pakiet Laravel Boost dla asystentów AI |
| `--git`, `--branch=main` | repozytorium git |
| `-f` | instalacja do istniejącego katalogu |

## Jak wybrać zestaw startowy

- **Bez zestawu (`--no-authentication`)** — API, usługa w tle, zaplecze dla aplikacji mobilnej;
  najmniej zależności, najszybsza instalacja.
- **Livewire** — panel administracyjny i formularze pisane w PHP i Blade, bez osobnego frontendu;
  dobry wybór, gdy zespół zna PHP lepiej niż JavaScript.
- **React, Vue, Svelte** (Inertia) — interfejs jak w aplikacji jednostronicowej, z komponentami
  frontendu i budową przez Vite; wybieraj, gdy projekt ma bogaty interfejs albo korzysta
  z komponentów shadcn.
- **WorkOS (`--workos`)** — logowanie przez zewnętrzną usługę tożsamości; wymaga konta i kluczy.

Zestaw startowy daje gotowe logowanie, rejestrację, reset hasła i ustawienia profilu — sprawdź
ich teksty i tłumaczenia przed oddaniem klientowi, bo domyślnie są po angielsku.

## Po instalacji

- Baza: `php artisan migrate` (SQLite w `database/database.sqlite` powstaje od razu).
- Produkcja: `.env` z `APP_ENV=production`, `APP_DEBUG=false`, `php artisan key:generate` przy
  nowym środowisku, `php artisan optimize`.
- Za głównym Caddy: `trustProxies` w `bootstrap/app.php`, żeby `https` i IP klienta były prawdziwe.

## Weryfikacja wyniku

`php artisan --version`, `php artisan test` przechodzi, `/up` zwraca 200 na serwerze FrankenPHP,
`.env` w trybie zgodnym z przeznaczeniem, przy Octane testy uruchomione także w trybie worker.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `laravel` · danaco-id-1089 · plik `SKILL.md`
