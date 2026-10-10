---
name: celery
description: "Uruchamia kolejkę zadań w tle dla aplikacji Pythona (Celery 5.6.3 w środowisku python-web z Django 6.1): pracownik worker, harmonogram beat, wywołanie zadania z wiersza poleceń, ponawianie z odstępem, podgląd pracowników inspect i zdalne zatrzymanie. Używaj zawsze, gdy aplikacja Django lub Flask ma wysyłać e-maile, generować raporty albo przetwarzać pliki poza żądaniem HTTP, potrzebne są zadania cykliczne, trzeba sprawdzić, czy pracownicy żyją i co robią, albo zaprojektować ponawianie zadań zależnych od zewnętrznych usług."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0255
  program: celery
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "5.6.3"
---

# celery

Celery to rozproszona kolejka zadań: aplikacja wrzuca zadanie do brokera (`zadanie.delay(…)`),
pracownik (`celery worker`) je wykonuje, wynik trafia do magazynu wyników, a `celery beat` wrzuca
zadania cykliczne według harmonogramu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `celery` → nakładka uruchamiająca `/danaco-nexus/danaco-programs/web/python-web/srodowisko/bin/celery` |
| wersja | celery 5.6.3 (recovery), kombu 5.6.2, Python 3.13.15 |
| interpreter tego środowiska | `python-web` (Django 6.1, django-tasks, psycopg 3) |
| brokery | `filesystem://` i `memory://` działają od razu; `redis://` — **brak pakietu `redis`** (`'NoneType' object has no attribute 'Redis'`); AMQP przez `rabbitmq-server` |
| serwery kolejki do uruchomienia | `valkey-server`, `rabbitmq-server` (na wolnym porcie, na czas projektu) |

Środowisko python-web nie zna pakietów projektu klienta. Projekt z własnymi zależnościami (w tym
`redis`) uruchamiaj z jego środowiska: `uv run celery -A projekt worker …`.

Kiedy co innego: proste zadania w tle w Django 6 bez osobnej infrastruktury — `django.tasks`
z backendem `django-tasks` (kolejka w bazie); jednorazowe zadanie o stałej porze — timer systemd;
wiele niezależnych poleceń powłoki — `parallel`; strumienie i komunikaty między usługami —
`nats-server` albo `rabbitmq-server` bez Celery.

## Przepisy

Wszystkie przepisy korzystają z `assets/zadania.py` (broker i wyniki w katalogach, bez serwera).

### Pracownik, zadanie i wynik

```bash przepis
# opcja-spoza-pomocy: --pool — celery worker --help
# opcja-spoza-pomocy: --concurrency — celery worker --help
cp "$SKILL_DIR/assets/zadania.py" . && mkdir -p kolejka przetworzone wyniki
celery -A zadania worker --pool=solo --concurrency=1 -l WARNING > worker.log 2>&1 & w=$!
trap 'kill $w 2>/dev/null; wait $w 2>/dev/null' EXIT
python-web -c 'from zadania import dodaj; print("wynik:", dodaj.delay(3, 4).get(timeout=60))'
# oczekiwane: wynik: 7
```

`.get()` w kodzie aplikacji blokuje proces — w widoku Django zapisz `id` zadania i sprawdzaj
`AsyncResult(id).state` później.

### Wywołanie z wiersza poleceń i podgląd pracowników

```bash przepis
cp "$SKILL_DIR/assets/zadania.py" . && mkdir -p kolejka przetworzone wyniki
celery -A zadania worker --pool=solo -l WARNING > worker.log 2>&1 & w=$!
trap 'kill $w 2>/dev/null; wait $w 2>/dev/null' EXIT
# opcja-spoza-pomocy: --timeout — celery inspect --help
# opcja-spoza-pomocy: --args — celery call --help
for _ in $(seq 30); do celery -A zadania inspect ping --timeout 2 > ping.txt 2>&1 && break; done
tail -1 ping.txt
id=$(celery -A zadania call zadania.dodaj --args='[2, 5]')
for _ in $(seq 60); do [ -s "wyniki/celery-task-meta-$id" ] && break; sleep 0.5; done
python-web -c "import json; print('status:', json.load(open('wyniki/celery-task-meta-$id'))['status'])"
# oczekiwane: 1 node online.
# oczekiwane: status: SUCCESS
```

`inspect ping`, `inspect active`, `inspect registered` i `control shutdown` działają przez broker,
więc podgląd wymaga tego samego `-A` i brokera co pracownik.

### Ponawianie z odstępem

```bash przepis
cp "$SKILL_DIR/assets/zadania.py" . && mkdir -p kolejka przetworzone wyniki
celery -A zadania worker --pool=solo -l INFO > worker.log 2>&1 & w=$!
trap 'kill $w 2>/dev/null; wait $w 2>/dev/null' EXIT
python-web -c 'from zadania import pobierz; print(pobierz.delay("https://example.pl").get(timeout=60))'
grep -c 'retry: Retry in' worker.log
# oczekiwane: pobrano https://example.pl po 1 ponowieniu
# oczekiwane: 1
```

`autoretry_for=(ConnectionError,)`, `retry_backoff=True`, `max_retries=3` ponawiają zadanie
z rosnącym odstępem tylko dla wskazanych wyjątków. Zadanie ponawiane musi być idempotentne —
ponowny e-mail albo podwójne obciążenie karty to typowy skutek ponowienia bez tej zasady.

### Harmonogram beat

```bash przepis
cp "$SKILL_DIR/assets/zadania.py" . && mkdir -p kolejka przetworzone wyniki
celery -A zadania worker --pool=solo -l INFO > worker.log 2>&1 & w=$!
trap 'kill $w 2>/dev/null; wait $w 2>/dev/null' EXIT
timeout 7 celery -A zadania beat -s beat-harmonogram -l INFO > beat.log 2>&1 || true
sleep 2
[ "$(grep -c 'Sending due task raport-co-2-sekundy' beat.log)" -ge 2 ] && echo "beat wysyla"
grep -q "raport gotowy" worker.log && echo "pracownik wykonal"
# oczekiwane: beat wysyla
# oczekiwane: pracownik wykonal
```

Beat uruchamiaj w **jednym** egzemplarzu (dwa beaty dublują każde zadanie); `-s` wskazuje plik
stanu harmonogramu w katalogu projektu. Harmonogram w kodzie: `app.conf.beat_schedule`
(`schedule` w sekundach albo `crontab(minute=0, hour=3)`).

## Produkcja

```bash
uv run celery -A projekt worker -l INFO --concurrency 2 --max-tasks-per-child 200 -n praca@%h
uv run celery -A projekt beat -l INFO -s /srv/projekt/beat-harmonogram
```

- Broker: Valkey (`redis://127.0.0.1:PORT/0`, pakiet `redis` w środowisku projektu) albo
  RabbitMQ (`amqp://`). `filesystem://` tylko do prób i pojedynczej maszyny.
- Pracownik i beat jako osobne jednostki systemd projektu; `TERM` daje ciepłe zatrzymanie
  (dokończenie bieżących zadań).
- Na współdzielonym serwerze `--concurrency` 2–4; `--max-tasks-per-child` ogranicza wycieki pamięci.
- Django: `app.config_from_object("django.conf:settings", namespace="CELERY")` i
  `app.autodiscover_tasks()` w `projekt/celery.py`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `'NoneType' object has no attribute 'Redis'` | brak pakietu `redis` w python-web | `uv run celery` w środowisku projektu z `redis` |
| `.get()` wisi do przekroczenia czasu | pracownik nie działa albo inne foldery `data_folder_in/out` | `inspect ping`; ten sam katalog in/out |
| `ImportError` przy `-A projekt` | środowisko bez pakietów projektu | `uv run celery` |
| zadania cykliczne podwójnie | dwa procesy beat | jeden beat |
| `No hostname was supplied` w dzienniku | broker plikowy bez hosta | ostrzeżenie nieszkodliwe |
| pracownik zostaje po próbie | proces bez końca | `kill` w `trap`, w produkcji systemd |

## Pliki paczki

- `assets/zadania.py` — sięgaj po niego do prób składni Celery bez serwera kolejki: zadanie
  zwykłe, ponawiane z odstępem i cykliczne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `celery` · danaco-id-0255 · plik `SKILL.md`
