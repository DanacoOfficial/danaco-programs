---
name: frankenphp
description: "FrankenPHP 1.12.7 (PHP 8.5.10 ZTS w Caddy 2.11) — serwer aplikacji PHP w jednym pliku: `php-server` (tryb klasyczny i tryb worker), `run` z Caddyfile, `php-cli`; oraz instalator `laravel` 5.32 (`laravel new`). Uczy wyboru między `frankenphp php-cli` a `php` (PHP 8.5.4 z pakietów), trybu worker z pomiarem (386 → 41 379 żądań/s przy 20 ms rozruchu) i jego pułapki stanu między żądaniami, Laravela na FrankenPHP i przez Octane (3 497 → 8 797 żądań/s), konfiguracji wątków i wdrożenia za Caddy. Sięgaj po ten skill przy „postaw aplikację PHP/Laravel/Symfony/WordPress”, „serwer PHP do testu”, „nowy projekt Laravel”, „PHP za wolne”, „tryb worker/Octane”. Gotowe aplikacje PHP do skopiowania → `aplikacje-referencyjne`; Symfony CLI → `symfony`."
license: FrankenPHP i Caddy — MIT; PHP — PHP License; instalator Laravel — MIT.
---

# frankenphp — serwer aplikacji PHP i Laravel

## 1. Do czego służy i co wybrać

FrankenPHP to Caddy (HTTP/1–3, TLS, kompresja) z wbudowanym interpreterem PHP. Jeden proces zamiast
nginx + php-fpm, a do tego **tryb worker**: aplikacja ładuje się raz i obsługuje wiele żądań bez
ponownego rozruchu frameworka.

PHP na serwerze (sprawdzone 02.10.2026):

| Polecenie | PHP | Cechy | Do czego |
|---|---|---|---|
| `frankenphp php-cli plik.php` | 8.5.10 ZTS | OPcache, `parallel`, `redis`, `pgsql`, `pdo_pgsql/mysql/sqlite`, `intl`, `imagick`, `gd`, `apcu`, `memcached`, `amqp`, `xlswriter`, `yaml`, `zstd`… | skrypty uruchamiane tym samym PHP co serwer |
| `php` (`/danaco-nexus/danaco-programs/bin/php`) | 8.5.4 NTS (pakiety Ubuntu, przenośnie w `/danaco-nexus/danaco-programs/kod/php`) | OPcache, `pcov` (pokrycie testów), `FFI`, `redis`, `pgsql`, `intl`, `imagick` | `composer`, `artisan`, `phpunit`, narzędzia CLI |
| `composer` | Composer 2.9.5 | cache w `/danaco-nexus/danaco-cache` (`COMPOSER_CACHE_DIR`) | zależności |
| `laravel` | Laravel Installer 5.32.0 (na `php`) | `laravel new` | nowe projekty Laravel |

Zasada: **narzędzia deweloperskie przez `php`/`composer`, serwowanie przez `frankenphp`**. Różnice
rozszerzeń sprawdź przed wdrożeniem (przepis 1) — kod działający w `php` może trafić na brak
rozszerzenia w serwerze i odwrotnie.

Kiedy NIE: statyczna strona bez PHP (`caddy file-server`); publiczny serwer całej domeny — tę rolę
ma usługa `danaco-caddy`, FrankenPHP stoi za nią na 127.0.0.1; aplikacja wymagająca rozszerzenia,
którego nie ma żadne z dwóch PHP — nie dograsz go bez przebudowy.

## 2. Kryteria dobrego wdrożenia PHP

1. Serwer słucha na `127.0.0.1:PORT`, TLS i domenę obsługuje główny Caddy (`reverse_proxy`).
2. OPcache włączony (w `php-server` jest: `opcache_get_status()['opcache_enabled'] = true`).
3. Aplikacja w trybie produkcyjnym (`APP_ENV=production`, `APP_DEBUG=false`, cache konfiguracji
   i tras: `php artisan optimize`).
4. Liczba wątków ustawiona świadomie: domyślnie FrankenPHP startuje z `num_threads` = 2 × liczba
   CPU (na tym serwerze **64**) — na serwerze współdzielonym ogranicz w Caddyfile (przepis 6).
5. Tryb worker tylko dla aplikacji gotowych na stan trwały między żądaniami (przepis 4).
6. Panel administracyjny Caddy wyłączony (`admin off`) w każdej instancji projektu.
7. Po zmianie: `curl` z kodem HTTP, test aplikacji (`php artisan test`), pomiar `k6` przy zmianie trybu.

## 3. Uruchamianie

```
frankenphp version          # FrankenPHP v1.12.7 PHP 8.5.10 Caddy v2.11.4
frankenphp php-server --listen 127.0.0.1:PORT --root KATALOG [--worker plik.php[,N]] [--access-log] [--watch] [--no-compress]
frankenphp run --config Caddyfile --adapter caddyfile
frankenphp validate --config Caddyfile --adapter caddyfile     # „Valid configuration”
frankenphp php-cli skrypt.php [arg…]      # albo: frankenphp php-cli -r 'echo 1;'
```

Plik wykonywalny: `/danaco-nexus/danaco-programs/serwery/frankenphp/frankenphp`. Pułapki CLI: `php-cli -v`
traktuje `-v` jak nazwę pliku (`Failed to open stream`); `-r 'kod'` działa. Brak pliku lub błąd
krytyczny → kod wyjścia **255**. Bez `--listen` serwer próbuje portów 80/443 — zawsze podawaj port
z przydzielonego zakresu i zatrzymuj proces po teście (PID z `ss -ltnp | grep :PORT`).

## 4. Przepisy (sprawdzone 02.10.2026, porty 18040–18046)

### Przepis 1. Jakie PHP i jakie rozszerzenia

```bash
echo '<?php echo implode(",", get_loaded_extensions()), "\n", PHP_VERSION, " zts:", (int)PHP_ZTS, "\n";' > ext.php
frankenphp php-cli ext.php      # …,Zend OPcache,parallel,pdo_pgsql,…  8.5.10 zts:1
php ext.php                     # …,Zend OPcache,pcov,FFI,pdo_pgsql,…  8.5.4 zts:0
```

Porównaj z wymaganiami aplikacji (`composer.json` → `require: ext-*`; `composer check-platform-reqs`).

### Przepis 2. Serwer klasyczny

```bash
mkdir -p www && echo '<?php $s = opcache_get_status(false); echo json_encode(["php"=>PHP_VERSION, "opcache"=>$s["opcache_enabled"]]);' > www/index.php
frankenphp php-server --listen 127.0.0.1:18040 --root www &
curl -s http://127.0.0.1:18040/          # {"php":"8.5.10","opcache":true}
```

Każde żądanie wykonuje skrypt od początku (jak php-fpm), z OPcache. W logu startu:
`"num_threads":64` i ostrzeżenie `HTTP/2 skipped because it requires TLS` (normalne bez TLS).

### Przepis 3. Tryb worker — ile daje (pomiar `k6`, 8 użytkowników, 8 s)

```php
<?php // wkc/index.php — kod nad pętlą wykonuje się raz na proces
$t = microtime(true); $cfg = []; while (microtime(true) - $t < 0.02) { $cfg[] = md5((string)count($cfg)); }
$obsluz = function () use (&$cfg) { echo "ok ", count($cfg); };
while (frankenphp_handle_request($obsluz)) { gc_collect_cycles(); }
```

```bash
frankenphp php-server --listen 127.0.0.1:18043 --root wkc --worker wkc/index.php,4 &
URL=http://127.0.0.1:18043/ k6 run --quiet k6.js
```

| Tryb (ten sam „rozruch” 20 ms) | Średni czas | p95 | Żądania/s |
|---|---|---|---|
| klasyczny (`ciez/index.php`) | 20,63 ms | 21,31 ms | 386 |
| worker ×4 | 0,18 ms | 0,28 ms | 41 379 |

Zysk jest tym większy, im droższy rozruch (framework, kontener, konfiguracja). Dla prostego skryptu
bez rozruchu różnica jest mała.

### Przepis 4. Pułapka trybu worker: stan przechodzi między żądaniami

```php
$licznik = 0;
$obsluz = function () use (&$licznik) { $licznik++; echo json_encode(['zadanie' => $licznik, 'pid' => getmypid()]); };
while (frankenphp_handle_request($obsluz)) { gc_collect_cycles(); }
```

Cztery kolejne żądania: `{"zadanie":1,"pid":3254456}`, `{"zadanie":2,…}`, `{"zadanie":3,…}`,
`{"zadanie":4,…}` — ten sam proces, licznik rośnie. Wszystko, co trzymasz w zmiennych globalnych,
statycznych i singletonach (zalogowany użytkownik, koszyk, połączenie z bazą po błędzie, bufor
logów), **przeżywa żądanie** i może wyciec do następnego klienta. Zasady:
- stan żądania tylko wewnątrz funkcji obsługi; po żądaniu sprzątaj (`gc_collect_cycles()` w pętli);
- połączenia z bazą sprawdzaj/odnawiaj (zerwane połączenie zostaje zerwane w kolejnych żądaniach);
- ogranicz wyciek pamięci restartem po N żądaniach (Octane: `--max-requests=500`);
- zwykła aplikacja PHP (WordPress, stary kod) — **tryb klasyczny**; worker tylko z frameworkiem,
  który go wspiera (Laravel Octane, Symfony Runtime `runtime/frankenphp-symfony`).

### Przepis 5. Laravel: nowy projekt, test, serwowanie, Octane

```bash
laravel new demo -n --database=sqlite --phpunit --no-node --no-boost --no-authentication   # 3,2 s (cache Composera)
cd demo && php artisan --version          # Laravel Framework 13.34.0
php artisan test                          # 2 testy, passed, 49 ms
frankenphp php-server --listen 127.0.0.1:18044 --root public &
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18044/up     # 200 (/nie-ma → 404)
```

Tryb worker dla Laravela przez Octane:

```bash
composer require laravel/octane -n        # 1,9 s
php artisan octane:install --server=frankenphp -n        # dopisuje OCTANE_SERVER=frankenphp do .env
php artisan octane:start --server=frankenphp --host=127.0.0.1 --port=18045 --workers=4 --max-requests=500 &
php artisan octane:stop --server=frankenphp
```

Octane użył binarki `/danaco-nexus/danaco-programs/serwery/frankenphp/frankenphp` z PATH (nic nie pobierał).

| `/up` Laravela, k6 8×8 s | Średni czas | p95 | Żądania/s |
|---|---|---|---|
| `php-server` klasyczny | 2,26 ms | 2,91 ms | 3 497 |
| Octane, 4 workery | 0,88 ms | 1,54 ms | 8 797 |

Przed włączeniem Octane w projekcie klienta przejrzyj kod pod kątem stanu statycznego (przepis 4)
i uruchom testy na Octane. `laravel new` bez `--no-node` buduje frontend przez npm — dłużej.
Nowy projekt ma `APP_ENV=local`, `APP_DEBUG=true` — zmień przed pokazaniem komukolwiek.

### Przepis 6. Caddyfile: wątki, worker, kompresja

```
{
	admin off
	auto_https off
	frankenphp {
		num_threads 8
		worker {
			file ./wk/index.php
			num 2
		}
	}
}
http://127.0.0.1:18046 {
	root * wk
	encode zstd gzip
	php_server
}
```

```bash
frankenphp validate --config Caddyfile --adapter caddyfile     # Valid configuration
frankenphp run --config Caddyfile --adapter caddyfile &        # log: "num_threads":8
```

`admin off` — bez API konfiguracji na porcie lokalnym; `auto_https off` — bez prób certyfikatu dla
adresu lokalnego. `num_threads` ogranicza równoległość PHP (pamięć!); `worker.num` — liczba
procesów aplikacji w trybie worker. Caddyfile to właściwe miejsce na nagłówki bezpieczeństwa,
przepisywanie adresów i kilka aplikacji.

### Przepis 7. Wdrożenie za Caddy serwera

```
# fragment konfiguracji głównego Caddy (zmienia ją procedura wdrożeniowa, nie ten skill)
aplikacja.przyklad.pl {
	reverse_proxy 127.0.0.1:18080
}
```

FrankenPHP projektu jako jednostka systemd projektu z `--listen 127.0.0.1:PORT` i własnym
Caddyfile. Laravel za proxy: `trustProxies` w `bootstrap/app.php`, żeby `https` i IP klienta były
prawdziwe.

### Przepis 8. Diagnostyka

```bash
frankenphp php-server --listen 127.0.0.1:18040 --root www --access-log      # wpis JSON na żądanie
frankenphp php-server --listen 127.0.0.1:18040 --root www --watch           # przeładowanie przy zmianie .php/.env/.yaml
curl -s -H 'Accept-Encoding: zstd, br, gzip' -D - -o /dev/null http://127.0.0.1:18040/ | grep -i content-encoding
frankenphp build-info | head                                                 # moduły Go i flagi budowy
```

`--watch` tylko w pracy deweloperskiej. Błąd 500 — stos wywołań w wyjściu procesu (stderr).

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed opening required '-v'` | `php-cli` nie zna flag `php` (poza `-r`) | `frankenphp version` |
| `listen tcp :443: bind: permission denied` | brak `--listen` | `--listen 127.0.0.1:PORT` |
| dane jednego klienta widoczne u innego | stan w trybie worker | przepis 4; wyłącz worker |
| pamięć procesu rośnie z każdym żądaniem | wyciek w trybie worker | `gc_collect_cycles()`, `--max-requests` |
| `Call to undefined function …` tylko na serwerze | brak rozszerzenia w PHP serwera | przepis 1 |
| serwer zjada dużo pamięci | 64 wątki domyślnie | `num_threads` w Caddyfile |
| `HTTP/2 skipped because it requires TLS` | brak TLS lokalnie | ostrzeżenie, nie błąd |
| Laravel pokazuje stronę błędu ze stosem | `APP_DEBUG=true` | `.env` produkcyjne, `php artisan optimize` |

## 6. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `caddy` (`danaco-caddy`) | TLS i domena przed FrankenPHP |
| `php`, `composer`, `laravel`, `symfony` | budowa projektu, testy, zależności |
| `k6` | pomiar przepustowości przed/po zmianie trybu |
| PostgreSQL (`initdb`, `pg_ctl`) | baza aplikacji (klaster próbny jak w skillu `aplikacje-referencyjne`) |
| `vnu`, `playwright-mcp` | kontrola wygenerowanych stron |

## 7. Licencja

FrankenPHP i Caddy — MIT; interpreter PHP — PHP License; instalator Laravel i Laravel — MIT.
Aplikacje uruchamiane na FrankenPHP mają własne licencje (WordPress — GPL, InvoiceShelf — AGPL).
