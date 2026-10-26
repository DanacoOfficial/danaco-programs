---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: Caddy nie startuje, odpowiada błędem albo zachowuje się inaczej niż Caddyfile"
---

# Diagnoza

**Kiedy czytać ten plik.** Gdy Caddy nie wstaje, odpowiada 502/404/308 w nieoczekiwanym miejscu albo mierzone wartości nie zgadzają się z konfiguracją. Pierwszy krok zawsze ten sam: `caddy adapt --config Caddyfile --adapter caddyfile | jq '.apps.http.servers'` pokazuje, co Caddy naprawdę zrobi.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| start: `listening on :80 … permission denied` | blok z nazwą domeny włączył HTTPS i przekierowanie z portu 80 | `http://` w adresie, `auto_https off` albo `disable_redirects` |
| `admin endpoint … address already in use` | druga instancja na `localhost:2019` | `admin off` albo `admin unix/…/admin.sock` |
| `reload`: `connection refused` na `localhost:2019` | instancja ma `admin off` | restart instancji po numerze procesu albo gniazdo administracyjne |
| `Error: fmt does not support multiple files` | `caddy fmt` przyjmuje jeden plik | pętla po plikach |
| `fmt` kończy się kodem 1 | plik nie był sformatowany | `--overwrite` albo `--diff` |
| przekierowanie HTTP→HTTPS bez portu | automat zna tylko standardowe porty | jawny `redir` z portem, `disable_redirects` |
| `502 Bad Gateway` | zaplecze nie działa albo zły adres | `curl` zaplecza wprost; `lb_try_duration`, kontrola zdrowia |
| `502` co N-te żądanie | jedno z zaplecz martwe | `rozklad-zaplecza.sh`, `health_uri` |
| `413 Request Entity Too Large` | `request_body max_size` | zwiększ na ścieżce wysyłki |
| `404` dla `/kontakt` przy istniejącym `kontakt.html` | brak `try_files {path} {path}.html` | dopisz |
| `404` dla `/` | brak `index.html` w `root` albo zły `root` | `root * www` względem katalogu roboczego instancji |
| `Content-Encoding` pusty | za mały plik, typ spoza listy, klient bez `Accept-Encoding` | `pomiar-kompresji.sh`; sprawdź typ i rozmiar |
| klient `br` dostaje bez kompresji | brak plików `.br` | `prekompresja.sh` |
| nagłówek z zaplecza nadpisuje twój | kolejność: proxy działa po `header` | `header >Nazwa wartość` albo `header_down` |
| `immutable` zniknęło z pliku z odciskiem | późniejszy `header` na to samo pole | rozłączne wzorce; sprawdź `curl -sI` |
| `curl: (60) SSL certificate problem` w próbie | brak `--cacert` urzędu Caddy | `--cacert …/pki/authorities/local/root.crt` |
| `curl: (35)` / reset na HTTPS | blok bez `tls internal` i bez nazwy domeny | dopisz `tls internal` w próbie |
| WebSocket zrywa się od razu | zaplecze wymaga podprotokołu albo ramek binarnych (`websockify`) | klient z podprotokołem `binary`, `Buffer` |
| WebSocket zrywa się po minucie | bezczynność | ping aplikacji co 20–30 s |
| aplikacja widzi `127.0.0.1` | czyta adres połączenia | `X-Forwarded-For` od Caddy, `trusted_proxies` |
| zmiana w pliku nie działa | brak `reload`, błąd w pliku | `validate`, `reload`, dziennik instancji |
| stan w `~/.config`, `~/.local/share` | domyślne katalogi XDG | `XDG_DATA_HOME`, `XDG_CONFIG_HOME` na katalog próby |
| `Observatory`: `hostname must have at least a host and TLD` | skaner nie przyjmuje `localhost` ani portu | `kontrola-naglowkow.sh` w próbie, skaner na domenie publicznej |
| porty próbne zajęte po poprzedniej próbie | proces został w tle | `pgrep -u "$(id -u)" -x caddy -a`, zakończ własne numery procesów |

## Dziennik i stan

- Dziennik instancji próbnej idzie na stderr; przekieruj do pliku w katalogu próby. Format JSON: `jq -c 'select(.level=="error")'`.
- Dziennik produkcyjnego serwera Caddy (`/var/log/caddy/caddy.log`) tylko do odczytu, analiza w `lnav` (skill `lnav`).
- Status certyfikatów, kolejki i porty na produkcyjnym serwerze Caddy: diagnostyka serwerów należy do dziedziny `diagnostyka`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/diagnoza.md`
