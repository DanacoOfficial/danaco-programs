#!/bin/sh
# skill: wagtail · danaco-id: danaco-id-1116 · program: wagtail · plik: scripts/wagtail-serwis.sh
# Serwis Wagtail po polsku: typy stron Aktualności i Artykuł (RichText + StreamField), migracje, treść startowa.
set -eu
cel="${1:?użycie: wagtail-serwis.sh <katalog> [nazwa_projektu]}"
nazwa="${2:-serwis}"
[ -e "$cel" ] && { echo "istnieje: $cel" >&2; exit 1; }
mkdir -p "$cel"
wagtail start "$nazwa" "$cel" >/dev/null
cd "$cel"
cat >> "$nazwa/settings/base.py" <<'USTAWIENIA'

LANGUAGE_CODE = "pl"
TIME_ZONE = "Europe/Warsaw"
WAGTAIL_I18N_ENABLED = False
USTAWIENIA
cat > home/models.py <<'MODEL'
from django.db import models
from wagtail import blocks
from wagtail.admin.panels import FieldPanel
from wagtail.api import APIField
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page
from wagtail.search import index


class HomePage(Page):
    wstep = RichTextField(blank=True)
    content_panels = Page.content_panels + [FieldPanel("wstep")]
    subpage_types = ["home.AktualnosciPage"]


class AktualnosciPage(Page):
    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.ArtykulPage"]

    def get_context(self, request, *args, **kwargs):
        kontekst = super().get_context(request, *args, **kwargs)
        kontekst["artykuly"] = ArtykulPage.objects.child_of(self).live().order_by("-data")
        return kontekst


class ArtykulPage(Page):
    data = models.DateField("data publikacji")
    tresc = StreamField([
        ("akapit", blocks.RichTextBlock()),
        ("cytat", blocks.BlockQuoteBlock()),
    ], blank=True)
    content_panels = Page.content_panels + [FieldPanel("data"), FieldPanel("tresc")]
    search_fields = Page.search_fields + [index.SearchField("tresc")]
    api_fields = [APIField("data"), APIField("tresc")]
    parent_page_types = ["home.AktualnosciPage"]
    subpage_types = []
MODEL
cat > home/templates/home/home_page.html <<'SZABLON'
{% extends "base.html" %}
{% load wagtailcore_tags %}
{% block content %}<h1>{{ page.title }}</h1>{{ page.wstep|richtext }}
<ul>{% for p in page.get_children.live %}<li><a href="{% pageurl p %}">{{ p.title }}</a></li>{% endfor %}</ul>
{% endblock %}
SZABLON
cat > home/templates/home/aktualnosci_page.html <<'SZABLON'
{% extends "base.html" %}
{% load wagtailcore_tags %}
{% block content %}<h1>{{ page.title }}</h1>
<ul>{% for a in artykuly %}<li><a href="{% pageurl a %}">{{ a.title }}</a> ({{ a.data|date:"Y-m-d" }})</li>{% endfor %}</ul>
{% endblock %}
SZABLON
cat > home/templates/home/artykul_page.html <<'SZABLON'
{% extends "base.html" %}
{% load wagtailcore_tags %}
{% block content %}<article><h1>{{ page.title }}</h1>{% for blok in page.tresc %}{% include_block blok %}{% endfor %}</article>
{% endblock %}
SZABLON
python-web manage.py makemigrations home -v 0
python-web manage.py migrate -v 0
python-web manage.py shell -v 0 -c '
import datetime
from home.models import HomePage, AktualnosciPage, ArtykulPage
dom = HomePage.objects.get(slug="home")
dom.title = "Strona główna"
dom.wstep = "<p>Serwis na Wagtail.</p>"
dom.save_revision().publish()
akt = dom.add_child(instance=AktualnosciPage(title="Aktualności", slug="aktualnosci"))
akt.save_revision().publish()
art = akt.add_child(instance=ArtykulPage(title="Pierwszy artykuł", slug="pierwszy-artykul",
    data=datetime.date(2026, 1, 15), tresc=[("akapit", "<p>Treść pierwszego artykułu.</p>")]))
art.save_revision().publish()
'
echo "gotowe: $cel (python-web manage.py runserver 127.0.0.1:PORT --noreload)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
