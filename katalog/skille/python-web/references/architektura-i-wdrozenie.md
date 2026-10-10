---
skill: python-web
danaco-id: danaco-id-1100
program: python-web
plik: references/architektura-i-wdrozenie.md
temat: "Wagtail, DRF, różnice próby i produkcji, Celery, gunicorn kontra granian"
---

# Architektura Wagtail, DRF i wdrożenie produkcyjne

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy projekt wymaga CMS (Wagtail), API obok widoków HTML (DRF), przejścia z próby na produkcję, wyboru brokera Celery albo wyboru gunicorn lub granian.

## Model stron Wagtail — dziedziczenie zamiast płaskich tabel

Wagtail (sekcja 3 głównego pliku) buduje CMS na modelu **stron jako drzewa** (nie płaskich
rekordów tabeli jak typowy CRUD) — każdy typ treści (artykuł, strona produktowa, strona kontaktowa)
to KLASA Django dziedzicząca po `wagtail.models.Page`:

```python
from wagtail.models import Page
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel

class StronaArtykulu(Page):
    tresc = RichTextField(blank=True)
    content_panels = Page.content_panels + [FieldPanel("tresc")]
```

Panel redakcyjny (widoczny po zalogowaniu na instancji z przepisu 4.8) generuje formularz edycji
AUTOMATYCZNIE z `content_panels` — redaktor treści klienta edytuje przez przeglądarkę, deweloper
definiuje TYLKO strukturę pól w kodzie Python, bez pisania własnego panelu administracyjnego od
zera (Wagtail buduje go na tym samym mechanizmie co wbudowany panel Django, potwierdzony wcześniej
w projekcie z przepisu 4.5 przez przekierowanie 302 na `/admin/`).

## Django REST Framework — API programowe obok stron HTML

Potwierdzony w środowisku (sekcja 3 głównego pliku) pozwala wystawić te same dane co
zwykłe widoki Django jako API JSON, bez przepisywania logiki biznesowej:

```python
from rest_framework import serializers, viewsets
from .models import Produkt

class ProduktSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produkt
        fields = ["id", "nazwa", "cena"]

class ProduktViewSet(viewsets.ModelViewSet):
    queryset = Produkt.objects.all()
    serializer_class = ProduktSerializer
```

Typowy przypadek klienta: strona WWW renderowana przez Django/Wagtail (HTML dla użytkowników) ORAZ
API DRF (JSON) dla aplikacji mobilnej/frontendu JS oddzielnego — ten sam model bazy danych,
serializowany różnie dla różnych odbiorców, bez duplikowania logiki dostępu do danych.

## Wdrożenie produkcyjne — różnice względem sesji testowej

Przepisy głównego pliku używają `gunicorn`/`granian` BEZPOŚREDNIO na porcie i SQLite domyślne — dla
prawdziwego wdrożenia u klienta różni się to w kilku miejscach:

| Element | W tej sesji testowej | Na produkcji |
|---|---|---|
| Baza danych | SQLite (plik lokalny) | PostgreSQL (`postgresql-narzedzia-cli`, skill osobny) — SQLite nie znosi dobrze wielu równoległych zapisów |
| Serwer WSGI/ASGI | Bezpośrednio na porcie 18500+ | Za `caddy` (HTTPS, kompresja, pliki statyczne) |
| Pliki statyczne (CSS/JS/obrazy) | Serwowane przez Django samo (`DEBUG=True` domyślne) | `collectstatic` + serwowanie przez `caddy`/WhiteNoise (potwierdzony w opisie pakietu `python-web` z partii, nietestowany osobno w tej sesji) |
| `DEBUG` | `True` (domyślne po `startproject`) | Zawsze `False` — pozostawienie `True` ujawnia pełne ślady błędów (stack trace) użytkownikom końcowym, poważny wyciek informacji |
| Sekrety (`SECRET_KEY`, hasła bazy) | Wartość domyślna wygenerowana przez `startproject` | Zawsze ze zmiennych środowiskowych/menedżera sekretów klienta, nigdy w repozytorium |

## Celery na produkcji — od `filesystem://` do prawdziwego brokera

Broker `filesystem://` potwierdzony jako w pełni działający (sekcja 5.3 głównego pliku) jest
WYSTARCZAJĄCY do testowania logiki zadań i małych, jednomaszynowych wdrożeń o niskim obciążeniu, ale
ma realne ograniczenia względem Redis/Valkey/RabbitMQ: brak natywnego wsparcia rozproszenia na wiele
maszyn, wydajność zależna od systemu plików (odczyt/zapis pliku per wiadomość, wolniejsze niż pamięć
RAM prawdziwego brokera), brak wbudowanych mechanizmów priorytetyzacji kolejek. Dla klienta z
realnym obciążeniem produkcyjnym (setki/tysiące zadań dziennie, wiele workerów na różnych
maszynach), właściwa ścieżka to `valkey-server` (skill osobny) jako broker — wymaga jednak DODANIA
pakietu Pythona `redis` do środowiska projektu klienta (sekcja 5 głównego pliku — potwierdzona
nieobecność w środowisku `python-web` tego serwera), co w praktyce oznacza WŁASNE środowisko
wirtualne projektu klienta (poza `/danaco-nexus/danaco-programs`), nie samo środowisko `python-web` tego serwera
używane tu do demonstracji i szybkich testów.

## Porównanie gunicorn kontra granian — kiedy wybrać który

| Cecha | gunicorn | granian |
|---|---|---|
| Dojrzałość | Standard branżowy od ponad dekady | Nowszy (Rust), szybko rozwijany |
| Protokoły | Tylko WSGI | WSGI, ASGI, RSGI (natywny protokół Rust) — potwierdzone oba pierwsze w tej sesji |
| Wydajność | Dobra, referencyjna | Zwykle wyższa przepustowość dzięki implementacji w Rust, szczególnie przy dużej współbieżności |
| Ekosystem/dokumentacja | Bardzo szeroki, długa historia rozwiązanych problemów | Mniejszy, nowszy — mniej gotowych odpowiedzi na nietypowe problemy |
| Wsparcie async natywnie | Ograniczone (wymaga workera `uvicorn.workers.UvicornWorker` dla ASGI) | Natywne, jeden binarny serwer dla obu trybów (potwierdzone przełączeniem samej flagi `--interface`, sekcja 4 głównego pliku) |

Dla klienta z istniejącym, stabilnie działającym wdrożeniem na `gunicorn` — brak pilnego powodu
migracji. Dla NOWEGO projektu z wymogiem wysokiej współbieżności/funkcji asynchronicznych Django,
`granian` daje prostszą ścieżkę (jeden serwer, jedna flaga zmiany trybu) niż tradycyjny stos
`gunicorn` + osobny worker ASGI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-web` · danaco-id-1100 · plik `references/architektura-i-wdrozenie.md`
