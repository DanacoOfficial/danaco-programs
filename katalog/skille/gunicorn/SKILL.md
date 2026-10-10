---
name: gunicorn
description: "Serwuje aplikacje WSGI i ASGI w Pythonie wieloma procesami roboczymi (Gunicorn 26.2 w środowisku python-web z Django 6.1): Django, Wagtail i Flask za Caddy, pracownicy sync, gthread i natywny asgi, sterowanie sygnałami (przeładowanie bez przerwy HUP, dodanie pracownika TTIN), limit czasu żądania, odnawianie pracowników przeciw wyciekom pamięci, dziennik dostępu i plik PID. Używaj zawsze, gdy trzeba uruchomić albo wdrożyć aplikację Django lub Flask jako usługę HTTP, przeładować kod bez przerwy w działaniu, zdiagnozować WORKER TIMEOUT albo błąd 500 po starcie, albo dobrać liczbę procesów na współdzielonym serwerze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0274
  program: gunicorn
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "26.2.0"
---

# gunicorn

Gunicorn to serwer z modelem „proces główny + pracownicy” (pre-fork). Proces główny pilnuje
pracowników, restartuje zawieszonych i reaguje na sygnały; pracownicy obsługują żądania
interfejsem WSGI (`sync`, `gthread`) albo ASGI (`-k asgi`, wbudowany w tę wersję).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gunicorn` → nakładka do `/danaco-nexus/danaco-programs/web/python-web/srodowisko/bin/gunicorn` |
| wersja | gunicorn 26.2.0 |
| środowisko | python-web: Django 6.1, Wagtail 8, DRF, WhiteNoise; **bez `uvicorn`** — ASGI przez `-k asgi` |
| pracownicy | `sync` (domyślny), `gthread`, `asgi`, `gevent` i `tornado` wymagają pakietów spoza środowiska |
| domyślnie | `127.0.0.1:8000`, 1 pracownik, limit czasu 30 s |

Projekt z własnymi zależnościami uruchamiaj z jego środowiska: `uv run gunicorn …`.

Kiedy co innego: widoki async, WebSocket, mniejsza pamięć — `granian`; FastAPI przy rozwoju —
`uvicorn`; zadania w tle — `celery`; TLS, domena i pliki statyczne — `caddy` przed gunicornem.

## Przepisy

### Pracownicy, plik PID i przeładowanie bez przerwy

```bash przepis
cp "$SKILL_DIR/assets/aplikacja.py" .
gunicorn -w 2 -b 127.0.0.1:38331 --pid gunicorn.pid --access-logfile dostep.log aplikacja:wsgi > serwer.log 2>&1 &
trap '[ -s gunicorn.pid ] && kill "$(cat gunicorn.pid)"; wait 2>/dev/null' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38331/ && break; sleep 0.1; done
echo "pracownikow: $(ps --ppid "$(cat gunicorn.pid)" -o pid= | wc -l)"
kill -HUP "$(cat gunicorn.pid)"; sleep 2
curl -s --noproxy '*' http://127.0.0.1:38331/po-przeladowaniu; echo
grep -c 'Handling signal: hup' serwer.log
# oczekiwane: pracownikow: 2
# oczekiwane: wsgi /po-przeladowaniu
# oczekiwane: 1
```

Proces główny ma dwóch pracowników (odpowiedź zawiera PID tego, który ją obsłużył). `HUP` uruchamia nowych pracowników z nowym
kodem i dopiero potem zamyka starych — wdrożenie bez przerwy. `TTIN` i `TTOU` dodają i odejmują
pracownika, `TERM` zamyka łagodnie (czeka `--graceful-timeout`), `QUIT` od razu.

### Limit czasu żądania

```bash przepis
cp "$SKILL_DIR/assets/aplikacja.py" .
gunicorn -w 1 -t 2 -b 127.0.0.1:38332 --pid gunicorn.pid aplikacja:wsgi > serwer.log 2>&1 &
trap '[ -s gunicorn.pid ] && kill "$(cat gunicorn.pid)"; wait 2>/dev/null' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38332/ && break; sleep 0.1; done
echo "kod: $(curl -s --noproxy '*' -o /dev/null -w '%{http_code}' http://127.0.0.1:38332/wolno)"
sleep 1; grep -c 'WORKER TIMEOUT' serwer.log
# oczekiwane: kod: 500
# oczekiwane: 1
```

Pracownik `sync` blokuje się na czas żądania; po `-t` sekundach proces główny go zabija
(`[CRITICAL] WORKER TIMEOUT`). Długie operacje (raport, import) przenieś do `celery` zamiast
podnosić `-t`.

### ASGI bez uvicorn i wątki gthread

```bash przepis
cp "$SKILL_DIR/assets/aplikacja.py" .
gunicorn -k asgi -w 1 -b 127.0.0.1:38333 --pid asgi.pid aplikacja:asgi > asgi.log 2>&1 &
gunicorn -k gthread --threads 4 -w 1 -b 127.0.0.1:38334 --pid gthread.pid aplikacja:wsgi > gthread.log 2>&1 &
trap 'for p in asgi.pid gthread.pid; do [ -s $p ] && kill "$(cat $p)"; done; wait 2>/dev/null' EXIT
for port in 38333 38334; do for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:$port/ && break; sleep 0.1; done; done
curl -s --noproxy '*' http://127.0.0.1:38333/async; echo
curl -s --noproxy '*' http://127.0.0.1:38334/watki | cut -d' ' -f1-2
# oczekiwane: asgi /async
# oczekiwane: wsgi /watki
```

Aplikacja ASGI na domyślnym pracowniku `sync` daje 500 i w dzienniku
`TypeError: asgi() missing 1 required positional argument: 'send'`. `-k uvicorn.workers.UvicornWorker`
z dawnych instrukcji nie zadziała w python-web (brak `uvicorn`).

## Produkcja (Django)

```bash
python-web manage.py collectstatic --noinput && python-web manage.py migrate
uv run gunicorn konfig.wsgi:application -b 127.0.0.1:8021 -w 3 --max-requests 1000 \
  --max-requests-jitter 100 --pid /run/projekt/gunicorn.pid --access-logfile - --error-logfile -
```

- Liczba pracowników: na współdzielonym serwerze 2–4; `gthread` z `--threads 4` przy żądaniach
  czekających na bazę lub sieć.
- `--max-requests` z `--max-requests-jitter` odnawia pracowników przeciw wyciekom pamięci, bez
  jednoczesnego restartu wszystkich.
- Za Caddy (`reverse_proxy 127.0.0.1:8021`); `SECURE_PROXY_SSL_HEADER` w Django ustaw tylko, gdy
  gunicorn słucha wyłącznie na 127.0.0.1.
- Jednostka systemd projektu; wdrożenie: `migrate`, potem `systemctl reload` (HUP).
- `--preload` ładuje kod raz przed rozwidleniem (mniej pamięci), ale wtedy `HUP` nie wczytuje
  nowego kodu — potrzebny pełny restart.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 500 i `missing 1 required positional argument: 'send'` | aplikacja ASGI na pracowniku `sync` | `-k asgi` albo `granian` |
| `[CRITICAL] WORKER TIMEOUT` | żądanie dłuższe niż `-t` | praca w `celery`; `gthread`; świadomie `-t` |
| `Connection in use: ('127.0.0.1', 8000)` | domyślny port zajęty | `-b 127.0.0.1:PORT` |
| nowy kod nie działa po `HUP` | `--preload` | pełny restart |
| `ModuleNotFoundError: No module named 'uvicorn'` | brak w python-web | `-k asgi` |
| `ModuleNotFoundError` modułu projektu | python-web bez pakietów projektu | `uv run gunicorn` |
| proces zostaje po próbie | brak zatrzymania | `--pid` i `kill` w `trap` |

## Pliki paczki

- `assets/aplikacja.py` — sięgaj po nią do prób opcji serwera bez frameworka: `wsgi` (ścieżka
  `/wolno` śpi 5 s) i `asgi`, odpowiedź zawiera PID pracownika.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gunicorn` · danaco-id-0274 · plik `SKILL.md`
