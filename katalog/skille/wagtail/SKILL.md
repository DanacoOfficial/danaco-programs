---
name: wagtail
description: "Zakłada i rozwija serwis treści na CMS Wagtail 8 (Django 6.1): drzewo stron, typy stron z RichText i StreamField, panel redakcyjny, rewizje i publikacja, wyszukiwarka, API v2, ustawienia produkcyjne. Używaj zawsze, gdy zadanie brzmi: strona firmowa lub serwis z panelem do edycji treści, CMS w Pythonie, blog lub aktualności redagowane przez klienta, headless CMS z API, migracja serwisu na Wagtail, także gdy użytkownik pisze tylko „CMS” i projekt jest w Pythonie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1116
  program: wagtail
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "8.0"
---

# wagtail — serwis treści na CMS Wagtail

Polecenie `wagtail` (Wagtail 8.0 ze wspólnego środowiska `python-web`, Django 6.1.1) zakłada
projekt CMS: aplikację `home` z typem strony głównej, wyszukiwarkę `search`, ustawienia
rozdzielone na `base.py`, `dev.py`, `production.py`, a także `Dockerfile` i `requirements.txt`.
Dalsza praca to zwykły projekt Django: `python-web manage.py …`. Treść jest **drzewem stron**;
każdy typ strony to klasa dziedzicząca po `wagtail.models.Page`, a panel redakcyjny pod `/admin/`
buduje formularze sam z `content_panels`.

## Kiedy wagtail, a kiedy inny program

- **wagtail** — serwis, który redagują ludzie: strony firmowe, aktualności, wielopoziomowa
  nawigacja, podgląd, rewizje, harmonogram publikacji; także headless CMS przez API v2.
- **django-admin** — aplikacja z modelem danych i panelem do rekordów (CRM, rezerwacje), bez
  drzewa stron.
- **wp** (WordPress) — gdy klient chce ekosystem wtyczek i motywów albo WooCommerce;
  **ghost** — blog z newsletterem i członkostwem.
- **sveltia-cms** — edycja treści strony statycznej w repozytorium; **zola**, **hugo** — strona
  statyczna bez panelu.

## Zasady pracy

1. **Projekt uruchamiaj przez `python-web manage.py …`.** Systemowy `python3` nie widzi Wagtaila.
   `manage.py` domyślnie bierze `serwis.settings.dev` (DEBUG, `ALLOWED_HOSTS = ["*"]`, jawny
   `SECRET_KEY`) — w produkcji ustaw `DJANGO_SETTINGS_MODULE=<projekt>.settings.production`.
2. **Nie instaluj `requirements.txt` z `wagtail start` do wspólnego środowiska.** Projekt
   klienta z własnymi pakietami dostaje środowisko uv w katalogu projektu.
3. **Typ strony definiuj z regułami drzewa** (`parent_page_types`, `subpage_types`). Bez nich
   redaktor może dodać artykuł pod stroną główną albo stronę główną pod artykułem.
4. **Zmiana treści w kodzie: `save_revision().publish()`.** Samo `save()` nie tworzy rewizji
   i nie odświeża wersji opublikowanej, więc redaktor widzi w panelu co innego niż czytelnik.
5. **`migrate` na świeżym projekcie trwa ok. 20 s** (ponad 200 migracji Wagtaila); w skryptach
   i testach licz się z tym czasem.

## Przepisy

Serwis ze skryptu paczki (typy stron Aktualności i Artykuł ze StreamField, treść startowa),
serwer podglądu w tle, strona, artykuł i wyszukiwarka:

```bash przepis
# limit: 240
sh "$SKILL_DIR/scripts/wagtail-serwis.sh" serwis
cd serwis
sh "$SKILL_DIR/scripts/podglad.sh" / /aktualnosci/pierwszy-artykul/ '/search/?query=pierwszego' /admin/
grep -o '<h1>[^<]*</h1>' podglad-1.html
grep -o 'Treść pierwszego artykułu' podglad-2.html
grep -c 'Pierwszy artykuł' podglad-3.html
# oczekiwane: <h1>Strona główna</h1>
# oczekiwane: Treść pierwszego artykułu
# oczekiwane: 302 /admin/
```

Reguły drzewa i wycofanie publikacji (strona znika z serwisu, rewizje zostają):

```bash przepis
# limit: 240
sh "$SKILL_DIR/scripts/wagtail-serwis.sh" serwis >/dev/null
cd serwis
python-web manage.py shell -v 0 -c '
from django.test import Client
from home.models import HomePage, ArtykulPage
print("artykuł pod stroną główną:", ArtykulPage.can_create_at(HomePage.objects.get(slug="home")))
art = ArtykulPage.objects.get(slug="pierwszy-artykul")
art.unpublish()
print("po wycofaniu:", Client().get("/aktualnosci/pierwszy-artykul/").status_code, "rewizje:", art.revisions.count())
' 2>&1 | grep -v '^Not Found'
# oczekiwane: artykuł pod stroną główną: False
# oczekiwane: po wycofaniu: 404 rewizje: 1
```

Konto redaktora bez pytań (hasło tylko ze zmiennej — argument widać w `ps`) i logowanie do panelu:

```bash przepis
# limit: 240
sh "$SKILL_DIR/scripts/wagtail-serwis.sh" serwis >/dev/null
cd serwis
DJANGO_SUPERUSER_PASSWORD='Haslo-proby-2026' python-web manage.py createsuperuser --noinput \
  --username redaktor --email redaktor@example.com
python-web manage.py shell -v 0 -c '
from django.test import Client
c = Client()
print("logowanie:", c.login(username="redaktor", password="Haslo-proby-2026"))
print("panel redaktora:", c.get("/admin/").status_code)
'
# oczekiwane: Superuser created successfully.
# oczekiwane: logowanie: True
# oczekiwane: panel redaktora: 200
```

Ustawienia produkcyjne: `production.py` importuje `local.py` — tam idą sekrety ze zmiennych
środowiskowych i nagłówki bezpieczeństwa; `check --deploy` schodzi do jednego ostrzeżenia:

```bash przepis
wagtail start serwis .
cp "$SKILL_DIR/scripts/local-produkcja.py" serwis/settings/local.py
export DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_HOSTS=serwis.example.pl DJANGO_SETTINGS_MODULE=serwis.settings.production
python-web manage.py check --deploy 2>&1 | grep -E 'W021|identified'
python-web manage.py collectstatic --noinput | grep -o 'post-processed'
# oczekiwane: (security.W021)
# oczekiwane: identified 1 issue
# oczekiwane: post-processed
```

Bez `local.py` ten sam `check --deploy` zgłasza 6 ostrzeżeń (W004, W008, W009 — pusty
`SECRET_KEY`, W012, W016, W020) i kończy się kodem 0 — dlatego czytaj listę, nie kod wyjścia:

```bash przepis
wagtail start serwis .
DJANGO_SETTINGS_MODULE=serwis.settings.production python-web manage.py check --deploy 2>&1 \
  | grep -oE '\(security\.W0(09|20)\)|identified [0-9]+ issues'
# oczekiwane: (security.W009)
# oczekiwane: identified 6 issues
```

## Polecenia używane na co dzień

| Polecenie | Działanie |
|---|---|
| `wagtail start nazwa [katalog]` | nowy projekt (`--template KATALOG` — własny szablon) |
| `python-web manage.py makemigrations`, `migrate` | po każdej zmianie typów stron |
| `python-web manage.py createsuperuser --noinput` | konto redaktora; hasło w `DJANGO_SUPERUSER_PASSWORD` |
| `python-web manage.py update_index` | przebudowa indeksu wyszukiwarki po imporcie treści |
| `python-web manage.py publish_scheduled` | publikacja stron z ustawionym terminem (uruchamiaj z timera) |
| `python-web manage.py fixtree` | naprawa drzewa stron po ręcznych zmianach w bazie |
| `python-web manage.py purge_revisions --days 90` | usuwa stare rewizje |

## Pułapki

- `wagtail --help` daje `Unknown command`; pomoc: `wagtail help start`.
- `production.py` nie ma `SECRET_KEY` ani `ALLOWED_HOSTS` — bez `local.py` każde żądanie dostaje
  400 (puste `ALLOWED_HOSTS`). `local.py` nie może trafić do repozytorium (projekt nie dostaje `.gitignore`, tylko
  `.dockerignore`).
- `WAGTAILADMIN_BASE_URL` domyślnie `http://example.com` — z tego adresu powstają odnośniki
  w powiadomieniach e-mail panelu; ustaw prawdziwą domenę.
- Pole niewymienione w `api_fields` daje w API v2 błąd 400 `unknown fields`.
- Uruchamianie serwera w tle: zawsze `--noreload`, inaczej `kill $!` zostawia proces potomny
  (skrypt `podglad.sh` robi to sam).

## Pliki paczki

- `scripts/wagtail-serwis.sh` — kompletny serwis startowy po polsku (typy stron z regułami
  drzewa, StreamField, `api_fields`, szablony, migracje, treść); użyj na początku nowego serwisu.
- `scripts/podglad.sh` — uruchamia serwer podglądu na wolnym porcie, zapisuje podane ścieżki do
  plików `podglad-N.html`, wypisuje kody HTTP i zatrzymuje serwer; użyj do sprawdzenia stron bez
  przeglądarki.
- `scripts/local-produkcja.py` — `local.py` dla ustawień produkcyjnych: sekret i hosty ze
  zmiennych, HTTPS za Caddy, HSTS, `WAGTAILADMIN_BASE_URL`; skopiuj przed wdrożeniem.
- `references/strony-i-api.md` — czytaj, gdy projektujesz typy stron, bloki StreamField,
  obrazy, wyszukiwarkę, API v2 (headless) albo wdrażasz serwis za Caddy z PostgreSQL.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wagtail` · danaco-id-1116 · plik `SKILL.md`
