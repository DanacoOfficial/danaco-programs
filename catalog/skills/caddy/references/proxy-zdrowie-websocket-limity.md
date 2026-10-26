---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/proxy-zdrowie-websocket-limity.md
temat: "Odwrotne pośrednictwo w Caddy: równoważenie, kontrola zdrowia, ponawianie, WebSocket, limity rozmiaru i czasów, nagłówki zaufania"
---

# Odwrotne pośrednictwo: zdrowie, równoważenie, WebSocket, limity

**Kiedy czytać ten plik.** Gdy Caddy stoi przed aplikacją (stos z `docker compose`, `uvicorn`, `gunicorn`, usługa Go). Cały zestaw działa w `assets/proxy-zdrowie.Caddyfile` i `assets/zaplecze-zdrowie.Caddyfile`.

## Zestaw prób

```bash
# trzy zaplecza (porty 21390–21392); zdrowie = istnienie pliku bN/zdrowy
caddy run --config assets/zaplecze-zdrowie.Caddyfile --adapter caddyfile &
caddy run --config assets/proxy-zdrowie.Caddyfile --adapter caddyfile &
scripts/rozklad-zaplecza.sh http://127.0.0.1:21393/ 30
rm b2/zdrowy        # awaria zaplecza 2 bez zatrzymywania procesu
sleep 2.5
scripts/rozklad-zaplecza.sh http://127.0.0.1:21393/ 30
```

Zmierzony przebieg: 10/10/10 odpowiedzi na trzy zaplecza; po awarii zaplecza 2 i dwóch sekundach 15/15 na dwa pozostałe, bez żadnego błędu; po przywróceniu znów 10/10/10.

## Opcje, które mają znaczenie

| Opcja | Wartość | Efekt |
|---|---|---|
| `lb_policy` | `round_robin` (domyślnie losowo), `least_conn`, `ip_hash`, `cookie` | rozkład ruchu; sesje bez wspólnego magazynu wymagają `ip_hash` albo `cookie` |
| `lb_try_duration` | `2s` | ponawia żądanie na innym zapleczu do 2 s; bez tego pierwsze nieudane połączenie to 502 |
| `lb_try_interval` | `250ms` | odstęp między próbami |
| `health_uri` | osobna ścieżka zdrowia | aktywna kontrola; zaplecze niezdrowe nie dostaje ruchu |
| `health_interval` / `health_timeout` | `1s` / `500ms` w próbie; `5s`–`10s` na produkcji | szybkość wykrycia awarii kontra obciążenie zaplecza |
| `health_status` | `2xx` | co uznać za zdrowe |
| `fail_duration`, `max_fails` | `10s`, `1` | kontrola pasywna: po błędzie połączenia zaplecze pomijane przez ten czas |
| `flush_interval -1` | | bez buforowania odpowiedzi: SSE, długie strumienie, gRPC |
| `header_up Nazwa wartość` | | nagłówek do zaplecza |
| `transport http { dial_timeout 3s response_header_timeout 30s }` | | czasy do zaplecza; domyślnie bardzo długie |

## Pomiar skutku

| Konfiguracja | Zaplecza | Wynik 20 żądań |
|---|---|---|
| bez `lb_try_duration` i kontroli zdrowia | jedno martwe, jedno żywe | 10 × 200, 10 × 502 |
| `lb_try_duration 2s` + `health_uri` | jedno martwe, jedno żywe | 20 × 200 (po 2 s od startu) |

## WebSocket

- `reverse_proxy` przekazuje `Upgrade` sam. Wystarczy `handle /ws { reverse_proxy 127.0.0.1:PORT }`.
- Próba bez przeglądarki: zaplecze `websockify 127.0.0.1:21396 127.0.0.1:21397` z echem `socat TCP-LISTEN:21397,fork,reuseaddr,bind=127.0.0.1 EXEC:cat`, klient `node assets/klient-ws.mjs ws://127.0.0.1:21393/ws` (globalny `WebSocket` z Node). Wynik: `echo: ping-ws po ~300 ms`. `websockify` wymaga podprotokołu `binary` i ramek binarnych; ramka tekstowa nie wraca. O samym programie: skill `websockify`.
- Połączenia WebSocket żyją długo: kontrola zdrowia nie powinna ich przerywać, a przy przeładowaniu konfiguracji (`caddy reload`) nowe połączenia idą do nowej konfiguracji, stare dożywają. Dla zamknięcia po zmianie ustaw `stream_close_delay` (blok `reverse_proxy`).
- Czasy bezczynności po stronie aplikacji (ping co 20–30 s) przeciwdziałają zamknięciu przez serwery proxy.

## Limity

```
request_body {
	max_size 1KB
}
```

Przekroczenie daje 413 (próba: 4000 B → 413, 500 B → 200). W bloku globalnym:

```
servers {
	max_header_size 16KB
	timeouts {
		read_header 5s
		read_body 15s
		write 30s
		idle 2m
	}
}
```

- `read_header` i `read_body` zatrzymują powolne połączenia (slowloris); `write` zbyt krótki zerwie duże pobrania, więc dla strumieni zostaw dłuższy lub wyłącz.
- Rdzeń nie ma ograniczania liczby żądań na klienta: `caddy list-modules | grep -i rate` jest puste. Potrzebę zgłoś właścicielowi (wtyczka wymaga przebudowy serwera Caddy); do tego czasu ograniczaj w aplikacji, w `ufw`/`nftables` albo w Cloudflare.

## Nagłówki zaufania

- Caddy sam ustawia `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`. Cudzym nagłówkom ufa tylko od `trusted_proxies` (blok `servers { trusted_proxies static … }`), np. zakresy Cloudflare.
- Usuń to, czego klient nie może dostarczyć: `request_header -X-Sekret`, `-X-Uzytkownik`, jeśli aplikacja wierzy takim nagłówkom.
- Ścieżki wewnętrzne (`/metrics`, `/admin`, `/debug`) zamknij `respond … 404` przed `reverse_proxy` albo udostępnij tylko z wewnętrznej sieci.
- Stos `docker compose`: aplikacja nasłuchuje na `127.0.0.1:PORT` hosta (mapowanie `127.0.0.1:PORT:PORT`), nie na `0.0.0.0`; zob. skill `docker`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/proxy-zdrowie-websocket-limity.md`
