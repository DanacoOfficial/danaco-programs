---
name: php-fpm8-5
description: "PHP-FPM 8.5.4: menedżer procesów FastCGI uruchamiający pule PHP dla aplikacji (WordPress, Laravel, sklepy) za serwerem Caddy (php_fastcgi). Pula projektu z własnym plikiem konfiguracji, gniazdem unix, PID-em i dziennikami w katalogu projektu, z kontrolą składni (-t), stroną stanu i ping. Używaj zawsze, gdy aplikacja PHP ma działać za Caddy, trzeba ustawić limity procesów, pamięci i wysyłania plików dla projektu, sprawdzić konfigurację puli albo zdiagnozować błąd 502, Access denied lub File not found z FastCGI. Skrypt z wiersza poleceń uruchamia php, prostą aplikację bez osobnej puli frankenphp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0317
  program: php-fpm8.5
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "8.5.4"
---

# php-fpm8.5

PHP-FPM utrzymuje pulę procesów PHP i przyjmuje żądania FastCGI od serwera WWW. Systemowa usługa
`php8.5-fpm` jest wyłączona celowo: każdy projekt dostaje własną pulę z konfiguracją, gniazdem
i dziennikami w swoim katalogu, dzięki czemu limity i błędy jednego projektu nie dotykają innych.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `php-fpm8.5` → `/usr/sbin/php-fpm8.5` (pakiet systemowy `php8.5-fpm`) |
| wersja | `PHP 8.5.4 (fpm-fcgi)`, Zend OPcache włączony |
| usługa systemowa | `php8.5-fpm` wyłączona (`systemctl is-enabled` → `disabled`) |
| rozszerzenia | m.in. `bcmath`, `curl`, `gd`, `imagick`, `intl`, `mbstring`, `mysqli`, `pdo_mysql`, `pdo_pgsql`, `pdo_sqlite`, `redis`, `soap`, `sodium`, `xsl`, `pcov` (lista: `php-fpm8.5 -m`) |
| przed pulą | `caddy` z `php_fastcgi unix/…/fpm.sock` |

Kiedy co innego: skrypt i polecenia artisan/wp-cli — `php`; aplikacja PHP bez osobnej puli i
osobnego serwera WWW — `frankenphp`; zależności — `composer`.

## Przepisy

### Wersja i kontrola konfiguracji puli

```bash przepis
php-fpm8.5 -v | head -1 | cut -d' ' -f1-3
bash "$SKILL_DIR/scripts/pula.sh" test
grep -c "$PWD" fpm.conf
# oczekiwane: PHP 8.5.4 (fpm-fcgi)
# oczekiwane: test is successful
# oczekiwane: 5
```

`pula.sh` wstawia bieżący katalog do `assets/pula.conf` (PID, dzienniki, gniazdo) i sprawdza
składnię (`-t -y`). Bez `-y` program czyta konfigurację systemową z `/etc/php/8.5/fpm` i próbuje
pisać w `/run`.

### Pula za Caddy: strona PHP, ping i stan puli

```bash przepis
mkdir -p www xdg && echo '<?php echo "PHP ", PHP_VERSION, " ", PHP_SAPI, " opcache=", (int) ini_get("opcache.enable");' > www/index.php
bash "$SKILL_DIR/scripts/pula.sh" start
PORT=28790 KATALOG="$PWD" XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg" \
  caddy run --config "$SKILL_DIR/assets/Caddyfile" --adapter caddyfile > caddy.log 2>&1 &
C=$!
for i in $(seq 1 50); do curl -sf http://127.0.0.1:28790/fpm-ping > /dev/null && break; sleep 0.2; done
curl -s http://127.0.0.1:28790/index.php; echo; curl -s http://127.0.0.1:28790/fpm-ping; echo
curl -s "http://127.0.0.1:28790/fpm-status?json" | jq -r '"pula " + .pool + ", tryb " + .["process manager"]'
kill $C; wait $C 2>/dev/null || true
bash "$SKILL_DIR/scripts/pula.sh" stop
# oczekiwane: pula gotowa
# oczekiwane: PHP 8.5.4 fpm-fcgi opcache=1
# oczekiwane: pong
# oczekiwane: pula projekt, tryb ondemand
# oczekiwane: pula zatrzymana
```

Strony `ping.path` i `pm.status_path` obsługuje sam FPM, nie plik PHP — Caddy przekazuje je przez
`reverse_proxy … transport fastcgi` z `SCRIPT_NAME` i `SCRIPT_FILENAME` równymi ścieżce. Bez tego
FPM odpowiada `Access denied.` (blokada `security.limit_extensions`). W publicznej witrynie zamknij
te ścieżki przed światem albo ogranicz je do adresów zaufanych.

### Błąd PHP trafia do dziennika projektu

```bash przepis
mkdir -p www xdg
echo '<?php trigger_error("brak pliku faktury", E_USER_WARNING); echo "ok";' > www/blad.php
bash "$SKILL_DIR/scripts/pula.sh" start > /dev/null
PORT=28792 KATALOG="$PWD" XDG_DATA_HOME="$PWD/xdg" XDG_CONFIG_HOME="$PWD/xdg" \
  caddy run --config "$SKILL_DIR/assets/Caddyfile" --adapter caddyfile > caddy.log 2>&1 &
C=$!
for i in $(seq 1 50); do curl -sf http://127.0.0.1:28792/fpm-ping > /dev/null && break; sleep 0.2; done
curl -s http://127.0.0.1:28792/blad.php; echo
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:28792/brak.php
kill $C; wait $C 2>/dev/null || true
bash "$SKILL_DIR/scripts/pula.sh" stop > /dev/null
grep -o 'brak pliku faktury' php-error.log | head -1
# oczekiwane: ok
# oczekiwane: 404
# oczekiwane: brak pliku faktury
```

## Konfiguracja puli

`assets/pula.conf` ustawia: `pm = ondemand` (procesy powstają przy ruchu i znikają po 30 s
bezczynności — dobre dla wielu małych projektów na jednym serwerze), `pm.max_children = 4`,
`pm.max_requests = 500` (odnawianie procesów przeciw wyciekom pamięci), limity `memory_limit`,
`upload_max_filesize`, `post_max_size` przez `php_admin_value` (aplikacja ich nie nadpisze) i
dziennik błędów PHP w katalogu projektu. Dla sklepu z ruchem stałym rozważ `pm = dynamic` z
`pm.start_servers`, `pm.min_spare_servers`, `pm.max_spare_servers`; `pm.max_children` licz jako
dostępna pamięć podzielona przez pamięć jednego procesu (zobacz stronę stanu i `ps -o rss`).

Przeładowanie konfiguracji bez przerwy: `kill -USR2 $(cat fpm.pid)`; zatrzymanie łagodne:
`kill -QUIT` (robi to `pula.sh stop`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NOTICE: 'user' directive is ignored when FPM is not running as root` | pula uruchomiona z konta | informacja, nie błąd; pula działa z prawami konta |
| `Access denied.` | żądanie pliku bez rozszerzenia `.php` albo strona stanu bez `SCRIPT_NAME` | `php_fastcgi` dla plików PHP, `transport fastcgi` z `env` dla stanu |
| `502 Bad Gateway` w Caddy | pula nie działa albo inna ścieżka gniazda | `ls -l fpm.sock`, `fpm-error.log` |
| `File not found.` | `root` w Caddy wskazuje inny katalog niż pliki | jeden `root` dla `php_fastcgi` i `file_server` |
| `failed to open error_log (/var/log/…)` | start bez `-y` | zawsze `-y` z plikiem projektu |
| zmiany kodu nie widać | OPcache | `kill -USR2` albo `opcache.validate_timestamps=1` w środowisku roboczym |

Pulę zatrzymaj po pracy (`pula.sh stop`); działa dalej po zamknięciu sesji.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/pula.sh` | `test` (składnia), `start`, `stop` puli w bieżącym katalogu |
| `assets/pula.conf` | wzór konfiguracji puli projektu: gniazdo, `ondemand`, limity, strona stanu, dzienniki |
| `assets/Caddyfile` | wzór Caddy przed pulą: `php_fastcgi`, stan i ping przez `transport fastcgi`, tylko 127.0.0.1 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `php-fpm8-5` · danaco-id-0317 · plik `SKILL.md`
