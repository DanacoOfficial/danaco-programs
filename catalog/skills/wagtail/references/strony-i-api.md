---
skill: wagtail
danaco-id: danaco-id-1116
program: wagtail
plik: references/strony-i-api.md
temat: "Typy stron, StreamField, obrazy, wyszukiwarka, API v2 i wdrożenie serwisu Wagtail"
---

# Typy stron, treść, API i wdrożenie Wagtail

Kiedy czytać ten plik: gdy szkielet ze skryptu paczki trzeba rozbudować o własne typy stron
i bloki, obrazy z wariantami rozmiaru, wyszukiwarkę, API dla aplikacji zewnętrznej albo gdy
serwis idzie do produkcji. Przykłady sprawdzono 10.10.2026 na Wagtail 8.0 i Django 6.1.1.

## Typ strony

```python
from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.api import APIField
from wagtail.fields import RichTextField
from wagtail.models import Page
from wagtail.search import index

class OfertaPage(Page):
    cena_od = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    opis = RichTextField(features=["bold", "italic", "link", "ol", "ul", "h2", "h3"], blank=True)
    content_panels = Page.content_panels + [FieldPanel("cena_od"), FieldPanel("opis")]
    search_fields = Page.search_fields + [index.SearchField("opis")]
    api_fields = [APIField("cena_od"), APIField("opis")]
    parent_page_types = ["home.HomePage"]
    subpage_types = []
```

- Szablon strony: `templates/<aplikacja>/<nazwa_typu_w_snake_case>.html` (`OfertaPage` →
  `home/oferta_page.html`); w szablonie dostępny jest `page`.
- `features=` ogranicza pasek edytora — redaktor nie wklei nagłówka `h1` ani obrazów tam, gdzie
  szablon ich nie przewiduje.
- Po zmianie klasy: `python-web manage.py makemigrations && python-web manage.py migrate`.
- Kontekst szablonu poszerzaj w `get_context()` (przykład: lista artykułów w skrypcie paczki);
  zapytania o dzieci: `ArtykulPage.objects.child_of(self).live()`.

## StreamField — treść z bloków

```python
from wagtail import blocks
from wagtail.fields import StreamField
from wagtail.images.blocks import ImageChooserBlock

tresc = StreamField([
    ("akapit", blocks.RichTextBlock()),
    ("cytat", blocks.BlockQuoteBlock()),
    ("obraz", ImageChooserBlock()),
    ("cta", blocks.StructBlock([("tekst", blocks.CharBlock()), ("adres", blocks.URLBlock())])),
], blank=True)
```

W szablonie: `{% for blok in page.tresc %}{% include_block blok %}{% endfor %}`; własny wygląd
bloku daje `template=` w definicji bloku albo `{% if blok.block_type == "cta" %}`. StreamField
pozwala redaktorowi układać stronę z gotowych elementów bez dawania mu dowolnego HTML.

## Treść tworzona w kodzie (import, migracja danych)

```python
dom = HomePage.objects.get(slug="home")
akt = dom.add_child(instance=AktualnosciPage(title="Aktualności", slug="aktualnosci"))
akt.save_revision().publish()
art.unpublish()                       # strona znika z serwisu (404), rewizje zostają
```

`add_child` liczy ścieżkę w drzewie (treebeard); nie twórz stron przez `Page.objects.create`,
bo drzewo się rozjedzie i zostanie tylko `fixtree`.

## Obrazy

```python
from wagtail.images.models import Image
obraz.get_rendition("fill-800x450|format-webp")   # 800×450, plik .webp w /media/images/
```

W szablonie: `{% load wagtailimages_tags %}{% image page.zdjecie fill-800x450 format-webp %}`.
Warianty powstają przy pierwszym żądaniu i są zapisywane w `MEDIA_ROOT` — w produkcji katalog
`media/` musi być trwały i podawany przez Caddy. Duże zdjęcia zmniejsz przed wgraniem (`vips`),
bo każde wywołanie z nowym filtrem liczy wariant od oryginału.

## Wyszukiwarka

Domyślny backend `wagtail.search.backends.database` korzysta z bazy (na PostgreSQL — wyszukiwanie
pełnotekstowe). Po imporcie treści albo zmianie `search_fields`:
`python-web manage.py update_index`. Wyszukiwanie z kodu: `Page.objects.live().search("fraza")`.

## API v2 (headless)

```python
# settings/base.py
INSTALLED_APPS += ["wagtail.api.v2", "rest_framework"]
# <projekt>/api.py
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.api.v2.views import PagesAPIViewSet
api_router = WagtailAPIRouter("wagtailapi")
api_router.register_endpoint("pages", PagesAPIViewSet)
# urls.py — przed path("", include(wagtail_urls)):
#   path("api/v2/", api_router.urls),
```

Zapytanie `GET /api/v2/pages/?type=home.ArtykulPage&fields=data,tresc` zwraca `meta.total_count`
i listę stron z polami; pola spoza `api_fields` dają 400 `unknown fields: …`. API pokazuje tylko
strony opublikowane.

## Wdrożenie

| Element | Rozwój | Produkcja |
|---|---|---|
| ustawienia | `settings.dev` (domyślne w `manage.py`) | `DJANGO_SETTINGS_MODULE=<projekt>.settings.production` + `local.py` ze skryptu paczki |
| baza | SQLite `db.sqlite3` | PostgreSQL (`DJANGO_DB_HOST` itd. w `local.py`); psycopg 3 jest w środowisku |
| statyczne | serwuje `runserver` | `collectstatic` (ManifestStaticFilesStorage) i Caddy `file_server` dla `/static/` |
| media | katalog `media/` | trwały katalog poza wydaniem, Caddy dla `/media/` |
| serwer | `runserver --noreload` | gunicorn albo granian na 127.0.0.1 za Caddy |
| zadania | brak | timer systemd: `publish_scheduled`, okresowo `purge_revisions --days 90` |

Przy każdym wdrożeniu: `migrate` przed restartem procesu, `collectstatic`, `check --deploy`.
Sekrety (`DJANGO_SECRET_KEY`, hasło bazy) w `EnvironmentFile` jednostki (plik 0600), nie
w repozytorium.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wagtail` · danaco-id-1116 · plik `references/strony-i-api.md`
