# python-druk — dodatkowe API i wzorce

Materiał uzupełniający do `SKILL.md`.

## psd-tools (nieprzetestowane w tym przebiegu — brak przykładowego PSD na serwerze)

```python
from psd_tools import PSDImage
psd = PSDImage.open("plik.psd")
obraz = psd.composite()  # spłaszczony obraz PIL
obraz.save("plik.png")
for warstwa in psd:
    print(warstwa.name, warstwa.bbox)
```
API zgodnie z dokumentacją biblioteki (wersja zainstalowana w tym środowisku, `import psd_tools` działa bez błędu — sam import zweryfikowano, funkcjonalność na realnym pliku PSD nie). Przy pierwszym użyciu produkcyjnym przetestuj na próbce PSD przed poleganiem na wyniku.

## Wzorzec: generator ofert z Jinja2 + WeasyPrint

```python
from jinja2 import Template
from weasyprint import HTML

szablon = Template(open("szablon.html.j2").read())
html = szablon.render(
    klient="Firma XYZ",
    pozycje=[
        {"nazwa": "Wdrożenie", "cena": "12 000 zł"},
        {"nazwa": "Wsparcie", "cena": "1 500 zł"},
    ],
)
HTML(string=html, base_url=".").write_pdf("oferta.pdf")
```
`base_url` jest ważny, gdy szablon odwołuje się do zasobów względnych (obrazy, `@font-face` ze ścieżką względną) — bez niego WeasyPrint może nie znaleźć plików, jeśli renderujesz z ciągu znaków (`string=`) zamiast z pliku (`filename=`).

## Pełna lista wariantów `--pdf-variant` WeasyPrint

| Wariant | Zastosowanie |
|---|---|
| `pdf/a-1b`, `pdf/a-2b`, `pdf/a-3b` | archiwizacja podstawowa (b = basic conformance) |
| `pdf/a-2u`, `pdf/a-3u`, `pdf/a-4u` | archiwizacja z wymogiem Unicode (u = unicode) |
| `pdf/a-1a`, `pdf/a-2a`, `pdf/a-3a` | archiwizacja pełna dostępność (a = accessible) |
| `pdf/a-4e`, `pdf/a-4f` | archiwizacja z załącznikami (e=engineering, f=file attachments) |
| `pdf/ua-1`, `pdf/ua-2` | dostępność uniwersalna (screen readery) |
| `pdf/x-1a`, `pdf/x-3`, `pdf/x-4`, `pdf/x-5g` | przygotowanie pod druk profesjonalny (analogicznie do `pdfcpu`/`gs` PDF/X) |
| `debug` | tryb diagnostyczny, nie do produkcji |

Do materiałów archiwalnych klienta (umowy, faktury) najczęściej właściwy: `pdf/a-2b` lub `pdf/a-3b`. Do materiałów pod drukarnię offsetową z tego samego szablonu HTML: `pdf/x-4` (nowocześniejszy, wspiera przezroczystość) zamiast starszego `pdf/x-1a`.

## Pełna lista trybów `vtracer`

| Parametr `mode` | Efekt |
|---|---|
| `spline` | krzywe Béziera — gładkie kontury, dobre do logo/ikon organicznych |
| `polygon` | linie proste — ostrzejsze krawędzie, mniejszy plik na prostych kształtach geometrycznych |
| `none` | tylko piksele (brak uproszczenia ścieżek) — rzadko potrzebne |

Dodatkowe parametry `convert_image_to_svg_py`: `hierarchical` (`stacked`/`cutout` — jak nakładają się warstwy kolorów), `filter_speckle` (usuwanie małych artefaktów szumu), `color_precision` (liczba bitów na kanał przy kwantyzacji kolorów), `corner_threshold`, `segment_length` (kontrola gładkości/liczby segmentów krzywej).

## Diagnostyka: sprawdzenie, czy szablon HTML ma problemy z CSS przed renderem

```python
import logging
logging.getLogger('weasyprint').setLevel(logging.WARNING)
logging.getLogger('weasyprint').addHandler(logging.StreamHandler())

from weasyprint import HTML
HTML(filename="szablon.html").write_pdf("wynik.pdf")
# ostrzeżenia o nierozpoznanych właściwościach CSS/błędach zasobów trafią na stderr
```
WeasyPrint domyślnie wycisza wiele ostrzeżeń CSS — przy debugowaniu nowego szablonu warto podnieść poziom logowania, żeby wychwycić nierozpoznane właściwości/literówki w CSS przed wdrożeniem do produkcji.

## Kody błędów — ściągawka

| Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| `No module named picosvg.__main__` | próba `python -m picosvg` | użyj binarnego polecenia `picosvg` z `bin/` środowiska |
| `warning: The 'fitz' API is deprecated` | import przestarzałej nazwy modułu | `import pymupdf as fitz` lub `import pymupdf` |
| Puste/brakujące zasoby w renderze WeasyPrint z `string=` | brak `base_url` przy renderze z ciągu znaków | dodaj `base_url="."` (albo ścieżkę bezwzględną katalogu szablonów) |
| Tekst w PDF nierozpoznawalny przez `pdftotext` (same krzywe, brak warstwy tekstowej) | font w trybie tylko-kontur/outline zamiast osadzonego z mapowaniem znaków | sprawdź ustawienia `@font-face`/`font-display`, zweryfikuj `pdftotext` zaraz po każdej zmianie szablonu |

## Porównanie z alternatywami dokumentowymi na serwerze

| Zadanie | Najlepsze narzędzie | Dlaczego nie python-druk |
|---|---|---|
| Skład DTP z precyzyjnym pozycjonowaniem | `scribus` | WeasyPrint układa jak przeglądarka (przepływ CSS) |
| Długi płynący dokument tekstowy (książka, raport) | `typst`/`pandoc` | specjalizowane silniki składu tekstu |
| Renderowanie samego SVG do PNG | `resvg` | dokładniejsze, szybsze, bez narzutu Pythona |
| Proste operacje CLI na gotowym PDF | `pdfcpu` | szybsze, bez uruchamiania interpretera |
