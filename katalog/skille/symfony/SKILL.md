---
name: symfony
description: "Zakłada i obsługuje projekty Symfony 8 narzędziem Symfony CLI 5.20: symfony new --webapp bez pytań, check:requirements, check:security (podatności zależności z composer.lock, formaty JSON i JUnit do CI), lokalny serwer deweloperski server:start, nakładki symfony console, php i composer; uczy encji Doctrine z migracjami, testów funkcjonalnych, przygotowania produkcji i serwowania przez FrankenPHP w trybie worker. Używaj zawsze, gdy zadanie brzmi: nowy projekt Symfony, podatności zależności PHP, wdrożenie albo przyspieszenie aplikacji Symfony, także gdy użytkownik nie wymienia Symfony CLI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom; new i check:security wymagają sieci"
metadata:
  danaco-id: danaco-id-1112
  program: symfony
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "5.20.0"
---

# symfony — Symfony CLI i projekt Symfony

`symfony` to narzędzie w Go, nie framework: zakłada projekty (`new` = `composer create-project`
z Flex), sprawdza środowisko i podatności zależności, uruchamia lokalny serwer deweloperski i dobiera
PHP dla `symfony console`, `symfony php`, `symfony composer`. Framework (Symfony 8.1) instaluje się
w projekcie przez Composer; PHP to `php` 8.5 z pakietów, Composer 2.9 z cache w
`/danaco-nexus/danaco-cache`. Stan CLI (logi serwera, cache bazy podatności) leży w
`~/.config/symfony-cli`.

## Kiedy symfony, a kiedy inny program

- **symfony** — nowy projekt Symfony, kontrola podatności `composer.lock`, serwer deweloperski
  z profilerem.
- **frankenphp** — serwowanie produkcyjne i tryb worker (Symfony Runtime wykrywa go sam).
- **laravel** — projekt Laravel; **composer** — same zależności (`composer audit`).

## Zasady pracy

1. **Wersja `stable` albo `lts`, nigdy stara gałąź.** `symfony new --version=7.2` kończy się
   `[OK] Your project is now ready` i kodem 0, ale bez `bin/console`, `.env` i `src/` — Composer 2.9
   (`audit.block-insecure`) odmawia wydań z doradztwami bezpieczeństwa. Po `new` zawsze
   `test -f bin/console`.
2. **W automatyzacji `--no-interaction --no-git`** (bez `--no-git` potrzebny skonfigurowany
   `git user.name`).
3. **Domyślne `DATABASE_URL` wskazuje PostgreSQL `app:!ChangeMe!@127.0.0.1:5432`** — nadpisz
   w `.env.local`; sekrety poza repozytorium (`.env.local`, `secrets:set`), w produkcji
   `composer dump-env prod`.
4. **`check:security` w CI** — kod różny od 0 przy podatnościach, `--format=junit|json`, bez sieci
   `--update-cache` wcześniej i `--local`.
5. **Kod 404 nie mówi o awarii.** Strona powitalna nowego projektu w trybie dev ma status 404
   („Welcome to Symfony!”); sprawdzaj treść odpowiedzi i `server:status`.
6. **`server:start -d` przeżywa powłokę** — zawsze `server:stop`; tylko do pracy lokalnej
   (`--no-tls --listen-ip=127.0.0.1 --port=N`). Produkcja: FrankenPHP za głównym Caddy.
7. **Pieniądze nie w SQLite `DECIMAL`** — SQLite nie trzyma skali (`1299.00` wraca jako `1299`);
   PostgreSQL albo grosze w `int`.

## Przepisy

Wersja CLI i wymagania środowiska PHP:

```bash przepis
symfony version --no-ansi | grep -o 'Symfony CLI version [0-9.]*'
symfony check:requirements --no-ansi | grep -o '\[OK\]'
php --version | head -1 | grep -o 'PHP 8\.5'
# oczekiwane: Symfony CLI version 5.20.0
# oczekiwane: [OK]
# oczekiwane: PHP 8.5
```

Nowy projekt `--webapp` bez pytań: kontrola kompletności, kontenera i podatności zależności:

```bash przepis
# limit: 400
timeout 300 nice -n 10 symfony new demo --version=stable --no-git --webapp --no-interaction > new.log 2>&1
cd demo && test -f bin/console && echo "bin/console jest"
php bin/console --version | grep -o 'Symfony v8\.[0-9]*'
php bin/console lint:container > /dev/null && echo "kontener poprawny"
timeout 120 symfony check:security --no-ansi | grep -o 'No packages have known vulnerabilities'
# oczekiwane: bin/console jest
# oczekiwane: Symfony v8.1
# oczekiwane: kontener poprawny
# oczekiwane: No packages have known vulnerabilities
```

Serwer deweloperski w tle i serwowanie przez FrankenPHP: strona powitalna ze statusem 404:

```bash przepis
# limit: 400
timeout 300 nice -n 10 symfony new demo --version=stable --no-git --webapp --no-interaction > new.log 2>&1 && cd demo
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
# opcja-spoza-pomocy: --no-tls — symfony server:start --help
# opcja-spoza-pomocy: --port — symfony server:start --help
# opcja-spoza-pomocy: --listen-ip — symfony server:start --help
symfony server:start --no-tls --port="$P" --listen-ip=127.0.0.1 -d > start.log 2>&1
curl -s "http://127.0.0.1:$P/" | grep -o '<title>Welcome to Symfony!'
symfony server:stop --no-ansi > /dev/null 2>&1; symfony server:status --no-ansi | grep -o 'Not Running'
frankenphp php-server --listen "127.0.0.1:$P" --root public > fr.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT; sleep 2
curl -s -o /dev/null -w 'frankenphp %{http_code}\n' "http://127.0.0.1:$P/"
# oczekiwane: <title>Welcome to Symfony!
# oczekiwane: Not Running
# oczekiwane: frankenphp 404
```

## Polecenia

| Polecenie | Działanie |
|---|---|
| `new NAZWA --version=stable\|lts --webapp --no-git --no-interaction` | projekt z Doctrine, Twig, formularzami, security, makerem, PHPUnit |
| `check:requirements` | wymagania PHP i `php.ini` |
| `check:security [--format=json\|junit\|markdown\|yaml] [--no-dev] [--local] [--update-cache]` | podatności z `composer.lock` |
| `server:start --no-tls --port=N --listen-ip=127.0.0.1 -d`, `server:status`, `server:log`, `server:stop` | serwer deweloperski |
| `symfony console …`, `symfony php …`, `symfony composer …` | polecenia z PHP wybranym przez CLI |
| `local:php:list` | dostępne PHP; `.php-version` przypina wersję |

Encje Doctrine, migracje, testy funkcjonalne, produkcja i tryb worker z pomiarami:
`references/projekt-i-produkcja.md`.

## Weryfikacja wyniku

`test -f bin/console`, `php bin/console about`, `lint:container` z kodem 0, `doctrine:schema:validate`
„in sync”, `php bin/phpunit` przechodzi, `check:security` bez podatności, odpowiedź serwera
sprawdzona po treści, serwer deweloperski zatrzymany.

## Pliki paczki

- `references/projekt-i-produkcja.md` — czytaj, gdy budujesz encje i migracje Doctrine, piszesz
  testy funkcjonalne, przygotowujesz produkcję albo włączasz tryb worker FrankenPHP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `symfony` · danaco-id-1112 · plik `SKILL.md`
