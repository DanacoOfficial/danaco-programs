---
name: symfony
description: "Symfony CLI 5.20 (binarium Go) i praca z projektem Symfony 8.1 na serwerze Danaco: `symfony new --webapp` (9 s), `check:requirements`, `check:security` (baza podatności, formaty JSON/JUnit), lokalny serwer `server:start`, nakładki `symfony console/php/composer`. Uczy aplikacji Symfony zrobionej dobrze: encja Doctrine z ograniczeniami i walidacją, migracje i `doctrine:schema:validate`, `lint:container`, testy funkcjonalne PHPUnit (2 testy, 0,5 s), produkcja (`composer dump-env prod`, cache) i serwowanie przez FrankenPHP — tryb worker natywnie w `symfony/runtime` (1 536 → 21 431 żądań/s na tym samym endpoincie). Pułapki: stara gałąź `--version=7.2` daje niepełny projekt z kodem 0, SQLite gubi skalę `DECIMAL`. Sięgaj po ten skill przy „nowy projekt Symfony”, „podatności zależności PHP”, „wdrożenie Symfony”, „przyspiesz aplikację Symfony”. Serwer PHP i Laravel → `frankenphp`; gotowe aplikacje PHP → `aplikacje-referencyjne`."
license: Symfony CLI — AGPL-3.0; framework Symfony generowany w projekcie — MIT.
---

# symfony — Symfony CLI i projekt Symfony

## 1. Co to jest

`symfony` to **narzędzie** (Go), nie framework: zakłada projekty (`new` = `composer create-project`
+ Flex), sprawdza środowisko i podatności, uruchamia lokalny serwer deweloperski, dobiera PHP dla
`symfony console/php/composer`. Framework instaluje się w projekcie przez Composer.

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| `symfony version` | Symfony CLI 5.20.0 |
| PHP i Composer w PATH | `/danaco-nexus/danaco-programs/bin/php` (PHP 8.5.4, przenośny, z OPcache, pdo_pgsql/sqlite) i `/danaco-nexus/danaco-programs/bin/composer` (2.9.5); cache Composera w `/danaco-nexus/danaco-cache` |
| Stan CLI | `~/.config/symfony-cli` (logi serwera lokalnego, cache podatności) |
| Serwowanie produkcyjne | `frankenphp` (skill `frankenphp`), nie `symfony server:start` |

Kiedy NIE: uruchomienie gotowej aplikacji PHP (FrankenPHP); same zależności (`composer`);
Laravel (`laravel` w skillu `frankenphp`).

## 2. Zasady dobrego projektu Symfony

1. Wersja `stable` albo `lts` — nie stare gałęzie bez wsparcia (rozdz. 4.1).
2. Encje z ograniczeniami w bazie (`UniqueConstraint`, typy, długości) **i** walidacją
   (`Assert\…`) — formularz pokaże błąd, baza go nie przepuści.
3. Każda zmiana encji → `doctrine:migrations:diff` + przejrzana migracja w repozytorium;
   `doctrine:schema:validate` → „in sync”.
4. `lint:container` i testy (`bin/phpunit`) po każdej zmianie; `check:security` w CI.
5. Sekrety poza repozytorium: `.env.local`/zmienne środowiska albo `secrets:set` (vault Symfony);
   w produkcji `composer dump-env prod`.
6. Pieniądze: `DECIMAL` na PostgreSQL albo liczby całkowite w groszach (SQLite nie ma typu dziesiętnego).
7. Produkcja za Caddy na FrankenPHP; tryb worker po sprawdzeniu, że kod nie trzyma stanu żądania
   w serwisach (skill `frankenphp`, przepis 4).

## 3. Przepis główny: od `new` do produkcji (sprawdzone 02.10.2026)

### 3.1 Projekt

```bash
nice -n 19 symfony new demo --version=stable --no-git --webapp --no-interaction     # 9,1 s, 94 MB
cd demo && php bin/console --version      # Symfony v8.1.8 (env: dev, debug: true)
symfony check:requirements                # [OK] Your system is ready to run Symfony projects
```

`--webapp` dokłada Doctrine, Twig, formularze, security, maker (`make:entity`, `make:crud`,
`make:controller`), Messenger, PHPUnit. Domyślne `DATABASE_URL` wskazuje PostgreSQL
`app:!ChangeMe!@127.0.0.1:5432` — nadpisz w `.env.local` (próba: SQLite
`sqlite:///%kernel.project_dir%/var/data.db`; produkcja: PostgreSQL z hasłem z sekretów).

### 3.2 Encja, migracja, kontroler

```php
#[ORM\Entity(repositoryClass: ProduktRepository::class)]
#[ORM\UniqueConstraint(name: 'uniq_produkt_nazwa', columns: ['nazwa'])]
class Produkt
{
    #[ORM\Id, ORM\GeneratedValue, ORM\Column] private ?int $id = null;
    #[ORM\Column(length: 200)] #[Assert\NotBlank, Assert\Length(max: 200)] private string $nazwa = '';
    #[ORM\Column(type: Types::DECIMAL, precision: 10, scale: 2)] #[Assert\PositiveOrZero] private string $cena = '0.00';
    // gettery/settery
}
// kontroler: #[Route('/produkty', name: 'produkty', methods: ['GET'])] → $this->json(...)
```

```bash
php bin/console doctrine:migrations:diff -n && php bin/console doctrine:migrations:migrate -n
php bin/console doctrine:schema:validate          # [OK] The database schema is in sync with the mapping files.
php bin/console lint:container; echo $?           # 0
php bin/console debug:router | grep produkty      # produkty  GET  /produkty
```

`make:entity`, `make:crud` generują to samo interaktywnie (w automatyzacji pisz klasy wprost albo
podawaj odpowiedzi przez stdin). Doctrine trzyma `DECIMAL` jako `string` — nie konwertuj na `float`.

### 3.3 Testy

```php
final class ProduktTest extends WebTestCase
{
    public function testListaProduktow(): void
    {
        $client = static::createClient();
        $em = static::getContainer()->get(EntityManagerInterface::class);
        $t = new SchemaTool($em); $meta = $em->getMetadataFactory()->getAllMetadata();
        $t->dropSchema($meta); $t->createSchema($meta);
        $em->persist((new Produkt())->setNazwa('Aroma 3000')->setCena('1299.00')); $em->flush();
        $client->request('GET', '/produkty');
        self::assertResponseIsSuccessful();
        self::assertJsonStringEqualsJsonString('[{"nazwa":"Aroma 3000","cena":"1299.00"}]', $client->getResponse()->getContent());
    }
    public function testWalidacja(): void
    {
        self::bootKernel();
        $bledy = static::getContainer()->get(ValidatorInterface::class)->validate((new Produkt())->setNazwa('')->setCena('-5'));
        self::assertCount(2, $bledy);
    }
}
```

```bash
printf 'DATABASE_URL="sqlite:///%%kernel.project_dir%%/var/test.db"\n' > .env.test.local
php bin/phpunit          # OK (2 tests, 5 assertions), 0,5 s
```

**Pułapka sprawdzona — SQLite i `DECIMAL`:** przez ORM test zwrócił `"1299.00"`, ale rekord
wstawiony surowym SQL (`INSERT … VALUES ('Aroma 3000','1299.00')`) wraca jako `"1299"` — SQLite
nie ma typu dziesiętnego i nie trzyma skali. Testy pieniędzy na PostgreSQL albo kwoty w groszach.

### 3.4 Podatności zależności

```bash
symfony check:security                       # [OK] No packages have known vulnerabilities. (0,4 s)
symfony check:security --format=junit > podatnosci.xml      # do CI; także json, markdown, yaml
symfony check:security --update-cache && symfony check:security --local     # drugi bez sieci
symfony check:security --no-dev --disable-exit-code         # raport bez przerywania potoku
```

Kod wyjścia ≠ 0 przy znalezionych podatnościach. Baza: FriendsOfPHP/security-advisories (pobierana
z GitHuba przez HTTPS; Composer i CLI honorują `HTTPS_PROXY`). Komplementarnie `composer audit`.

### 3.5 Produkcja i FrankenPHP (klasyczny vs worker)

```bash
composer dump-env prod                        # .env.local.php — szybsze ładowanie konfiguracji
APP_ENV=prod APP_DEBUG=0 php bin/console cache:clear
frankenphp php-server --listen 127.0.0.1:18160 --root public                          # klasyczny
frankenphp php-server --listen 127.0.0.1:18161 --root public --worker public/index.php,4   # worker
```

| `/produkty` (Doctrine, SQLite), k6 8×6 s | Średni czas | p95 | Żądania/s |
|---|---|---|---|
| klasyczny | 5,15 ms | 12,15 ms | 1 536 |
| worker ×4 | 0,36 ms | 0,53 ms | 21 431 (0 błędów) |

`symfony/runtime` w Symfony 8 sam wykrywa FrankenPHP (`FRANKENPHP_WORKER`) i używa
`FrankenPhpWorkerRunner` — **bez dodatkowego pakietu**. Restart pracownika po
`worker_loop_max` żądaniach (domyślnie 500, zmienna `FRANKENPHP_LOOP_MAX`);
`FRANKENPHP_RESET_KERNEL` klonuje jądro po każdym żądaniu (bezpieczniej dla serwisów ze stanem,
wolniej). Przed włączeniem: przejrzyj serwisy pod kątem stanu żądania (właściwości z danymi
użytkownika, cache w polach statycznych) i uruchom testy w trybie worker.

## 4. Pozostałe przepisy

### 4.1 Stara gałąź: `--version=7.2` — kod 0, projekt niepełny

`symfony new projekt --version=7.2 --no-git --no-interaction` kończy się `[OK] Your project is now
ready` i kodem 0, ale katalog ma tylko `composer.json`, `composer.lock`, `vendor/` — bez
`bin/console`, `.env`, `src/`. Composer 2.9 (`audit.block-insecure`) odmawia instalacji wydań
gałęzi z doradztwami bezpieczeństwa, więc przepisy Flex się nie wykonały (pełny powód:
`--debug`). Zawsze `test -f bin/console` po `new`. Świadome obejście (z decyzją klienta na piśmie):
`composer config audit.block-insecure false && composer update -n` — Composer wypisuje wtedy
`Found 10 security vulnerability advisories affecting 5 packages`. Lepsza droga: `--version=lts`.

### 4.2 Lokalny serwer deweloperski

```bash
symfony server:start --no-tls --port=18162 --listen-ip=127.0.0.1 -d     # w tle; PHP CLI 8.5.4 z PATH
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18162/produkty  # 200
symfony server:status && symfony server:stop
```

Tylko do pracy lokalnej (profiler, logi `symfony server:log`); `--no-tls` bez instalowania CA.
Zawsze `server:stop` po pracy — proces w tle przeżywa powłokę.

### 4.3 Diagnostyka projektu

```bash
php bin/console about                 # wersje, środowisko, ścieżki cache/logów
php bin/console lint:yaml config      # składnia konfiguracji
php bin/console debug:container --env-vars
php bin/console debug:config doctrine
symfony local:php:list                # dostępne PHP; `.php-version` przypina wersję w projekcie
```

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `new` brak `bin/console`, kod 0 | stara gałąź blokowana przez audyt Composera | `--version=stable/lts`; `test -f bin/console` |
| błąd połączenia z bazą przy `doctrine:*` | domyślne `DATABASE_URL` (PostgreSQL :5432, `!ChangeMe!`) | `.env.local` z właściwym adresem |
| `schema:validate` — not in sync | brak migracji po zmianie encji | `migrations:diff` + `migrate` |
| kwoty bez groszy | SQLite i `DECIMAL` | PostgreSQL albo grosze w `int` |
| dane jednego użytkownika u drugiego (worker) | stan w serwisach | `FRANKENPHP_RESET_KERNEL=1` albo poprawka serwisu; tryb klasyczny |
| `check:security` bez sieci pada | brak cache | `--update-cache` wcześniej, potem `--local` |
| interaktywne pytania `make:*` w skrypcie | maker pyta o pola | pisz klasy wprost |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `frankenphp` | serwowanie produkcyjne, tryb worker, Caddyfile |
| `php`, `composer` | narzędzia projektu (`composer audit`, `check-platform-reqs`) |
| PostgreSQL (`initdb`, `pg_ctl`) | baza produkcyjna i testowa |
| `k6` | pomiar przed/po zmianie trybu |
| `playwright-mcp`, `vnu` | test interfejsu Twig, poprawność HTML |

## 7. Licencja

Symfony CLI — **AGPL-3.0** (narzędzie; nie trafia do aplikacji klienta). Framework Symfony
i komponenty w projekcie — MIT. Pakiety projektu — licencje własne (`composer licenses`).
