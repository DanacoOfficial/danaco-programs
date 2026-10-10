---
name: frankenphp
description: "Serwuje aplikacje PHP 8.5 (ZTS z OPcache) z serwera FrankenPHP 1.12 wbudowanego w Caddy 2.11: php-server w trybie klasycznym i worker, run z Caddyfile (wątki, workery, kompresja), php-cli tym samym PHP co serwer. Uczy wyboru między frankenphp php-cli a php, trybu worker z pułapką stanu między żądaniami, ograniczenia wątków i wdrożenia za głównym Caddy. Używaj zawsze, gdy zadanie brzmi: postaw aplikację PHP, Laravel, Symfony albo WordPress, serwer PHP do testu, PHP za wolne, tryb worker, Caddyfile dla PHP, także gdy użytkownik nie wymienia FrankenPHP."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1080
  program: frankenphp
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.12.7"
---

# frankenphp — serwer aplikacji PHP w Caddy

FrankenPHP to Caddy (HTTP/1–3, TLS, kompresja) z wbudowanym interpreterem PHP 8.5.10 ZTS
(`serwery/frankenphp/frankenphp`). Jeden proces zamiast nginx i php-fpm, a do tego **tryb worker**:
aplikacja ładuje się raz i obsługuje wiele żądań bez ponownego rozruchu frameworka.

| Polecenie | PHP | Do czego |
|---|---|---|
| `frankenphp php-cli plik.php` | 8.5.10 ZTS, OPcache, `parallel`, `pgsql`, `redis`, `intl`, `imagick`, `apcu`… | skrypty tym samym PHP co serwer |
| `php` | 8.5 NTS z pakietów, `pcov`, `FFI` | `composer`, `artisan`, `phpunit`, narzędzia CLI |

Zasada: narzędzia deweloperskie przez `php` i `composer`, serwowanie przez `frankenphp`. Przed
wdrożeniem porównaj rozszerzenia obu (`get_loaded_extensions()`) z `ext-*` w `composer.json`.

## Kiedy frankenphp, a kiedy inny program

- **frankenphp** — serwowanie aplikacji PHP: test lokalny, instancja projektu za głównym Caddy,
  tryb worker dla frameworka, który go wspiera.
- **laravel** — nowy projekt Laravel i Octane (serwerem Octane jest ten FrankenPHP).
- **symfony** — Symfony CLI (projekt, serwer deweloperski, kontrola bezpieczeństwa zależności).
- **wp**, **wp-playground** — WordPress z wiersza poleceń i w przeglądarce.
- **caddy** — statyczne pliki bez PHP; publiczną domenę obsługuje usługa `danaco-caddy`.

## Zasady pracy

1. **Zawsze `--listen 127.0.0.1:PORT`.** Bez tego serwer próbuje portów 80 i 443
   (`bind: permission denied`). Port z wolnych, proces zatrzymaj po teście.
2. **`php-cli` nie zna flag `php`** poza `-r`: `frankenphp php-cli -v` szuka pliku `-v`
   (`Failed opening required '-v'`, kod 255). Wersję daje `frankenphp version`.
3. **Ogranicz wątki na serwerze współdzielonym.** Domyślnie `num_threads` = 2 × liczba CPU
   (tu 64); ustaw `num_threads` w Caddyfile (`assets/Caddyfile`).
4. **Tryb worker przenosi stan między żądaniami.** Zmienne globalne, statyczne i singletony
   (użytkownik, koszyk, zerwane połączenie z bazą) przeżywają żądanie i mogą wyciec do następnego
   klienta. Worker tylko dla frameworka, który go wspiera (Laravel Octane, Symfony Runtime);
   WordPress i stary kod — tryb klasyczny. W pętli `gc_collect_cycles()`, restart po N żądaniach.
5. **Każda instancja projektu: `admin off` i `auto_https off`** — bez API konfiguracji na porcie
   lokalnym i bez prób certyfikatu dla adresu lokalnego. TLS i domena należą do głównego Caddy
   (`reverse_proxy 127.0.0.1:PORT`).
6. **`HTTP/2 skipped because it requires TLS`** w logu lokalnej instancji to ostrzeżenie, nie błąd.

## Przepisy

Wersja, PHP serwera z OPcache i pułapka flag w `php-cli`:

```bash przepis
frankenphp version | grep -o 'FrankenPHP v[0-9.]* PHP [0-9.]* Caddy v[0-9.]*'
frankenphp php-cli -r 'echo PHP_VERSION, " zts:", (int)PHP_ZTS, " opcache:", (int)extension_loaded("Zend OPcache"), "\n";'
frankenphp php-cli -v > v.txt 2>&1 || echo "kod $?"
grep -o "Failed opening required '-v'" v.txt
# oczekiwane: FrankenPHP v1.12.7 PHP 8.5.10 Caddy v2.11.4
# oczekiwane: 8.5.10 zts:1 opcache:1
# oczekiwane: kod 255
# oczekiwane: Failed opening required '-v'
```

Serwer klasyczny na wolnym porcie: OPcache włączony, domyślnie 64 wątki:

```bash przepis
mkdir www && echo '<?php echo json_encode(["php" => PHP_VERSION, "opcache" => opcache_get_status(false)["opcache_enabled"]]);' > www/index.php
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
frankenphp php-server --listen "127.0.0.1:$P" --root www > serwer.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT; sleep 2
curl -s "http://127.0.0.1:$P/"; echo
grep -o '"num_threads":[0-9]*' serwer.log | head -1
# oczekiwane: {"php":"8.5.10","opcache":true}
# oczekiwane: "num_threads":64
```

Tryb worker z Caddyfile paczki (4 wątki, 2 workery): licznik w zmiennej przeżywa żądania:

```bash przepis
mkdir wk && printf '%s\n' '<?php' '$licznik = 0;' '$obsluz = function () use (&$licznik) { $licznik++; echo json_encode(["zadanie" => $licznik]); };' 'while (frankenphp_handle_request($obsluz)) { gc_collect_cycles(); }' > wk/index.php
export PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
frankenphp validate --config "$SKILL_DIR/assets/Caddyfile" --adapter caddyfile 2>&1 | tail -1
frankenphp run --config "$SKILL_DIR/assets/Caddyfile" --adapter caddyfile > run.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT; sleep 3
for i in 1 2 3; do curl -s "http://127.0.0.1:$PORT/"; done; echo
grep -o '"num_threads":[0-9]*' run.log | head -1
# oczekiwane: Valid configuration
# oczekiwane: "zadanie":3
# oczekiwane: "num_threads":4
```

## Polecenia

```
frankenphp php-server --listen 127.0.0.1:PORT --root KATALOG [--worker plik.php[,N]] [--access-log] [--watch]
frankenphp run --config Caddyfile --adapter caddyfile
frankenphp validate --config Caddyfile --adapter caddyfile
frankenphp php-cli skrypt.php [arg…]   |   frankenphp php-cli -r 'kod'
frankenphp version   |   frankenphp build-info
```

`--watch` przeładowuje przy zmianie `.php`, `.env`, `.yaml` — tylko w pracy deweloperskiej.
`--access-log` wypisuje wpis JSON na żądanie. Błąd 500: stos wywołań na stderr procesu.

## Weryfikacja wyniku

`curl` z oczekiwanym kodem HTTP i treścią, OPcache włączony, `num_threads` ustawione świadomie,
testy aplikacji przechodzą (`php artisan test`, `phpunit`), przy zmianie trybu pomiar `k6`
przed i po (`references/wydajnosc-i-wdrozenie.md`), proces zatrzymany po teście.

## Pliki paczki

- `assets/Caddyfile` — instancja projektu: `admin off`, `auto_https off`, `num_threads`, worker,
  kompresja, port ze zmiennej `PORT`; kopiuj do projektu i dostosuj ścieżki.
- `references/wydajnosc-i-wdrozenie.md` — czytaj, gdy decydujesz o trybie worker (pomiary),
  wdrażasz instancję za głównym Caddy jako usługę albo diagnozujesz wolne lub błędne odpowiedzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `frankenphp` · danaco-id-1080 · plik `SKILL.md`
