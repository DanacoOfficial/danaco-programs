---
name: python-web
description: "python-web: środowisko Python 3.13 z Django 6.1, Wagtail 8, DRF, django-ninja, Celery, gunicorn, granian, WhiteNoise, psycopg i extruct do aplikacji WWW na danaco-nexus. Uczy budowy aplikacji Django gotowej do produkcji: ustawienia ze zmiennych środowiska, model z ograniczeniami, panel, API bez N+1, testy z assertNumQueries, zadania w tle, pliki statyczne, check --deploy bez błędów. Używaj przy zleceniach: aplikacja Django lub Wagtail, API w Pythonie, panel administracyjny, wdrożenie Django, dane strukturalne strony. Mały serwis bez bazy to flask, strona statyczna to hugo, backend bez kodu to pocketbase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-web (manage.py, -m, skrypty); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1100
  program: python-web
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "3.13.15"
---


# python-web — aplikacje Django, Wagtail i pokrewne

## 1. Co jest na serwerze i kiedy po co sięgać

| Polecenie | Co to jest (sprawdzone 02.10.2026) |
|---|---|
| `python-web` | Python 3.13.15 środowiska `/danaco-nexus/danaco-programs/web/python-web/srodowisko` |
| `django-admin` | Django **6.1.1** |
| `wagtail` | Wagtail **8.0** (CMS na Django) |
| `celery` | Celery 5.6.3 (bez klienta `redis` — broker Redis/Valkey nie zadziała) |
| `gunicorn`, `granian` | serwery WSGI (26.2.0) i WSGI/ASGI (2.8.3) |
| `extruct` | 0.18.0 — JSON-LD, Open Graph, microdata ze strony pod adresem URL |
| `flask` | Flask 3.1 z **osobnego** środowiska |

W środowisku są też: DRF 3.18.1, django-ninja 1.7.1, django-filter, django-allauth 65.19,
django-unfold 0.108 (motyw panelu), django-taggit, django-tasks 0.12, WhiteNoise 6.12,
psycopg 3.3.6 (PostgreSQL), Pillow 12.3, openpyxl, translate-toolkit. Nie ma: `redis`, `pytest`,
`pandas`.

Wybór narzędzia:
- **Django** — aplikacja z modelem danych, kontami, panelem i API (CRM, rezerwacje, katalog).
- **Wagtail** — serwis treści, który redagują ludzie (strony, blog, wielojęzyczność, podgląd).
- **django-ninja** — API typowane (Pydantic), automatyczna dokumentacja OpenAPI, mniej kodu;
  **DRF** — gdy projekt już go używa albo potrzebne są jego uprawnienia, paginacje, przeglądarka API.
- **Flask** — mały serwis lub punkt końcowy bez bazy i panelu.
- Gotowy backend bez pisania kodu → `pocketbase`; strona bez logiki → generator statyczny.

**Środowisko `python-web` to narzędzie do prototypu i prób.** Projekt klienta z własnymi
zależnościami ma własne środowisko w katalogu projektu (`uv venv`, `uv pip install -r
requirements.txt`, cache uv w `/danaco-nexus/danaco-cache`) — nie instaluj niczego do `/danaco-nexus/danaco-programs/web/python-web`.

## 2. Zasady dobrej aplikacji Django (kryteria jakości)

1. **Ustawienia ze zmiennych środowiskowych**, jeden plik `settings.py`, bez sekretów w repozytorium.
   `DEBUG` domyślnie wyłączony; `SECRET_KEY` ≥ 50 losowych znaków.
2. **`manage.py check --deploy` bez ostrzeżeń** poza świadomie wyjaśnionymi (np. HSTS preload).
3. **Model pilnuje danych sam**: `CheckConstraint`, `unique`, `on_delete=PROTECT` tam, gdzie
   usunięcie rodzica nie może kasować historii, indeksy na polach filtrowanych. Walidacja w formularzu
   to wygoda, ograniczenie w bazie to gwarancja.
4. **Żadnych zapytań N+1**: listy z kluczami obcymi mają `select_related`/`prefetch_related`,
   a test pilnuje liczby zapytań (`assertNumQueries`).
5. **Migracje w repozytorium i zgodne z modelem**: `makemigrations --check --dry-run` → kod 0.
6. **Testy uruchamiane przed każdą zmianą** (`manage.py test`), w tym ścieżki błędów (ujemna cena,
   brak uprawnień).
7. **Pliki statyczne** zebrane `collectstatic`, z nazwami z hashem i kompresją (WhiteNoise albo Caddy).
8. **Długie operacje poza żądaniem HTTP** (e-maile, PDF, import) — zadania w tle.
9. **PostgreSQL w produkcji**; SQLite tylko do prób i aplikacji jednego użytkownika.
10. Polska lokalizacja: `LANGUAGE_CODE = 'pl'`, `TIME_ZONE = 'Europe/Warsaw'`, `USE_TZ = True`.

## 3. Przepis główny: aplikacja od zera do `check --deploy` (sprawdzone 02.10.2026)

Katalog próby: `$TMPDIR/dj`. Czasy z obciążonego serwera.

### 3.1 Szkielet

```bash
django-admin startproject konfig .
python-web manage.py startapp sklep
```

Django 6.1 generuje w `settings.py` słownik **`MAILERS`** (nowy mechanizm poczty). Dopisanie starego
`EMAIL_BACKEND = …` kończy każde polecenie błędem
`ImproperlyConfigured: Deprecated email settings are not allowed when MAILERS is defined: EMAIL_BACKEND`.
Pocztę konfiguruj w `MAILERS["default"]["BACKEND"]`.

### 3.2 Ustawienia sterowane środowiskiem (dopisz do `settings.py`)

```python
import os
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_HOSTS", "localhost,127.0.0.1").split(",")
# INSTALLED_APPS += ["sklep"]; MIDDLEWARE: "whitenoise.middleware.WhiteNoiseMiddleware" zaraz po SecurityMiddleware
LANGUAGE_CODE, TIME_ZONE = "pl", "Europe/Warsaw"
STATIC_ROOT = BASE_DIR / "static"
STORAGES = {"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"}}
if os.environ.get("DJANGO_DB_URL_HOST"):
    DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql", "NAME": os.environ["DJANGO_DB_NAME"],
        "USER": os.environ["DJANGO_DB_USER"], "HOST": os.environ["DJANGO_DB_URL_HOST"],
        "PORT": os.environ.get("DJANGO_DB_PORT", "5432"), "CONN_MAX_AGE": 60}}
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")   # za Caddy
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS", "0"))   # 0 do czasu pewności HTTPS na wszystkim
    CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]
TASKS = {"default": {"BACKEND": "django.tasks.backends.immediate.ImmediateBackend"}}
```

Hasło bazy: `PASSWORD` z pliku poza repozytorium (`os.environ` z pliku `EnvironmentFile` jednostki
systemd albo `<ZMIENNA>_FILE`).

### 3.3 Model z ograniczeniami, panel, API

```python
# sklep/models.py
class Produkt(models.Model):
    nazwa = models.CharField(max_length=200)
    kategoria = models.ForeignKey(Kategoria, on_delete=models.PROTECT, related_name="produkty")
    cena = models.DecimalField(max_digits=10, decimal_places=2)        # pieniądze: Decimal, nie float
    aktywny = models.BooleanField(default=True, db_index=True)
    class Meta:
        ordering = ["nazwa"]
        constraints = [models.CheckConstraint(condition=models.Q(cena__gte=0), name="cena_nieujemna")]

# sklep/admin.py
@admin.register(Produkt)
class ProduktAdmin(admin.ModelAdmin):
    list_display = ["nazwa", "kategoria", "cena", "aktywny"]
    list_filter = ["aktywny", "kategoria"]; search_fields = ["nazwa"]
    list_select_related = ["kategoria"]                                 # lista panelu bez N+1

# sklep/api.py  (django-ninja; w urls.py: path("api/", api.urls))
api = NinjaAPI(title="Sklep")
class ProduktOut(Schema):
    id: int; nazwa: str; kategoria: str; cena: Decimal
@api.get("/produkty", response=list[ProduktOut])
def produkty(request):
    return [ProduktOut(id=p.id, nazwa=p.nazwa, kategoria=p.kategoria.nazwa, cena=p.cena)
            for p in Produkt.objects.filter(aktywny=True).select_related("kategoria")]
```

W Django 6 `CheckConstraint` przyjmuje `condition=` (dawne `check=`).

### 3.4 Testy, które łapią realne błędy

```python
class ProduktTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        k = Kategoria.objects.create(nazwa="Kawa")
        for i in range(20): Produkt.objects.create(nazwa=f"P{i}", kategoria=k, cena=10 + i)
    def test_api_bez_n_plus_1(self):
        with self.assertNumQueries(1):
            r = self.client.get("/api/produkty")
        self.assertEqual(len(r.json()), 20)
    def test_cena_nieujemna(self):
        with self.assertRaises(IntegrityError):
            Produkt.objects.create(nazwa="X", kategoria=Kategoria.objects.first(), cena=-1)
```

```bash
export DJANGO_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))") DJANGO_DEBUG=1
python-web manage.py makemigrations sklep && python-web manage.py migrate
python-web manage.py test                          # Ran 3 tests in 0.016s — OK (całość 2 s)
python-web manage.py makemigrations --check --dry-run; echo $?   # No changes detected — 0
```

Bez `select_related` ten sam test kończy się `AssertionError: 21 != 1 : 21 queries executed,
1 expected` — 20 produktów = 20 dodatkowych zapytań o kategorię. To najczęstszy problem wydajności
aplikacji Django i test go wykrywa, zanim zobaczy go klient.

### 3.5 Zadania w tle: `django.tasks` (Django 6)

```python
# sklep/tasks.py
from django.tasks import task
@task
def powiadom(produkt_id: int) -> str:
    p = Produkt.objects.get(pk=produkt_id)
    send_mail(f"Nowy produkt: {p.nazwa}", "Dodano produkt.", "sklep@example.com", ["biuro@example.com"])
    return p.nazwa
# wywołanie: wynik = powiadom.enqueue(p.pk); wynik.return_value == "P0"  (test przeszedł)
```

Backend `ImmediateBackend` wykonuje zadanie od razu (testy, rozwój). W produkcji backend z kolejką
w bazie z pakietu `django-tasks` (jest w środowisku; własny proces pracownika). Celery wybieraj przy
zadaniach cyklicznych, wielu kolejkach i dużym ruchu — z brokerem Valkey wymaga pakietu `redis`
w środowisku projektu (sekcja „Celery bez Redis: broker `filesystem://`”).

### 3.6 Tryb produkcyjny: `check --deploy`, statyczne, serwer

```bash
unset DJANGO_DEBUG; export DJANGO_HOSTS=sklep.example.pl,127.0.0.1 DJANGO_HSTS=31536000
python-web manage.py check --deploy
# (mail.E001) MAILERS … development-only email backend   ← ustaw SMTP w MAILERS
# (security.W005) SECURE_HSTS_INCLUDE_SUBDOMAINS          ← świadoma decyzja o subdomenach
# (security.W021) SECURE_HSTS_PRELOAD                     ← tylko gdy domena idzie na listę preload
python-web manage.py collectstatic --noinput        # 130 plików skopiowanych, 390 przetworzonych, 5,2 MB
gunicorn konfig.wsgi:application --bind 127.0.0.1:18020 --workers 2 --access-logfile -
```

Wyniki (`curl`):
- bez nagłówka proxy każde żądanie → **301** na `https://…` (`SECURE_SSL_REDIRECT`); za Caddy
  nagłówek `X-Forwarded-Proto: https` jest ustawiany, a `SECURE_PROXY_SSL_HEADER` mu ufa — **ufaj mu
  tylko, gdy aplikacja słucha wyłącznie na 127.0.0.1**;
- z `X-Forwarded-Proto: https`: `/api/produkty` 200 + `Strict-Transport-Security: max-age=31536000`,
  `/admin/` 302 na logowanie z `Cache-Control: no-store`, `/static/admin/css/base.css` 200 z
  `Content-Encoding: gzip` (WhiteNoise serwuje `.gz`, pliki z hashem w nazwie dostają długi cache).

Na tej samej konfiguracji przed zmianami `check --deploy` zgłaszał 8 problemów (W004 HSTS, W008
SSL redirect, W009 słaby `SECRET_KEY` `django-insecure-…`, W012/W016 ciasteczka, W018 `DEBUG`,
W020 puste `ALLOWED_HOSTS`, E001 poczta).

## 4. Serwowanie: gunicorn czy granian

| | gunicorn 26 | granian 2.8 |
|---|---|---|
| protokoły | WSGI | WSGI, ASGI (`asgi`, `asginl` bez Lifespan), RSGI |
| kiedy | klasyczny Django, sprawdzony | widoki `async`, WebSocket (Channels), mniej pamięci |
| procesy | `--workers N` (2–4 na współdzielonym serwerze) | `--workers N`, `--blocking-threads`, `--backpressure` |
| zatrzymanie | PID z `--pid PLIK` | PID główny z logu: `Starting granian (main PID: …)` |

```bash
granian --interface asginl konfig.asgi:application --host 127.0.0.1 --port 18022 --workers 2
# [INFO] Starting granian (main PID: 3204976) … Spawning worker-1 … worker-2   → /api/produkty 200
```

Pułapki sprawdzone: `ss -ltnp` pokazuje PID **pracownika**, nie procesu głównego — zatrzymuj PID
główny z logu. Domyślny granian startuje z bardzo wysoką pulą wątków blokujących (ostrzeżenie w
logu) — ustaw `--blocking-threads` świadomie. `asgi` na projekcie ze `startproject` wypisuje
`ASGI Lifespan errored` — użyj `asginl`.

Produkcja: proces za `caddy` (`reverse_proxy 127.0.0.1:PORT`), jednostka systemd projektu,
`collectstatic` przy każdym wdrożeniu, `migrate` przed restartem procesu.

## 5. Przepisy uzupełniające

### 5.1 PostgreSQL w klastrze próbnym (sprawdzone 02.10.2026)

```bash
W=$TMPDIR/pg; mkdir -p $W
initdb -D $W/dane -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >/dev/null
pg_ctl -D $W/dane -l $W/log.txt -o "-p 18021 -k $W -c listen_addresses=127.0.0.1" -w start
createuser -h 127.0.0.1 -p 18021 -U postgres --createdb sklep && createdb -h 127.0.0.1 -p 18021 -U sklep sklep
DJANGO_DB_URL_HOST=127.0.0.1 DJANGO_DB_PORT=18021 DJANGO_DB_NAME=sklep DJANGO_DB_USER=sklep python-web manage.py migrate
# 0,9 s; testy na PostgreSQL 18.0: OK; connection.vendor → postgresql
pg_ctl -D $W/dane stop -m fast; rm -r $W
```

Rola z `--createdb` potrzebna, bo `manage.py test` tworzy bazę `test_sklep`. Testuj na tym samym
silniku co produkcja — SQLite przepuszcza rzeczy, których PostgreSQL nie przepuści (typy, długości
pól, sortowanie polskich znaków).

### 5.2 Wagtail — szkielet serwisu treści

```bash
wagtail start serwis && cd serwis && python-web manage.py migrate
gunicorn serwis.wsgi:application --bind 127.0.0.1:18023      # / → 200 (strona powitalna)
```

Typy stron to klasy dziedziczące po `wagtail.models.Page` z `content_panels`; panel redakcyjny
pod `/admin/`. Szczegóły modelu stron, StreamField i DRF: `references/architektura-i-wdrozenie.md`.

### 5.3 Celery bez Redis: broker `filesystem://`

```python
app.conf.broker_url = "filesystem://"
app.conf.broker_transport_options = {"data_folder_in": "kolejka", "data_folder_out": "kolejka",
                                     "data_folder_processed": "processed"}
app.conf.result_backend = "file://results"
```

`celery -A zadania worker --pool=solo` + `dodaj.delay(3, 4).get(timeout=10)` → `7`. Oba foldery
muszą wskazywać **ten sam** katalog — przy różnych wiadomości trafiają do `out/`, a pracownik czyta
`in/` i `.get()` kończy się przekroczeniem czasu. Broker `redis://` w tym środowisku daje
`AttributeError: 'NoneType' object has no attribute 'Redis'` (brak pakietu `redis`).

### 5.4 Konto administratora bez pytań

```bash
DJANGO_SUPERUSER_PASSWORD="$(cat haslo.txt)" python-web manage.py createsuperuser --noinput \
  --username admin --email admin@example.com
```

Hasło tylko ze zmiennej `DJANGO_SUPERUSER_PASSWORD`, nie z argumentu (widać je w `ps`).

### 5.5 extruct — dane strukturalne strony

```bash
extruct https://strona.pl/produkt --syntaxes json-ld
python3 -m http.server 18024 --bind 127.0.0.1 -d dist &  extruct http://127.0.0.1:18024/strona.html
```

Zwraca `json-ld`, `opengraph`, `microdata`, `rdfa`, `microformat`. Przyjmuje **tylko adres URL** —
ścieżka pliku daje `MissingSchema: No scheme supplied`, więc pliki lokalne wystaw serwerem.
Sprawdzaj: typ (`Product`, `Organization`, `FAQPage`), wymagane pola (`name`, `offers.price`,
`priceCurrency`), zgodność ceny z treścią strony. Szerszy audyt SEO: skill `seo-tresc`.

### 5.6 Flask

```bash
flask --app app run --debug --port 18025      # tylko 127.0.0.1; debugger z przeglądarki = wykonanie kodu
flask --app app routes
```

Bez `--app` (albo `app.py`/`wsgi.py` w katalogu) — „Could not locate a Flask application”.
Produkcja: `gunicorn app:app`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'django'` | systemowy `python3` | `python-web manage.py …` albo środowisko projektu |
| `Deprecated email settings are not allowed when MAILERS is defined` | `EMAIL_BACKEND` w Django 6.1 | konfiguruj `MAILERS` |
| `KeyError: 'DJANGO_SECRET_KEY'` | zmienna nieustawiona | ustaw w środowisku procesu/jednostki |
| `AssertionError: 21 != 1 : 21 queries executed` | N+1 na kluczu obcym | `select_related` / `prefetch_related` |
| każde żądanie 301 na https w testach lokalnych | `SECURE_SSL_REDIRECT` bez proxy | `-H 'X-Forwarded-Proto: https'` albo `DJANGO_DEBUG=1` |
| `DisallowedHost` / 400 | host spoza `ALLOWED_HOSTS` | dopisz domenę |
| CSRF 403 na formularzu za HTTPS | brak `CSRF_TRUSTED_ORIGINS` | `https://domena` w liście |
| style panelu nie ładują się przy `DEBUG=False` | brak `collectstatic`/WhiteNoise | przepis 3.6 |
| `IntegrityError … cena_nieujemna` | ograniczenie w bazie zadziałało | to poprawne zachowanie — obsłuż w formularzu |
| `.get()` Celery wisi | różne `data_folder_in/out` | ten sam katalog |
| po `kill` serwer granian wciąż odpowiada lub znika nieprzewidywalnie | zabity pracownik zamiast głównego procesu | PID główny z logu |

## 7. Weryfikacja przed oddaniem

```bash
python-web manage.py check --deploy          # tylko świadomie wyjaśnione ostrzeżenia
python-web manage.py makemigrations --check --dry-run
python-web manage.py test                    # na PostgreSQL, jak produkcja
curl -s -o /dev/null -w '%{http_code}\n' -H 'X-Forwarded-Proto: https' http://127.0.0.1:PORT/
```

Do tego: `vnu` na wyrenderowanych stronach, `playwright-mcp` na formularzach, `lychee` na linkach,
`bandit`/`semgrep` (jeśli są w projekcie) na kodzie.

## 8. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `caddy` | TLS i `reverse_proxy` przed gunicorn/granian |
| PostgreSQL (`initdb`, `pg_ctl`, `psql`) | baza produkcyjna i próbna (5.1) |
| `valkey-server` | broker/cache — tylko ze środowiskiem projektu z pakietem `redis` |
| `vnu`, `playwright-mcp`, `lychee` | kontrola wygenerowanych stron |
| `seo-tresc`, `extruct` | dane strukturalne i treść |

## 9. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/architektura-i-wdrozenie.md` | model stron Wagtail, DRF obok widoków HTML, różnice próby i produkcji, Celery, gunicorn kontra granian |
| `scripts/szkielet-django.sh` | nowa aplikacja Django: sklep z modelem, panelem, API i testami w jednym uruchomieniu |
| `scripts/kontrola-wdrozenia.sh` | przed oddaniem: check, migracje, testy i liczba ostrzeżeń `check --deploy` |

## 10. Przepisy uruchamiane

### Wersje środowiska

```bash przepis
python-web --version
python-web -m django --version
# oczekiwane: Python 3.13
# oczekiwane: 6.1
```

### Szkielet aplikacji ze sprawdzeniem testów i migracji

```bash przepis
export DJANGO_SECRET_KEY=$(python3 -c "import secrets;print(secrets.token_urlsafe(50))") DJANGO_DEBUG=1
bash $SKILL_DIR/scripts/szkielet-django.sh >/dev/null 2>&1
python-web manage.py test 2>&1 | grep -E '^(OK|FAILED)'
python-web manage.py makemigrations --check --dry-run
# oczekiwane: OK
# oczekiwane: No changes detected
# limit: 240
```

### Kontrola wdrożenia: tylko świadome ostrzeżenia

```bash przepis
bash $SKILL_DIR/scripts/szkielet-django.sh >/dev/null 2>&1
DJANGO_SECRET_KEY=$(python3 -c "import secrets;print(secrets.token_urlsafe(50))") bash $SKILL_DIR/scripts/kontrola-wdrozenia.sh . | tail -1
# oczekiwane: ostrzeżenia deploy:
# limit: 240
```

### extruct na lokalnej stronie z danymi JSON-LD

```bash przepis
cat > s.html <<'EOF'
<html><head><script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"Kawa","offers":{"@type":"Offer","price":"29.90","priceCurrency":"PLN"}}</script></head><body>x</body></html>
EOF
python-web -c 'import extruct; print(extruct.extract(open("s.html").read(), syntaxes=["json-ld"])["json-ld"][0]["offers"]["price"])'
# oczekiwane: 29.90
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-web` · danaco-id-1100 · plik `SKILL.md`
