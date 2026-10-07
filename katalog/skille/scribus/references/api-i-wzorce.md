# Scribus — dodatkowe API i wzorce automatyzacji

Materiał uzupełniający do `SKILL.md`. Wersja: 1.6.6.

## Tabela stałych jednostek i papieru

| Stała | Znaczenie |
|---|---|
| `UNIT_MILLIMETERS`, `UNIT_INCHES`, `UNIT_POINTS`, `UNIT_PICAS` | jednostki dokumentu |
| `PAPER_A4`, `PAPER_A3`, `PAPER_LETTER`, ... | rozmiary **w punktach** |
| `PAPER_A4_MM`, `PAPER_A3_MM`, ... `PAPER_A0_MM`–`PAPER_A9_MM`, `PAPER_B0_MM`–`PAPER_B10_MM` | rozmiary **w milimetrach**, do użycia z `UNIT_MILLIMETERS` |
| `PORTRAIT`, `LANDSCAPE` | orientacja |
| `PAGE_1`, `PAGE_2`, `PAGE_3`, `PAGE_4` | typ układu stron (pojedyncza / rozkładówka / 3-fold / 4-fold) |

## Pełny wzorzec: katalog produktowy z listy danych

```python
import scribus

BASE = "/ŚCIEŻKA/ROBOCZA/"
produkty = [
    {"nazwa": "Produkt A", "cena": "199 zł", "obraz": BASE + "a.png"},
    {"nazwa": "Produkt B", "cena": "249 zł", "obraz": BASE + "b.png"},
    {"nazwa": "Produkt C", "cena": "179 zł", "obraz": BASE + "c.png"},
]

scribus.newDocument((210, 297), (15, 15, 15, 15), scribus.PORTRAIT,
                     1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
scribus.setUnit(scribus.UNIT_MILLIMETERS)
scribus.defineColor("IrisCMYK", 70, 76, 0, 0)

for i in range(1, len(produkty)):
    scribus.newPage(-1)

for idx, produkt in enumerate(produkty, start=1):
    scribus.gotoPage(idx)

    naglowek = scribus.createText(15, 15, 180, 15)
    scribus.setText(produkt["nazwa"], naglowek)
    scribus.setFontSize(24, naglowek)

    if scribus.fileExists(produkt["obraz"]):
        obraz = scribus.createImage(15, 40, 100, 100)
        scribus.loadImage(produkt["obraz"], obraz)
        scribus.setScaleImageToFrame(True, True, obraz)

    cena = scribus.createText(15, 150, 180, 15)
    scribus.setText(produkt["cena"], cena)
    scribus.setFontSize(18, cena)
    scribus.setTextColor("IrisCMYK", cena)

pdf = scribus.PDFfile()
pdf.file = BASE + "katalog.pdf"
pdf.version = 12
pdf.resolution = 300
pdf.save()
scribus.closeDoc()
```

`scribus.fileExists()` — sprawdź przed `loadImage`, żeby brakujący plik obrazu nie przerwał całej generacji katalogu wyjątkiem w środku pętli.

## Dodatkowe funkcje API przydatne w pracy DTP

| Funkcja | Do czego |
|---|---|
| `scribus.setColumns(n, ramka)` | podział ramki tekstowej na kolumny (gazetowy układ) |
| `scribus.setColumnGap(mm, ramka)` | odstęp między kolumnami |
| `scribus.linkTextFrames(ramka1, ramka2)` | przepływ tekstu z jednej ramki do drugiej (długi tekst przez wiele stron) |
| `scribus.unlinkTextFrames(ramka)` | zerwanie połączenia przepływu |
| `scribus.setLineSpacing(pt, ramka)` | interlinia |
| `scribus.setTextAlignment(ALIGN_*, ramka)` | wyrównanie (`ALIGN_LEFT`, `ALIGN_CENTERED`, `ALIGN_RIGHT`, `ALIGN_BLOCK`) |
| `scribus.setFont(nazwa_fontu, ramka)` | krój pisma — **nazwa musi dokładnie odpowiadać nazwie zainstalowanej w systemie**, sprawdź `scribus.getFontNames()` przed użyciem |
| `scribus.getFontNames()` | lista dostępnych fontów w tej instalacji Scribusa (może różnić się od `fc-list` systemowego — Scribus ma własny system zarządzania fontami) |
| `scribus.rotateObject(stopnie, obiekt)` | obrót dowolnego obiektu |
| `scribus.groupObjects([lista_obiektów])` | grupowanie do wspólnych transformacji |
| `scribus.createLayer(nazwa)` / `scribus.setActiveLayer(nazwa)` | warstwy (np. osobna warstwa na spady, osobna na treść) |
| `scribus.setImageColorSpace(scribus.CSPACE_CMYK, obraz)` | wymuszenie przestrzeni CMYK dla obrazu (kontrola koloru przy druku) |
| `scribus.saveDocAs(ścieżka)` | zapis w natywnym formacie `.sla` (do dalszej edycji ręcznej w GUI) — **osobna operacja od eksportu PDF** |

## Diagnostyka: sprawdzenie dostępnych fontów przed użyciem w skrypcie

```python
import scribus
fonty = scribus.getFontNames()
with open("/ŚCIEŻKA/fonty.txt", "w") as f:
    for nazwa in sorted(fonty):
        f.write(nazwa + "\n")
```
Uruchom to raz przy wdrażaniu nowego szablonu, żeby potwierdzić dokładną nazwę fontu oczekiwaną przez `setFont()` — nazwy w Scribusie bywają inne niż w systemowym `fc-list` (np. z dopiskiem stylu w nazwie zamiast osobnego atrybutu).

## Kody błędów — ściągawka

| Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| `qt.qpa.xcb: could not connect to display` + `Aborted` | brak środowiska graficznego | `xvfb-run -a` przed `scribus` |
| `Python script X does not exist, aborting` | ścieżka względna do `-py` | użyj `"$(pwd)/skrypt.py"` lub pełnej ścieżki |
| `IndexError: Page number out of range` | `gotoPage()` na nieistniejącą stronę (np. `numPages` z `newDocument` nie utworzyło oczekiwanej liczby stron) | dodawaj strony przez `newPage(-1)`, sprawdzaj `scribus.pageCount()` przed `gotoPage` |
| `module 'scribus' has no attribute 'PDFVersion_X3'` | nazwana stała nie istnieje w tej wersji API | użyj liczby całkowitej: `pdf.version = 12` |
| Strona ~2,83× za duża bez błędu | `PAPER_*` (punkty) + `UNIT_MILLIMETERS` | podaj rozmiar jako tuple w tej samej jednostce, lub użyj `PAPER_*_MM`, lub `UNIT_POINTS` |
| Plik wynikowy nie powstaje, brak błędu | ścieżka względna w `saveDocAs`/`pdf.file` | zawsze bezwzględna ścieżka |
| `qt.glx: qglx_findConfig: Failed to finding matching FBConfig...` | brak sprzętowego OpenGL pod Xvfb (informacyjne) | nieszkodliwe, ignoruj |

## Porównanie z alternatywami DTP/PDF na serwerze

| Zadanie | Najlepsze narzędzie | Dlaczego nie Scribus |
|---|---|---|
| PDF z gotowego HTML/CSS | `weasyprint` | prostsze, bez narzutu Qt/Xvfb |
| Kontrola/naprawa/łączenie istniejącego PDF | `pdfcpu`/`mutool`/`gs` | Scribus tworzy od zera, nie edytuje gotowych PDF |
| Długi płynący tekst (raport, książka) | `typst`/`pandoc` | lepsze zarządzanie automatycznym łamaniem długiego tekstu |
| Wektoryzacja/edycja SVG | `resvg`/`inkscape` | Scribus tylko importuje gotowe obrazy |
| Prosty diagram/schemat | `d2`/`plantuml`/`mmdc` | szybsze, bez pełnego składu DTP |
