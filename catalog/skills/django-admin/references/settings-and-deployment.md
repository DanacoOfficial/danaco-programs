---
skill: django-admin
danaco-id: danaco-id-1076
program: django-admin
plik: references/settings-and-deployment.md
temat: "Ustawienia produkcyjne Django 6.1: zmienne środowiskowe, poczta MAILERS, WhiteNoise, PostgreSQL, zadania w tle, serwer za Caddy"
---

# Ustawienia produkcyjne i wdrożenie aplikacji Django

Kiedy czytać ten plik: gdy aplikacja ze szkieletu ma trafić do klienta — trzeba sterować
ustawieniami zmiennymi środowiskowymi, zejść z `check --deploy` do zera błędów, podać pliki
statyczne, przejść na PostgreSQL i uruchomić serwer aplikacji za Caddy. Wszystko poniżej
sprawdzono 10.10.2026 na Django 6.1.1 ze środowiska `python-web`.

## Kryteria dobrej aplikacji

1. Jeden `settings.py` sterowany zmiennymi środowiskowymi; sekretów nie ma w repozytorium.
   `DEBUG` domyślnie wyłączony w produkcji, `SECRET_KEY` co najmniej 50 losowych znaków.
2. `check --deploy` bez błędów; pozostałe ostrzeżenia są świadomą decyzją (np. W021 HSTS preload).
3. Model pilnuje danych sam: `CheckConstraint`, `unique`, `on_delete=PROTECT` tam, gdzie
   usunięcie rodzica nie może kasować historii, `db_index` na polach filtrowanych. Walidacja
   w formularzu to wygoda, ograniczenie w bazie to gwarancja.
4. Listy z kluczami obcymi mają `select_related` albo `prefetch_related`, a test pilnuje liczby
   zapytań (`assertNumQueries`).
5. Migracje w repozytorium i zgodne z modelem (`makemigrations --check --dry-run` → 0).
6. Długie operacje (e-mail, PDF, import) poza żądaniem HTTP — zadania w tle.
7. PostgreSQL w produkcji i w testach; SQLite przepuszcza rzeczy, których PostgreSQL nie
   przepuści (typy, długości pól, sortowanie polskich znaków).
8. Polska lokalizacja: `LANGUAGE_CODE = "pl"`, `TIME_ZONE = "Europe/Warsaw"`, `USE_TZ = True`.

## Ustawienia sterowane środowiskiem

Dopisz na końcu `settings.py` wygenerowanego przez `startproject` gotowy fragment
`scripts/ustawienia-produkcyjne.py` z paczki:

```bash
cat "$SKILL_DIR/scripts/ustawienia-produkcyjne.py" >> konfig/settings.py
export DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_HOSTS=sklep.example.pl,127.0.0.1      # DJANGO_DEBUG=1 tylko przy pracy lokalnej
```

Fragment ustawia: `SECRET_KEY`, `DEBUG` i `ALLOWED_HOSTS` ze zmiennych, WhiteNoise zaraz po
`SecurityMiddleware`, `STORAGES` z kompresją i hashem w nazwach, SMTP w `MAILERS`, PostgreSQL
przy ustawionym `DJANGO_DB_HOST` (`DJANGO_DB_NAME`, `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD`,
`DJANGO_DB_PORT`), nagłówki bezpieczeństwa i HSTS poza trybem `DEBUG` oraz `TASKS`.

Dlaczego tak:

- **Poczta tylko w `MAILERS`.** Django 6.1 odrzuca stare `EMAIL_BACKEND`, `EMAIL_HOST` przy
  zdefiniowanym `MAILERS`. Login i hasło SMTP idą do `OPTIONS` (`username`, `password`).
  Wygenerowany `MAILERS` z backendem `console` daje w `check --deploy` błąd `mail.E001`.
- **`SECURE_PROXY_SSL_HEADER` ufa nagłówkowi `X-Forwarded-Proto`** — ustawiaj go tylko wtedy,
  gdy aplikacja słucha wyłącznie na 127.0.0.1 za Caddy; inaczej klient sam podrobi „https”.
- **HSTS** włączaj, gdy cała domena (z subdomenami przy `INCLUDE_SUBDOMAINS`) działa po HTTPS;
  przeglądarka zapamiętuje go na `max-age` i wycofanie trwa tyle samo.
- Hasło bazy podawaj przez `EnvironmentFile` jednostki systemd (plik 0600 poza repozytorium).

Wynik na projekcie ze skryptu paczki: przed zmianami `check --deploy` zgłasza 8 problemów
(E001 poczta, W004 HSTS, W008 przekierowanie SSL, W009 słaby `SECRET_KEY`, W012 i W016
ciasteczka, W018 `DEBUG`, W020 puste `ALLOWED_HOSTS`) i kończy się kodem 1; po zmianach zostaje
tylko W021 (preload) i kod 0.

## Pliki statyczne

```bash
python-web manage.py collectstatic --noinput
# 130 static files copied to '…/static', 390 post-processed.
```

WhiteNoise serwuje pliki z hashem w nazwie z długim czasem w pamięci przeglądarki i wersje `.gz`
(`Content-Encoding: gzip` przy `Accept-Encoding: gzip`). Bez `collectstatic` przy
`DEBUG=False` panel traci style, a `CompressedManifestStaticFilesStorage` przerywa renderowanie
szablonu, który odwołuje się do pliku spoza manifestu.

## Serwer aplikacji

```bash
gunicorn konfig.wsgi:application --bind 127.0.0.1:18731 --workers 2 --pid gunicorn.pid &
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18731/produkty/                         # 301
curl -s -D- -o /dev/null -H 'X-Forwarded-Proto: https' http://127.0.0.1:18731/produkty/ | head -1  # 200
kill "$(cat gunicorn.pid)"
```

- Bez nagłówka proxy każde żądanie dostaje 301 na `https://` (`SECURE_SSL_REDIRECT`); w testach
  lokalnych dodaj `-H 'X-Forwarded-Proto: https'` albo ustaw `DJANGO_DEBUG=1`.
- **gunicorn** — klasyczna aplikacja WSGI; **granian** (`--interface asginl`) — widoki `async`,
  WebSocket, mniej pamięci. Oba są osobnymi programami katalogu z własnymi skillami.
- Produkcja: proces na 127.0.0.1 za `caddy` (`reverse_proxy 127.0.0.1:PORT`), jednostka systemd
  projektu, przy każdym wdrożeniu `migrate` przed restartem i `collectstatic`.

## PostgreSQL w klastrze próbnym

```bash
W=$TMPDIR/pg; mkdir -p "$W"
initdb -D "$W/dane" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >/dev/null
pg_ctl -D "$W/dane" -l "$W/log.txt" -o "-p 18021 -k $W -c listen_addresses=127.0.0.1" -w start
createuser -h 127.0.0.1 -p 18021 -U postgres --createdb sklep
createdb -h 127.0.0.1 -p 18021 -U sklep sklep
DJANGO_DB_HOST=127.0.0.1 DJANGO_DB_PORT=18021 DJANGO_DB_NAME=sklep DJANGO_DB_USER=sklep \
  python-web manage.py migrate
pg_ctl -D "$W/dane" stop -m fast
```

Rola potrzebuje `--createdb`, bo `manage.py test` tworzy bazę `test_sklep`. Sterownik psycopg 3
jest w środowisku `python-web`.

## Zadania w tle

Django 6 ma wbudowane `django.tasks`:

```python
from django.tasks import task

@task
def powiadom(produkt_id: int) -> str:
    p = Produkt.objects.get(pk=produkt_id)
    send_mail(f"Nowy produkt: {p.nazwa}", "Dodano produkt.", "sklep@example.com", ["biuro@example.com"])
    return p.nazwa

wynik = powiadom.enqueue(p.pk)     # z ImmediateBackend: wynik.return_value == p.nazwa
```

`ImmediateBackend` wykonuje zadanie od razu (testy, rozwój). W produkcji użyj backendu z kolejką
w bazie z pakietu `django-tasks` (jest w środowisku; osobny proces pracownika). Celery wybieraj
przy zadaniach cyklicznych, wielu kolejkach i dużym ruchu; broker Valkey wymaga pakietu `redis`,
którego środowisko `python-web` nie ma — dodaj go w środowisku projektu.

## API: django-ninja albo DRF

- **django-ninja** — typowane schematy (Pydantic), dokumentacja OpenAPI pod `/api/docs`, mniej kodu.
- **DRF** — gdy projekt już go używa albo potrzebne są jego uprawnienia, paginacje i przeglądarka API.

```python
from decimal import Decimal
from ninja import NinjaAPI, Schema
api = NinjaAPI(title="Sklep")          # w urls.py: path("api/", api.urls)

class ProduktOut(Schema):
    id: int
    nazwa: str
    cena: Decimal

@api.get("/produkty", response=list[ProduktOut])
def produkty(request):
    return Produkt.objects.filter(aktywny=True).select_related("kategoria")
```

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ImportError: Couldn't import Django` | `./manage.py` albo `python3` systemowy | `python-web manage.py …` |
| `Deprecated email settings are not allowed when MAILERS is defined` | `EMAIL_BACKEND` w 6.1 | konfiguracja w `MAILERS` |
| `KeyError: 'DJANGO_SECRET_KEY'` | zmienna nieustawiona | ustaw w środowisku procesu lub jednostki |
| `AssertionError: 21 != 1 : 21 queries executed` | N+1 na kluczu obcym | `select_related` / `prefetch_related` |
| każde żądanie 301 na https lokalnie | `SECURE_SSL_REDIRECT` bez proxy | nagłówek `X-Forwarded-Proto: https` |
| 400 `DisallowedHost` | host spoza `ALLOWED_HOSTS` | dopisz domenę |
| 403 CSRF na formularzu za HTTPS | brak `CSRF_TRUSTED_ORIGINS` | `https://domena` w liście |
| `TypeError: … unexpected keyword argument 'check'` | stary zapis `CheckConstraint` | `condition=` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `django-admin` · danaco-id-1076 · plik `references/settings-and-deployment.md`
