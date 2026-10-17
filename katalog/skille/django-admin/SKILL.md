---
name: django-admin
description: "Zakłada projekt i aplikację Django 6.1 (startproject, startapp, szablony projektu) i wykonuje polecenia zarządzania: migracje, kontrolę migracji, testy, check --deploy, serwer podglądu, konto administratora. Używaj zawsze, gdy zadanie brzmi: nowa aplikacja webowa w Pythonie z bazą danych, panel administracyjny, CRM, rezerwacje, katalog produktów, API w Django, przygotuj Django do wdrożenia, napraw migracje albo ostrzeżenia check --deploy, także gdy użytkownik pisze tylko „Django” albo „manage.py”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1076
  program: django-admin
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "6.1.1"
---

# django-admin — projekty i polecenia zarządzania Django

`django-admin` to polecenie Django 6.1.1 ze wspólnego środowiska `python-web` (Python 3.13).
Zakłada szkielet projektu i aplikacji, a w istniejącym projekcie wykonuje te same polecenia co
`manage.py` (migracje, testy, kontrole, serwer podglądu). W środowisku są gotowe dodatki: DRF,
django-ninja, django-allauth, django-unfold, WhiteNoise, psycopg 3, django-tasks.

## Kiedy django-admin, a kiedy inny program

- **django-admin** — aplikacja z własnym modelem danych, kontami, panelem i API (CRM, rezerwacje,
  katalog, system zgłoszeń).
- **wagtail** — serwis treści redagowany przez ludzi (drzewo stron, podgląd, wersje, wielojęzyczność);
  to też Django, ale z gotowym panelem redakcyjnym.
- **python-web** — interpreter środowiska: uruchamia `manage.py` i skrypty; sam niczego nie zakłada.
- **pocketbase** — gotowy backend z bazą i panelem bez pisania kodu; **odoo** — ERP z modułami.
- **laravel**, **symfony** (PHP), **rails** (Ruby) — gdy projekt klienta jest w tych językach.
- Strona bez logiki serwera — generator statyczny (`zola`, `hugo`).

## Zasady pracy

1. **`manage.py` uruchamiaj przez `python-web manage.py …`.** Wygenerowany plik ma
   `#!/usr/bin/env python`, więc `./manage.py` i `python3 manage.py` sięgają po systemowego Pythona
   i kończą się `ImportError: Couldn't import Django`. Poza katalogiem projektu działa
   `django-admin <polecenie> --settings konfig.settings --pythonpath <katalog>`.
2. **Nie instaluj nic do środowiska `python-web`** — jest wspólne i należy do katalogu programów.
   Projekt klienta z własnymi zależnościami dostaje środowisko w katalogu projektu
   (`uv venv`, `uv pip install -r requirements.txt`), a `django-admin` służy wtedy do szkieletu.
3. **Pocztę konfiguruj w `MAILERS`.** Django 6.1 generuje w `settings.py` słownik `MAILERS`;
   dopisanie starego `EMAIL_BACKEND` przerywa każde polecenie błędem `ImproperlyConfigured:
   Deprecated email settings are not allowed when MAILERS is defined`.
4. **Kontrole jakości mają kody wyjścia**: `makemigrations --check --dry-run` (1 = model niezgodny
   z migracjami), `test` (testy z `assertNumQueries` łapią N+1), `check --deploy` (1, gdy jest błąd
   E…). Używaj kodów w skryptach, nie czytaj wyjścia na oko.
5. **Serwer podglądu tylko na 127.0.0.1 i z `--noreload`** w tle; po sprawdzeniu zabij proces.
   Do produkcji `runserver` się nie nadaje (gunicorn albo granian za Caddy).

## Przepisy

Szkielet projektu z aplikacją (skrypt dopisuje model z ograniczeniem w bazie, panel, widok JSON
i testy), migracje i testy:

```bash przepis
sh "$SKILL_DIR/scripts/django-projekt.sh" sklep
cd sklep
python-web manage.py migrate -v 0
python-web manage.py test 2>&1 | grep -E '^(Ran|OK)'
# oczekiwane: Ran 2 tests
# oczekiwane: OK
```

Kontrola migracji: zmiana modelu bez `makemigrations` daje kod 1 — tak samo w CI:

```bash przepis
sh "$SKILL_DIR/scripts/django-projekt.sh" sklep >/dev/null
cd sklep
python-web manage.py makemigrations --check --dry-run && echo "migracje zgodne"
sed -i 's/default=True, db_index=True/default=False, db_index=True/' sklep/models.py
if python-web manage.py makemigrations --check --dry-run >wynik.txt; then echo "zgodne"; else echo "kod $?"; fi
grep -o 'Alter field aktywny on produkt' wynik.txt
# oczekiwane: migracje zgodne
# oczekiwane: kod 1
# oczekiwane: Alter field aktywny on produkt
```

Test wykrywa zapytania N+1 — bez `select_related` lista 20 produktów robi 21 zapytań:

```bash przepis
sh "$SKILL_DIR/scripts/django-projekt.sh" sklep >/dev/null
cd sklep
sed -i 's/.select_related("kategoria")//' sklep/views.py
if python-web manage.py test >wynik.txt 2>&1; then echo "testy przeszły"; else echo "testy: kod $?"; fi
grep -o '21 queries executed, 1 expected' wynik.txt
# oczekiwane: testy: kod 1
# oczekiwane: 21 queries executed, 1 expected
```

Kontrola przed wdrożeniem na świeżym projekcie — błąd poczty E001 i ostrzeżenia bezpieczeństwa:

```bash przepis
django-admin startproject konfig .
if python-web manage.py check --deploy >wynik.txt 2>&1; then echo "bez błędów"; else echo "kod $?"; fi
grep -oE '\((mail\.E001|security\.W018|security\.W009)\)' wynik.txt | sort | tr '\n' ' '
# oczekiwane: kod 1
# oczekiwane: (mail.E001) (security.W009) (security.W018)
```

Te same kontrole po dopisaniu fragmentu ustawień produkcyjnych z paczki — zostaje tylko świadome
ostrzeżenie W021 (HSTS preload) i kod 0:

```bash przepis
django-admin startproject konfig .
cat "$SKILL_DIR/scripts/ustawienia-produkcyjne.py" >> konfig/settings.py
export DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_HOSTS=sklep.example.pl
python-web manage.py check --deploy 2>&1 | grep -E 'W021|identified'
python-web manage.py collectstatic --noinput | grep -o 'post-processed'
# oczekiwane: (security.W021)
# oczekiwane: identified 1 issue
# oczekiwane: post-processed
```

Serwer podglądu w tle poza katalogiem projektu (`--settings`, `--pythonpath`), sprawdzenie
`curl` i zatrzymanie:

```bash przepis
sh "$SKILL_DIR/scripts/django-projekt.sh" sklep >/dev/null
python-web sklep/manage.py migrate -v 0
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
django-admin runserver "127.0.0.1:$PORT" --noreload --settings konfig.settings --pythonpath sklep >serwer.log 2>&1 &
SERWER=$!
for i in $(seq 50); do curl -s -o /dev/null "http://127.0.0.1:$PORT/produkty/" && break; sleep 0.2; done
curl -s -o /dev/null -w 'panel: %{http_code}\n' "http://127.0.0.1:$PORT/admin/"
curl -s "http://127.0.0.1:$PORT/produkty/"; echo
kill "$SERWER"
# oczekiwane: panel: 302
# oczekiwane: []
```

Konto administratora bez pytań (hasło ze zmiennej, nie z argumentu — argument widać w `ps`):

```bash
DJANGO_SUPERUSER_PASSWORD="$(cat haslo.txt)" python-web manage.py createsuperuser --noinput \
  --username admin --email admin@example.com
```

## Polecenia używane na co dzień

| Polecenie | Działanie |
|---|---|
| `django-admin startproject konfig .` | projekt w bieżącym katalogu (bez kropki: podkatalog `konfig/konfig`) |
| `django-admin startproject --template KATALOG nazwa` | projekt z własnego szablonu (`-e`, `-n` — pliki renderowane) |
| `python-web manage.py startapp nazwa` | aplikacja; dopisz ją do `INSTALLED_APPS` |
| `makemigrations [app]`, `migrate`, `showmigrations`, `sqlmigrate app 0001` | migracje schematu |
| `makemigrations --check --dry-run` | kod 1, gdy model ma niezapisane zmiany |
| `test [app] [--parallel N]` | testy w bazie tymczasowej `test_<nazwa>` |
| `check`, `check --deploy` | kontrola konfiguracji; `--deploy` — ustawienia produkcyjne |
| `dumpdata app --indent 2`, `loaddata plik.json` | eksport i import danych (fixtures) |
| `collectstatic --noinput` | pliki statyczne do `STATIC_ROOT` |
| `runserver 127.0.0.1:PORT --noreload` | serwer podglądu (bez przeładowania — jeden proces, łatwo zabić) |

## Pułapki

- `startproject` bez `.` na końcu tworzy katalog zagnieżdżony; wiele poradników zakłada układ
  z `manage.py` w katalogu głównym repozytorium.
- `CheckConstraint` w Django 6 przyjmuje `condition=`; stare `check=` już nie działa.
- `manage.py test` tworzy bazę `test_<nazwa>` — rola PostgreSQL potrzebuje uprawnienia `CREATEDB`.
- Wynik testów Django idzie na stderr; w potoku dopisz `2>&1`.
- Pieniądze trzymaj w `DecimalField`; `FloatField` daje błędy zaokrągleń przy sumach.
- `runserver` bez `--noreload` uruchamia dwa procesy; zabicie PID z `$!` zostawia proces potomny.

## Pliki paczki

- `scripts/django-projekt.sh` — kompletny projekt startowy z aplikacją `sklep`, modelem
  z ograniczeniem, panelem, widokiem JSON bez N+1 i testami; użyj na początku nowej aplikacji
  albo jako wzorca do porównania.
- `scripts/ustawienia-produkcyjne.py` — fragment do dopisania na końcu `settings.py`: ustawienia
  ze zmiennych środowiskowych, WhiteNoise, SMTP w `MAILERS`, PostgreSQL, HSTS; użyj przed
  pierwszym wdrożeniem.
- `references/ustawienia-i-wdrozenie.md` — czytaj, gdy przygotowujesz ustawienia produkcyjne
  (zmienne środowiskowe, PostgreSQL, WhiteNoise, `check --deploy` do zera błędów, zadania w tle,
  serwer gunicorn lub granian za Caddy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `django-admin` · danaco-id-1076 · plik `SKILL.md`
