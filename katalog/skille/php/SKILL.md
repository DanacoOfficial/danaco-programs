---
name: php
description: "Interpreter PHP 8.5.4 CLI z OPcache i rozszerzeniami (intl, gd, imagick, soap, redis, pgsql, mysqli, pdo_sqlite, sodium, zip, pcov; bez Xdebug): uruchamianie skryptów i zadań cron, lint składni php -l, jednolinijkowce php -r, wbudowany serwer deweloperski php -S, ustawienia na jedno wywołanie -d, JIT dla obliczeń. Używaj zawsze, gdy pada „uruchom skrypt PHP”, „php -l”, „sprawdź składnię PHP”, „Parse error”, „jakie rozszerzenia ma PHP”, „lokalny serwer PHP”, „polskie formatowanie liczb i dat w PHP”, „php bin/console”, „artisan”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/php); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0813
  program: php
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "8.5.4"
---

# php — PHP 8.5 CLI

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `php` → nakładka `bin/php` → `kod/php/program/usr/bin/php8.5` (pakiety Ubuntu 26.04, wersja przenośna) |
| wersja | PHP 8.5.4 (cli, NTS), Zend OPcache 8.5.4 |
| konfiguracja | nakładka ustawia `PHPRC` i `PHP_INI_SCAN_DIR` na `kod/php/program/etc/php/8.5/cli` |
| ustawienia CLI | `memory_limit=-1`, `max_execution_time=0`, `date.timezone=UTC`, `opcache.enable_cli=Off`, `opcache.jit=disable` |
| rozszerzenia | `bcmath`, `curl`, `gd`, `imagick`, `intl`, `mbstring`, `mysqli`, `pdo_mysql`, `pdo_pgsql`, `pdo_sqlite`, `pgsql`, `redis`, `soap`, `sodium`, `sqlite3`, `xsl`, `zip`, `igbinary`, `pcov`, `FFI`; **brak Xdebug** |
| aliasy | `php8.5`, `phar`, `phar.phar` (narzędzie archiwów `.phar`) |

Konfiguracji nie zmieniaj w plikach `.ini` (katalog programów jest tylko do odczytu) — ustawienie na
jedno wywołanie podawaj przez `-d klucz=wartość`.

## Przepisy

### Lint składni i kody wyjścia

```bash przepis
printf '<?php\nfunction suma( {\n' > zly.php
php -l zly.php || echo "kod $?"
printf '<?php\necho strtoupper("ok"), PHP_EOL;\n' > dobry.php
php -l dobry.php && php dobry.php
php -r 'throw new RuntimeException("brak pliku");' 2>/dev/null || echo "wyjątek: kod $?"
# oczekiwane: syntax error, unexpected token "{", expecting variable
# oczekiwane: kod 255
# oczekiwane: No syntax errors detected in dobry.php
# oczekiwane: OK
# oczekiwane: wyjątek: kod 255
```

`php -l` sprawdza tylko składnię: wywołanie nieistniejącej metody przejdzie bez uwag — błędy logiczne
wykrywa `phpstan`. Błąd składni i nieobsłużony wyjątek kończą się kodem 255, nie 1.

### Polskie formatowanie i sortowanie (intl)

```bash przepis
php -r '
$c = new Collator("pl_PL"); $a = ["Żaba", "Zebra", "Łódź", "Lis"]; $c->sort($a); echo implode(",", $a), PHP_EOL;
$d = new IntlDateFormatter("pl_PL", IntlDateFormatter::LONG, IntlDateFormatter::NONE, "Europe/Warsaw");
echo $d->format(new DateTimeImmutable("2026-10-10")), PHP_EOL;
$s = new NumberFormatter("pl_PL", NumberFormatter::SPELLOUT); echo $s->format(1234), PHP_EOL;'
# oczekiwane: Lis,Łódź,Zebra,Żaba
# oczekiwane: 10 października 2026
# oczekiwane: tysiąc dwieście trzydzieści cztery
```

`sort()` porządkuje po bajtach (Ł i Ż na końcu); polską kolejność daje `Collator`. Kwoty z
`NumberFormatter::CURRENCY` zawierają twardą spację (U+00A0) przed „zł” — porównując napisy, nie wpisuj
zwykłej spacji.

### Serwer deweloperski php -S

```bash przepis
mkdir www
echo '<?php header("Content-Type: application/json"); echo json_encode(["sciezka" => $_SERVER["REQUEST_URI"]]);' > www/index.php
php -S 127.0.0.1:28431 -t www > serwer.log 2>&1 &
PID=$!; sleep 1
php -r 'echo file_get_contents("http://127.0.0.1:28431/faktury?id=7"), PHP_EOL;'
kill $PID
# oczekiwane: {"sciezka":"\/faktury?id=7"}
```

Serwer jest jednowątkowy i tylko do prób; zawsze w tle, na porcie powyżej 20000, z `kill` po próbie.
Produkcja — `frankenphp` albo php-fpm za `caddy`.

### Ustawienia na jedno wywołanie i JIT

```bash przepis
php -d memory_limit=64M -r 'echo ini_get("memory_limit"), PHP_EOL;'
php -d opcache.enable_cli=1 -d opcache.jit=tracing -d opcache.jit_buffer_size=64M -r 'var_dump(opcache_get_status()["jit"]["on"]);'
php -d pcov.enabled=1 -r 'var_dump((bool) ini_get("pcov.enabled"));'
# oczekiwane: 64M
# oczekiwane: bool(true)
```

JIT działa tylko z `opcache.enable_cli=1` i niezerowym buforem. Zysk zależy od kodu: pętla
obliczeniowa w funkcji (Mandelbrot 300×300) przyspieszyła z 175 do 146 ms przy obciążonym serwerze,
kod czekający na bazę nie zyska nic. Pokrycie testów mierz `pcov`
(`php -d pcov.enabled=1 vendor/bin/phpunit --coverage-text`).

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `-l PLIK` | składnia bez wykonania (jeden plik na wywołanie; wiele: `find … -exec php -l {} \;`) |
| `-r KOD` | jednolinijkowiec bez `<?php` |
| `-S HOST:PORT -t KATALOG` | serwer deweloperski |
| `-d KLUCZ=WARTOŚĆ` | ustawienie `php.ini` na jedno wywołanie |
| `-m`, `-i`, `--ini`, `--re ROZSZERZENIE` | rozszerzenia, pełna konfiguracja, pliki ini, funkcje rozszerzenia |
| `-n` | bez plików ini — odcina też rozszerzenia ładowane z `conf.d` |

## Pułapki

- **Własne `PHP_INI_SCAN_DIR` zastępuje katalog rozszerzeń** — znikają intl, gd, pgsql. Dopisuj katalog
  po dwukropku: `PHP_INI_SCAN_DIR=$PHP_INI_SCAN_DIR:/moj/katalog` (nakładka zostawia wartość z
  zewnątrz bez zmian).
- **`memory_limit=-1` w CLI** — skrypt z wyciekiem zje pamięć serwera; długie importy uruchamiaj
  z `-d memory_limit=1G` i `nice -n 10`.
- **Strefa czasowa UTC** — daty dla użytkownika licz w `Europe/Warsaw` jawnie (`DateTimeZone`,
  `IntlDateFormatter`).
- **Brak Xdebug** — krokowe debugowanie niedostępne; śledź wartości `error_log()`, pokrycie `pcov`.
- **Kod 255** przy błędzie składni i wyjątku — skrypty CI sprawdzają „różne od 0”, nie „równe 1”.

## Kiedy nie php

- zależności i autoload — `composer`; analiza błędów typów — `phpstan`; modernizacja — `rector`;
- formatowanie stylu — `php-cs-fixer`; hosting produkcyjny — `frankenphp`, `caddy`;
- bazy danych aplikacji — `psql`, `mariadb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `php` · danaco-id-0813 · plik `SKILL.md`
