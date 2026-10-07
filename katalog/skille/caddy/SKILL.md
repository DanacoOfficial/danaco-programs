---
name: caddy
description: "Serwer WWW i odwrotne proxy Caddy 2.11 z automatycznym HTTPS: podgląd katalogu jako strony, Caddyfile z fragmentami (snippets), nagłówki bezpieczeństwa, polityka cache, kompresja zstd/gzip, blokowanie ścieżek wewnętrznych, usuwanie nagłówków od klienta, dziennik bez sekretów, przeładowanie bez przerwy przez API na gnieździe uniksowym. Sięgaj po ten skill przy „pokaż wygenerowaną stronę”, „postaw lokalny serwer”, „napisz/sprawdź Caddyfile”, „reverse proxy do aplikacji”, „nagłówki bezpieczeństwa/cache”, „dlaczego strona nie działa za Caddy” oraz przy przygotowaniu pliku nowej witryny dla bramy HTTPS danaco-nexus (danaco-caddy, /etc/caddy/witryny/*.caddy)."
license: "Apache-2.0"
---

# Caddy — serwer WWW, odwrotne proxy, automatyczne HTTPS

## 1. Do czego służy i kiedy sięgać

Caddy (Go) serwuje pliki, przekazuje ruch do aplikacji i sam pozyskuje certyfikaty TLS (Let's
Encrypt). Konfiguracja: Caddyfile (adaptowany do JSON) albo JSON przez API administracyjne —
przeładowanie bez zrywania połączeń.

**Dwa różne Caddy na danaco-nexus (sprawdzone 01.10.2026):**

| | Brama produkcyjna | Narzędzie do prób |
|---|---|---|
| program | `/danaco/uslugi/caddy/caddy` (usługa `danaco-caddy`, użytkownik `caddy`) | `caddy` = `/danaco/programy/bin/caddy` → `/danaco/programy/serwery/caddy/caddy` |
| wersja | 2.11.4 | 2.11.4 |
| konfiguracja | `/etc/caddy/Caddyfile` + `import /etc/caddy/witryny/*.caddy` | własny Caddyfile w katalogu próby |
| API admin | gniazdo `unix//run/caddy/admin.sock` (nie `localhost:2019`) | ustaw własne gniazdo (przepis 2) |
| dziennik | `/var/log/caddy/caddy.log`, JSON, rotacja 50 MiB × 10, 720 h | plik w katalogu próby |

Brama obsługuje witryny Nexusa (`danaco-nexus.pl`, `api.`, `cloud.`, `test.`, poczta); każda domena
w osobnym pliku. Zmiany w `/etc/caddy` i przeładowanie bramy to decyzja właściciela — agent
przygotowuje **treść pliku witryny** i dowód, że działa (przepisy 3–7), nie edytuje `/etc`.

**Kiedy po co innego:** PHP — `frankenphp` (Caddy z modułem PHP, `php_server`); test obciążeniowy —
`k6`/`autocannon`; audyt TLS gotowej domeny — `testssl-sh`; strony na platformach JAMstack — skill
`wdrozenia-jamstack-dns`.

## 2. Uruchamianie do prób

```bash
caddy version                                  # v2.11.4 h1:…
caddy file-server --root www --listen 127.0.0.1:16030      # podgląd katalogu, bez pliku konfiguracji
caddy run --config Caddyfile &                 # pełna konfiguracja, pierwszy plan w tle
caddy reload --config Caddyfile --address unix/$PWD/admin.sock
caddy stop --address unix/$PWD/admin.sock
```

Blok globalny pliku próbnego:

```
{
	admin unix/{$PWD}/admin.sock     # API na gnieździe w katalogu próby — nie koliduje z innymi
	auto_https off                   # próby po http na 127.0.0.1
}
```

Zasady: nasłuch tylko `127.0.0.1` i porty z przydzielonego zakresu (`bind 127.0.0.1`); porty < 1024
są niedostępne bez roota. Domyślne API `localhost:2019` dwóch prób naraz koliduje — stąd gniazdo.
Certyfikaty i stan Caddy trafiają do `$XDG_DATA_HOME/caddy` (w `run_program` — do katalogu zadania,
znikają razem z nim). W `run_program` serwer uruchamiaj w tle w tym samym skrypcie i zatrzymuj przed
końcem (`caddy stop` albo `kill` po PID).

## 3. Kryteria jakości konfiguracji witryny

Wzorzec z bramy produkcyjnej (`curl -sI https://danaco-nexus.pl`, 01.10.2026): HTTP/2 i `alt-svc: h3`,
`strict-transport-security: max-age=31536000; includeSubDomains`, `content-security-policy` z
`default-src 'self'` i `frame-ancestors 'none'`, `x-content-type-options: nosniff`,
`x-frame-options: DENY`, `referrer-policy: same-origin`, `permissions-policy`, HTML z
`cache-control: no-cache`, bez nagłówka `Server` z wersją.

Lista kontrolna nowej witryny:
1. Nagłówki bezpieczeństwa wspólne dla domeny (fragment `(naglowki)`), `-Server`.
2. Cache: HTML `no-cache` (zawsze sprawdzany), zasoby z odciskiem w nazwie (`app.3f9a1c.css`)
   `public, max-age=31536000, immutable`; zasoby bez odcisku — krótko.
3. `encode zstd gzip` dla tekstu (HTML/CSS/JS/JSON/SVG); nie dla już skompresowanych obrazów i wideo.
4. Ścieżki wewnętrzne aplikacji zamknięte (`respond … 404`), nagłówki zaufania (sekrety, `X-Forwarded-*`
   od klienta) usuwane przed przekazaniem.
5. Dziennik JSON bez sekretów (tokeny w zapytaniu zamaskowane), rotacja i retencja.
6. `caddy fmt` bez zmian, `caddy validate` → `Valid configuration`, test `curl` każdej reguły.

## 4. Przepisy (sprawdzone 01.10.2026, Caddy 2.11.4, porty 16030–16033)

### Przepis 1. Podgląd wygenerowanej strony

```bash
caddy file-server --root www --listen 127.0.0.1:16030 &
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' http://127.0.0.1:16030/
```

Start < 1 s. Dalej: zrzut i PDF (`chrome-for-testing`), dostępność (`pa11y`, `lighthouse`).

### Przepis 2. Witryna z fragmentami, nagłówkami, cache, kompresją i dziennikiem bez sekretów

```
(naglowki) {
	header {
		Strict-Transport-Security "max-age=31536000; includeSubDomains"
		X-Content-Type-Options nosniff
		Referrer-Policy same-origin
		-Server
	}
}
(zaplecze) {
	handle /api/* {
		@wewnetrzne path_regexp (?i)^/api/+wewnetrzne(/|$)
		respond @wewnetrzne 404
		request_header -X-Sekret
		reverse_proxy {args[0]}
	}
}
http://127.0.0.1:16030 {
	bind 127.0.0.1
	import naglowki
	import zaplecze 127.0.0.1:16031
	encode zstd gzip
	@zasoby path /assets/*
	header @zasoby Cache-Control "public, max-age=31536000, immutable"
	@html path / *.html
	header @html Cache-Control "no-cache"
	root * www
	file_server
	log {
		output file {$PWD}/dostep.log
		format filter {
			wrap json
			request>uri query {
				replace token ***
			}
		}
	}
}
```

Wyniki `curl`:
- `/` z `Accept-Encoding: gzip, zstd` → `Content-Encoding: zstd`, `Vary: Accept-Encoding`, HSTS,
  `Cache-Control: no-cache`, brak `Server`;
- `/assets/app.3f9a1c.css` → `Cache-Control: public, max-age=31536000, immutable`;
- `/api/x?token=abc` z nagłówkiem `X-Sekret: tajne` → zaplecze dostało `sekret=[]` (nagłówek
  usunięty), a w dzienniku `"uri":"/api/x?token=%2A%2A%2A"`;
- `/api//Wewnetrzne/a` → 404 (wyrażenie odporne na wielkość liter i podwójny ukośnik).

**Pułapka sprawdzona:** reguła `header /index.html Cache-Control "no-cache"` NIE działa dla żądania
`/` — dopasowanie idzie po ścieżce żądania, nie po pliku podanym przez `file_server`. Stąd
`@html path / *.html`. Argumenty fragmentu: `{args[0]}`, `{args[1]}` (wzorzec z bramy produkcyjnej).

### Przepis 3. Sprawdzenie przed wdrożeniem — bez uruchamiania

```bash
caddy fmt Caddyfile             # wypisuje wersję kanoniczną; --overwrite zapisuje, --diff pokazuje różnice
caddy validate --config Caddyfile     # „Valid configuration” — ładuje moduły, nie otwiera portów
caddy adapt --config Caddyfile | jq '.apps.http.servers'   # co Caddy naprawdę zrobi
```

`adapt` rozstrzyga spory o kolejność dyrektyw (Caddyfile sortuje je według stałej kolejności, a nie
kolejności w pliku — `handle`, `respond`, `reverse_proxy` w jednym bloku warto obejmować `handle`).

### Przepis 4. Przeładowanie bez przerwy i odczyt konfiguracji przez API

```bash
curl -s --unix-socket admin.sock http://localhost/config/apps/http/servers | jq 'keys'
caddy reload --config Caddyfile --address unix/$PWD/admin.sock    # kod 0, połączenia nie zrywane
caddy stop --address unix/$PWD/admin.sock
```

Sprawdzone: po `reload` nowa reguła cache działała od następnego żądania. Błędny plik przy `reload`
jest odrzucany, a stara konfiguracja zostaje — ale zawsze `validate` przed `reload`. Zmiana JSON:
`POST /load` z całą konfiguracją albo `PATCH /config/…` dla fragmentu.

### Przepis 5. Odwrotne proxy i pułapka portu 80

```bash
caddy reverse-proxy --from 127.0.0.1:16033 --to 127.0.0.1:16031
# Error: loading new config: … listening on :80: listen tcp :80: bind: permission denied
caddy reverse-proxy --from http://127.0.0.1:16033 --to 127.0.0.1:16031     # działa
```

Adres bez schematu Caddy traktuje jako HTTPS i dokłada przekierowanie z portu 80 — bez roota cały
start pada. W Caddyfile ten sam efekt dają bloki z `tls`; rozwiązanie: schemat `http://` albo
globalnie `auto_https disable_redirects` (z `tls internal` do prób HTTPS na wysokim porcie;
`curl -k`, bo lokalnego CA nie da się zainstalować bez roota — komunikat `failed to execute sudo`
jest nieszkodliwy).

### Przepis 6. Nagłówki dla aplikacji za proxy

Caddy sam ustawia `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host` i ufa nagłówkom
klienta tylko z adresów z `trusted_proxies` (blok globalny `servers { trusted_proxies static … }` —
potrzebne, gdy przed serwerem stoi Cloudflare). Aplikacja za proxy musi brać adres klienta z
`X-Forwarded-For` tylko od Caddy. Strumienie (SSE, długie odpowiedzi, gRPC): `flush_interval -1`;
duże wysyłki: `request_body { max_size 16MB }` (wzorzec usług Nexus One na bramie).

### Przepis 7. Hasło przed stroną

```bash
caddy hash-password --plaintext "$HASLO"      # $2a$14$… (bcrypt)
```
```
basic_auth {
	uzytkownik $2a$14$…
}
```

W pliku tylko hash; samo hasło nie trafia do plików ani dzienników. Na bramie hashe leżą poza
repozytorium (`/etc/danaco/caddy/`, prawa `root:caddy 0640`) i są wczytywane `import`/`{file.*}`.

### Przepis 8. Szybki punkt kontrolny

```bash
caddy respond --listen 127.0.0.1:16032 "OK" --status 200
```

Status tylko przez `--status` (pozycyjne `"OK" 200` → `too many unflagged arguments`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| start pada: `listening on :80 … permission denied` | automatyczne HTTPS i przekierowanie z :80 | `http://` w adresie, `auto_https off`/`disable_redirects` |
| `admin endpoint … address already in use` | dwie instancje na `localhost:2019` | `admin unix/…/admin.sock` albo `admin off` |
| reguła nagłówka nie działa na `/` | dopasowanie po ścieżce żądania | `@html path / *.html` |
| zasoby nie są kompresowane | brak `encode` albo za mała odpowiedź | `encode zstd gzip`; małe pliki bywają pomijane |
| `502` od proxy | zaplecze nie działa albo zły adres/port | `curl` zaplecza wprost, `ss -ltnp` |
| aplikacja widzi adres 127.0.0.1 zamiast klienta | czyta `RemoteAddr` | `X-Forwarded-For` od Caddy, `trusted_proxies` |
| sekret w dzienniku | parametry zapytania logowane wprost | `format filter … request>uri query { replace … }` |
| zmiana nie działa po edycji | brak `reload` albo błąd w pliku | `validate`, `reload`, dziennik |

## 6. Weryfikacja i łączenie

Każdą regułę sprawdź `curl -sI` (status, nagłówki, `Content-Encoding`, `Cache-Control`) i jednym
żądaniem negatywnym (ścieżka zamknięta → 404). Gotowa domena: `testssl-sh` (TLS), `curl -sI
https://…` porównany z listą z sekcji 3, `lnav` na dzienniku JSON (skill `lnav`, tabela `caddy_log`),
`chrome-for-testing` (CSP nie blokuje własnych zasobów — konsola przeglądarki bez błędów).

## 7. Licencja

Apache-2.0 — swobodne użycie komercyjne, także jako brama produkcyjna.
