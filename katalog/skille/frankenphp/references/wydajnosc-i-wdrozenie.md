---
skill: frankenphp
danaco-id: danaco-id-1080
program: frankenphp
plik: references/wydajnosc-i-wdrozenie.md
temat: "Pomiary trybu klasycznego i worker, kryteria dobrego wdrożenia PHP, instancja za głównym Caddy, diagnostyka"
---

# Wydajność i wdrożenie FrankenPHP

Kiedy czytać ten plik: przed włączeniem trybu worker w projekcie, przy wdrażaniu instancji
FrankenPHP jako usługi za głównym Caddy i przy diagnozie wolnych albo błędnych odpowiedzi.

## Ile daje tryb worker

Pomiar z 02.10.2026, `k6` (8 użytkowników, 8 s), skrypt z „rozruchem” 20 ms nad pętlą obsługi:

| Tryb | Średni czas | p95 | Żądania/s |
|---|---|---|---|
| klasyczny | 20,63 ms | 21,31 ms | 386 |
| worker ×4 | 0,18 ms | 0,28 ms | 41 379 |

Laravel `/up` (ten sam pomiar): `php-server` klasyczny 2,26 ms i 3 497 żądań/s, Octane z 4 workerami
0,88 ms i 8 797 żądań/s. Zysk rośnie z kosztem rozruchu (framework, kontener, konfiguracja); prosty
skrypt bez rozruchu zyskuje mało.

Wzór pętli workera:

```php
<?php
$konfiguracja = wczytaj_konfiguracje();          // raz na proces
$obsluz = function () use ($konfiguracja) {
    // stan żądania wyłącznie tutaj
};
while (frankenphp_handle_request($obsluz)) {
    gc_collect_cycles();
}
```

## Kryteria dobrego wdrożenia

1. Instancja słucha na `127.0.0.1:PORT`; TLS i domena w głównym Caddy:
   `aplikacja.przyklad.pl { reverse_proxy 127.0.0.1:PORT }` (zmienia to procedura wdrożeniowa serwera).
2. OPcache włączony (`opcache_get_status()['opcache_enabled']`).
3. Aplikacja w trybie produkcyjnym (`APP_ENV=production`, `APP_DEBUG=false`, cache konfiguracji).
4. `num_threads` ograniczone w Caddyfile — każdy wątek to pamięć PHP.
5. Tryb worker tylko dla kodu gotowego na stan trwały; restart po N żądaniach.
6. `admin off` w każdej instancji projektu.
7. Instancja jako jednostka systemd projektu z własnym Caddyfile; framework za proxy ufa
   nagłówkom pośrednika (Laravel: `trustProxies` w `bootstrap/app.php`), inaczej schemat `https`
   i IP klienta są fałszywe.

## Diagnostyka

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `listen tcp :443: bind: permission denied` | brak `--listen` | `--listen 127.0.0.1:PORT` |
| dane jednego klienta widoczne u innego | stan w trybie worker | stan w funkcji obsługi albo tryb klasyczny |
| pamięć procesu rośnie z każdym żądaniem | wyciek w trybie worker | `gc_collect_cycles()`, restart po N żądaniach |
| `Call to undefined function …` tylko na serwerze | brak rozszerzenia w PHP serwera | porównaj `get_loaded_extensions()` z `php` |
| serwer zajmuje dużo pamięci | 64 wątki domyślnie | `num_threads` |
| kompresja nie działa na krótkiej odpowiedzi | `encode` pomija małe odpowiedzi | sprawdzaj na odpowiedzi powyżej 512 B |

Przydatne: `--access-log` (wpis JSON na żądanie), `curl -s -H 'Accept-Encoding: zstd, br, gzip' -D -
-o /dev/null URL | grep -i content-encoding`, `frankenphp build-info` (moduły i flagi budowy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `frankenphp` · danaco-id-1080 · plik `references/wydajnosc-i-wdrozenie.md`
