---
name: granian
description: "Serwuje aplikacje Pythona przez WSGI, ASGI i RSGI serwerem HTTP napisanym w Rust (Granian 2.8.3 w środowisku python-web): Django, Wagtail, Flask, FastAPI i Starlette za Caddy, HTTP/2, WebSocket na ASGI, pliki statyczne bez osobnego serwera, limit współbieżności, plik PID i przeładowanie przy zmianie kodu. Używaj zawsze, gdy trzeba uruchomić albo wdrożyć aplikację Pythona jako usługę HTTP, wybrać serwer dla widoków async lub WebSocket, zdiagnozować błąd 500 zaraz po starcie serwera albo ograniczyć pamięć i wątki aplikacji na współdzielonym serwerze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0273
  program: granian
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.8.3"
---

# granian

Granian obsługuje HTTP w Rust (hyper, tokio), a do Pythona przekazuje żądania przez wybrany
interfejs: `wsgi` (Django, Flask), `asgi` i `asginl` (Django ASGI, FastAPI, Starlette; `asginl`
bez protokołu Lifespan) albo `rsgi` (własny interfejs Granian).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `granian` → nakładka do `/danaco-nexus/danaco-programs/web/python-web/srodowisko/bin/granian` |
| wersja | granian 2.8.3 |
| środowisko | python-web: Django 6.1, Wagtail 8, DRF, django-ninja, WhiteNoise (`python-web` to jego interpreter) |
| domyślnie | `--interface rsgi`, `127.0.0.1:8000`, 1 pracownik, do 512 wątków blokujących na WSGI |

Środowisko python-web nie zna pakietów projektu klienta — projekt z własnymi zależnościami
uruchamiaj z jego środowiska: `uv run granian …`.

Kiedy co innego: klasyczny Django WSGI z dojrzałym zarządzaniem procesami (sygnały, `--max-requests`)
— `gunicorn`; FastAPI w środowisku projektu z `--reload` przy rozwoju — `uvicorn`; strona statyczna —
`caddy file_server`; PHP — `frankenphp`.

## Wybór interfejsu

| Aplikacja | `--interface` | Uwagi |
|---|---|---|
| Django `wsgi.py`, Flask, Wagtail | `wsgi` | ustaw `--blocking-threads` (domyślnie 512 i ostrzeżenie) |
| Django `asgi.py` bez Channels | `asginl` | `asgi` wypisuje „ASGI Lifespan errored” |
| FastAPI, Starlette, Django Channels | `asgi` | `--blocking-threads` musi być 1 (domyślnie) |
| aplikacja pisana pod Granian | `rsgi` | domyślny — inne aplikacje dostają 500 |

## Przepisy

### Interfejs musi pasować do aplikacji

```bash przepis
cp "$SKILL_DIR/assets/aplikacja.py" .
granian --host 127.0.0.1 --port 38311 aplikacja:wsgi > domyslny.log 2>&1 & g=$!
trap 'kill $g 2>/dev/null; wait 2>/dev/null' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38311/ && break; sleep 0.1; done
echo "rsgi: $(curl -s --noproxy '*' -o /dev/null -w '%{http_code}' http://127.0.0.1:38311/)"
kill $g; wait $g 2>/dev/null
granian --interface wsgi --blocking-threads 4 --host 127.0.0.1 --port 38311 aplikacja:wsgi > wsgi.log 2>&1 & g=$!
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38311/ && break; sleep 0.1; done
curl -s --noproxy '*' http://127.0.0.1:38311/zamowienia; echo
# oczekiwane: rsgi: 500
# oczekiwane: wsgi /zamowienia
```

Błąd 500 zaraz po starcie przy zwykłej aplikacji WSGI to niemal zawsze brak `--interface wsgi`.

### Django przez ASGI z plikiem PID

```bash przepis
# opcja-spoza-pomocy: --pid-file — granian --help (sprawdzone uruchomieniem)
python-web -m django startproject konfig .
granian --interface asginl --host 127.0.0.1 --port 38312 --workers 2 --pid-file granian.pid konfig.asgi:application > serwer.log 2>&1 &
trap '[ -s granian.pid ] && kill "$(cat granian.pid)"; wait 2>/dev/null' EXIT
for _ in $(seq 100); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38312/ && break; sleep 0.1; done
echo "kod: $(curl -s --noproxy '*' -o /dev/null -w '%{http_code}' http://127.0.0.1:38312/)"
grep -c 'Spawning worker' serwer.log
grep -c 'Lifespan errored' serwer.log || true
# oczekiwane: kod: 200
# oczekiwane: 2
# oczekiwane: 0
```

`--pid-file` zapisuje PID procesu głównego. `ss -ltnp` pokazuje PID pracownika — zabicie go
nie zatrzymuje serwera (proces główny startuje nowego pracownika).

### Pliki statyczne bez osobnego serwera

```bash przepis
# opcja-spoza-pomocy: --static-path-route — granian --help
# opcja-spoza-pomocy: --static-path-mount — granian --help
cp "$SKILL_DIR/assets/aplikacja.py" . && mkdir -p statyczne && echo 'body{margin:0}' > statyczne/styl.css
granian --interface wsgi --blocking-threads 2 --host 127.0.0.1 --port 38313 --static-path-route /static --static-path-mount statyczne aplikacja:wsgi > s.log 2>&1 & g=$!
trap 'kill $g 2>/dev/null; wait 2>/dev/null' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38313/ && break; sleep 0.1; done
curl -s --noproxy '*' -D - -o /dev/null http://127.0.0.1:38313/static/styl.css | grep -i '^cache-control'
curl -s --noproxy '*' http://127.0.0.1:38313/sklep; echo
# oczekiwane: max-age=86400
# oczekiwane: wsgi /sklep
```

Pliki z `--static-path-mount` serwuje Rust, bez Pythona. W Django zbierz je wcześniej
`manage.py collectstatic` (albo zostaw WhiteNoise w aplikacji).

## Produkcja

```bash
uv run granian --interface asginl --host 127.0.0.1 --port 8031 --workers 2 \
  --backpressure 64 --workers-lifetime 6h --pid-file /run/projekt/granian.pid \
  --access-log konfig.asgi:application
```

- Za Caddy (`reverse_proxy 127.0.0.1:8031`), nigdy wprost na publiczny adres.
- `--workers` 2–4 na współdzielonym serwerze; `--backpressure` ogranicza żądania w Pythonie naraz;
  `--workers-lifetime` i `--workers-max-rss` odnawiają pracowników przeciw wyciekom pamięci.
- Jednostka systemd projektu; `--reload` tylko przy rozwoju.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każde żądanie 500, brak błędu w aplikacji | domyślny `rsgi` | `--interface wsgi` albo `asgi` |
| ostrzeżenie o 512 wątkach | domyślne `--blocking-threads` na WSGI | `--blocking-threads 4` |
| `Blocking threads > 1 is not supported on ASGI` | `--blocking-threads` przy ASGI | usuń opcję, użyj `--backpressure` |
| `ASGI Lifespan errored` | Django bez obsługi Lifespan | `--interface asginl` |
| serwer działa po `kill` | zabity pracownik, nie proces główny | `--pid-file` i PID główny |
| `ModuleNotFoundError` modułu projektu | brak pakietów projektu w python-web | `uv run granian` |

## Pliki paczki

- `assets/aplikacja.py` — sięgaj po nią, gdy trzeba sprawdzić opcje serwera bez frameworka:
  aplikacja `wsgi` i `asgi` odpowiadająca ścieżką żądania i PID pracownika.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `granian` · danaco-id-0273 · plik `SKILL.md`
