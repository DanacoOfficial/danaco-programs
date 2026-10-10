#!/usr/bin/env bash
# skill: python-web
# danaco-id: danaco-id-1100
# program: python-web
# plik: scripts/szkielet-django.sh
# Tworzy w bieżącym katalogu projekt Django 6.1 z aplikacją sklep: model z ograniczeniem, panel, API django-ninja,
# testy z assertNumQueries, ustawienia ze zmiennych środowiska. Użycie: szkielet-django.sh   (katalog pusty)
set -euo pipefail
export DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY:-$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")}
export DJANGO_DEBUG=${DJANGO_DEBUG:-1}
python-web -m django startproject konfig .
python-web manage.py startapp sklep
mkdir -p static
python3 - <<'PY'
import re, pathlib
p = pathlib.Path("konfig/settings.py")
t = p.read_text()
t = re.sub(r"SECRET_KEY = .*", 'SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]', t)
t = re.sub(r"DEBUG = .*", 'DEBUG = os.environ.get("DJANGO_DEBUG") == "1"', t)
t = re.sub(r"ALLOWED_HOSTS = .*", 'ALLOWED_HOSTS = os.environ.get("DJANGO_HOSTS", "localhost,127.0.0.1").split(",")', t)
t = t.replace("from pathlib import Path", "import os\nfrom pathlib import Path", 1)
t = t.replace("'django.contrib.staticfiles',", "'django.contrib.staticfiles',\n    'sklep',", 1)
t = t.replace("'django.middleware.security.SecurityMiddleware',", "'django.middleware.security.SecurityMiddleware',\n    'whitenoise.middleware.WhiteNoiseMiddleware',", 1)
t = re.sub(r"LANGUAGE_CODE = .*", 'LANGUAGE_CODE = "pl"', t)
t = re.sub(r"TIME_ZONE = .*", 'TIME_ZONE = "Europe/Warsaw"', t)
t += '\nSTATIC_ROOT = BASE_DIR / "static"\n'
p.write_text(t)
u = pathlib.Path("konfig/urls.py")
t = u.read_text()
t = t.replace("from django.urls import path", "from django.urls import path\nfrom sklep.api import api", 1)
t = t.replace("path('admin/', admin.site.urls),", "path('admin/', admin.site.urls),\n    path('api/', api.urls),", 1)
u.write_text(t)
PY
cat > sklep/models.py <<'PY'
from django.db import models


class Kategoria(models.Model):
    nazwa = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nazwa


class Produkt(models.Model):
    nazwa = models.CharField(max_length=200)
    kategoria = models.ForeignKey(Kategoria, on_delete=models.PROTECT, related_name="produkty")
    cena = models.DecimalField(max_digits=10, decimal_places=2)
    aktywny = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["nazwa"]
        constraints = [models.CheckConstraint(condition=models.Q(cena__gte=0), name="cena_nieujemna")]
PY
cat > sklep/admin.py <<'PY'
from django.contrib import admin

from .models import Kategoria, Produkt

admin.site.register(Kategoria)


@admin.register(Produkt)
class ProduktAdmin(admin.ModelAdmin):
    list_display = ["nazwa", "kategoria", "cena", "aktywny"]
    list_filter = ["aktywny", "kategoria"]
    search_fields = ["nazwa"]
    list_select_related = ["kategoria"]
PY
cat > sklep/api.py <<'PY'
from decimal import Decimal

from ninja import NinjaAPI, Schema

from .models import Produkt

api = NinjaAPI(title="Sklep")


class ProduktOut(Schema):
    id: int
    nazwa: str
    kategoria: str
    cena: Decimal


@api.get("/produkty", response=list[ProduktOut])
def produkty(request):
    wiersze = Produkt.objects.filter(aktywny=True).select_related("kategoria")
    return [ProduktOut(id=p.id, nazwa=p.nazwa, kategoria=p.kategoria.nazwa, cena=p.cena) for p in wiersze]
PY
cat > sklep/tests.py <<'PY'
from django.db import IntegrityError
from django.test import TestCase

from .models import Kategoria, Produkt


class ProduktTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        kategoria = Kategoria.objects.create(nazwa="Kawa")
        for i in range(20):
            Produkt.objects.create(nazwa=f"P{i}", kategoria=kategoria, cena=10 + i)

    def test_api_bez_n_plus_1(self):
        with self.assertNumQueries(1):
            odpowiedz = self.client.get("/api/produkty")
        self.assertEqual(len(odpowiedz.json()), 20)

    def test_cena_nieujemna(self):
        with self.assertRaises(IntegrityError):
            Produkt.objects.create(nazwa="X", kategoria=Kategoria.objects.first(), cena=-1)
PY
python-web manage.py makemigrations sklep
python-web manage.py migrate
python-web manage.py test
python-web manage.py makemigrations --check --dry-run

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-web` · danaco-id-1100 · plik `scripts/szkielet-django.sh`
