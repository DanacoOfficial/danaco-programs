#!/bin/sh
# skill: django-admin · danaco-id: danaco-id-1076 · program: django-admin · plik: scripts/django-projekt.sh
# Projekt Django z aplikacją sklep: model z ograniczeniem w bazie, panel, widok JSON bez N+1, testy.
set -eu
cel="${1:?użycie: django-projekt.sh <katalog>}"
[ -e "$cel" ] && { echo "istnieje: $cel" >&2; exit 1; }
mkdir -p "$cel"
cd "$cel"
django-admin startproject konfig .
python-web manage.py startapp sklep
cat >> konfig/settings.py <<'USTAWIENIA'

import os
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", SECRET_KEY)
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_HOSTS", "localhost,127.0.0.1").split(",")
INSTALLED_APPS += ["sklep"]
LANGUAGE_CODE, TIME_ZONE = "pl", "Europe/Warsaw"
USTAWIENIA
cat > sklep/models.py <<'MODEL'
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

    def __str__(self):
        return self.nazwa
MODEL
cat > sklep/admin.py <<'PANEL'
from django.contrib import admin
from .models import Kategoria, Produkt

admin.site.register(Kategoria)


@admin.register(Produkt)
class ProduktAdmin(admin.ModelAdmin):
    list_display = ["nazwa", "kategoria", "cena", "aktywny"]
    list_filter = ["aktywny", "kategoria"]
    search_fields = ["nazwa"]
    list_select_related = ["kategoria"]
PANEL
cat > sklep/views.py <<'WIDOK'
from django.http import JsonResponse
from .models import Produkt


def produkty(request):
    dane = [{"nazwa": p.nazwa, "kategoria": p.kategoria.nazwa, "cena": str(p.cena)}
            for p in Produkt.objects.filter(aktywny=True).select_related("kategoria")]
    return JsonResponse(dane, safe=False)
WIDOK
cat > konfig/urls.py <<'ADRESY'
from django.contrib import admin
from django.urls import path
from sklep.views import produkty

urlpatterns = [path("admin/", admin.site.urls), path("produkty/", produkty)]
ADRESY
cat > sklep/tests.py <<'TESTY'
from django.db import IntegrityError
from django.test import TestCase
from .models import Kategoria, Produkt


class ProduktTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        k = Kategoria.objects.create(nazwa="Kawa")
        for i in range(20):
            Produkt.objects.create(nazwa=f"P{i:02d}", kategoria=k, cena=10 + i)

    def test_lista_jednym_zapytaniem(self):
        with self.assertNumQueries(1):
            odpowiedz = self.client.get("/produkty/")
        self.assertEqual(len(odpowiedz.json()), 20)

    def test_cena_nieujemna(self):
        with self.assertRaises(IntegrityError):
            Produkt.objects.create(nazwa="X", kategoria=Kategoria.objects.first(), cena=-1)
TESTY
python-web manage.py makemigrations sklep -v 0
echo "gotowe: $cel (python-web manage.py migrate && python-web manage.py test)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
