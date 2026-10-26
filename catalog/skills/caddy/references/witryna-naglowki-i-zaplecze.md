---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/witryna-naglowki-i-zaplecze.md
temat: "Kryteria jakości konfiguracji witryny Caddy: nagłówki bezpieczeństwa, cache, kompresja, zamknięte ścieżki, odwrotne proxy, nagłówki zaufania, hasło przed stroną, dziennik bez sekretów"
---

# Witryna w Caddy: nagłówki, cache, zaplecze i dziennik

**Kiedy czytać ten plik.** Sięgnij po niego, gdy piszesz lub oceniasz Caddyfile nowej witryny, ustawiasz nagłówki bezpieczeństwa i cache, przekazujesz ruch do aplikacji, chronisz stronę hasłem albo maskujesz sekrety w dzienniku. Wzorzec z produkcyjnego serwera Caddy sprawdzono 01.10.2026 (`curl -sI https://danaco-nexus.pl`), wyniki prób w Caddy 2.11.4.

Wzorzec nagłówków produkcyjnego serwera Caddy i listę kontrolną nowej witryny zawiera `SKILL.md`, w rozdziale 5.

## Wynik wzorca z `assets/witryna.Caddyfile`

Zachowanie sprawdzone przez `curl`:

| Żądanie | Wynik |
|---|---|
| `/` z `Accept-Encoding: gzip, zstd` | `Content-Encoding: zstd`, `Vary: Accept-Encoding`, HSTS, `Cache-Control: no-cache`, brak `Server` |
| `/assets/app.3f9a1c.css` | `Cache-Control: public, max-age=31536000, immutable` |
| `/api/x?token=abc` z nagłówkiem `X-Sekret: tajne` | zaplecze dostało pusty nagłówek (usunięty); w dzienniku `"uri":"/api/x?token=%2A%2A%2A"` |
| `/api//Wewnetrzne/a` | 404 (wyrażenie odporne na wielkość liter i podwójny ukośnik) |

## Pułapka: dopasowanie po ścieżce żądania

Reguła `header /index.html Cache-Control "no-cache"` nie działa dla żądania `/`. Dopasowanie idzie po ścieżce żądania, a nie po pliku wskazanym przez `file_server`. Dlatego we wzorcu jest dopasowanie `@html path / *.html`.

## Fragmenty z argumentami

- Fragment definiujesz blokiem `(nazwa) { … }` i wywołujesz przez `import nazwa argument`.
- Argumenty fragmentu: `{args[0]}`, `{args[1]}`.
- Ten wzorzec stosuje produkcyjny serwer Caddy: wspólne nagłówki i zaplecze w jednym miejscu, a pliki witryn krótkie.

## Kolejność dyrektyw

- Caddyfile sortuje dyrektywy według stałej kolejności, a nie kolejności w pliku.
- Dyrektywy `handle`, `respond` i `reverse_proxy` w jednym bloku warto obejmować blokami `handle`.
- Efekt sprawdzisz poleceniem `caddy adapt` (JSON pokazuje, co Caddy naprawdę zrobi).

## Nagłówki dla aplikacji za proxy

- Caddy sam ustawia `X-Forwarded-For`, `X-Forwarded-Proto` i `X-Forwarded-Host`.
- Nagłówkom klienta ufa tylko z adresów z `trusted_proxies` (blok globalny `servers { trusted_proxies static … }`); to potrzebne, gdy przed serwerem stoi Cloudflare.
- Aplikacja za proxy ma brać adres klienta z `X-Forwarded-For` wyłącznie od Caddy.
- Strumienie (SSE, długie odpowiedzi, gRPC): `flush_interval -1`.
- Duże wysyłki: `request_body { max_size 16MB }` (wzorzec usług Nexus One na produkcyjnym serwerze).

## Hasło przed stroną

```
caddy hash-password --plaintext "$HASLO"
```

Wynik to hash bcrypt (`$2a$14$…`). Wpisujesz go do konfiguracji:

```
basic_auth {
	uzytkownik $2a$14$…
}
```

- W pliku zostaje tylko hash; samo hasło nie trafia do plików ani dzienników.
- Na produkcyjnym serwerze hashe leżą poza repozytorium (`/etc/danaco/caddy/`, prawa `root:caddy 0640`) i są wczytywane przez `import` lub `{file.*}`.

## Dziennik bez sekretów

- `log { output file … format filter { wrap json request>uri query { replace token *** } } }` maskuje parametr `token`.
- Produkcyjny serwer Caddy zapisuje dziennik w `/var/log/caddy/caddy.log` (JSON, rotacja 50 MiB razy 10, retencja 720 h).
- Dziennik JSON czyta `lnav` (skill `lnav`, tabela `caddy_log`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `502` od proxy | zaplecze nie działa albo zły adres lub port | `curl` zaplecza wprost, `ss -ltnp` |
| zasoby nie są kompresowane | brak `encode` albo zbyt mała odpowiedź | `encode zstd gzip`; małe pliki bywają pomijane |
| aplikacja widzi 127.0.0.1 zamiast klienta | czyta `RemoteAddr` | `X-Forwarded-For` od Caddy, `trusted_proxies` |
| sekret w dzienniku | parametry zapytania logowane wprost | `format filter … request>uri query { replace … }` |
| reguła nagłówka nie działa na `/` | dopasowanie po ścieżce żądania | `@html path / *.html` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/witryna-naglowki-i-zaplecze.md`
