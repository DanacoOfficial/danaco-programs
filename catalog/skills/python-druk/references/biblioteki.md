---
skill: python-druk
danaco-id: danaco-id-0600
program: python-druk
plik: references/biblioteki.md
temat: "Sprawdzone wzorce bibliotek środowiska: psd-tools, PyMuPDF, picosvg, CairoSVG, skia-python, drawbot-skia, vpype, fontmake, Jinja2 z WeasyPrint"
---

# Biblioteki środowiska python-druk — wzorce

## Kiedy czytać ten plik

Sięgnij tu, gdy potrzebujesz biblioteki innej niż pikepdf i img2pdf z `SKILL.md`: odczyt warstw PSD,
podgląd strony PDF, spłaszczenie SVG, rysowanie programowe (skia, drawbot), ścieżki dla plotera
(vpype), budowa kroju (fontmake) albo dokument z szablonu Jinja2. Każdy wzorzec uruchomiono
10.10.2026 na serwerze.

## psd-tools — warstwy PSD bez Photoshopa

```python
from psd_tools import PSDImage
psd = PSDImage.open("mockup.psd")
print(psd.width, psd.height)
for w in psd.descendants():
    print(w.kind, w.name, w.bbox, w.visible)
psd.composite().save("podglad.png")
```

Na mockupie iPhone 7 (846×1340) w 3 s: rodzaje `group`, `shape`, `pixel`, `smartobject`. Warstwa
„PUT YOUR DESIGN HERE” jest inteligentnym obiektem (`smartobject`) o prostokącie (349, 105, 706, 738).
`composite()` składa widoczne warstwy. Zmiana warstw i zapis z powrotem do PSD — `photopea`.

## PyMuPDF — podgląd i tekst strony

```python
import pymupdf
d = pymupdf.open("ulotka.pdf")
d[0].get_pixmap(dpi=150).save("strona1.png")
print(d[0].get_text())
```

Używaj nazwy `pymupdf`; `import fitz` wypisuje ostrzeżenie o wycofaniu. Odpowiedniki wiersza poleceń:
`pdftoppm`, `pdftotext` (Poppler).

## picosvg — spłaszczenie SVG

```bash
/danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/picosvg wejscie.svg --output_file plaskie.svg
```

Grupy z `transform` i prymitywy (`rect`, `circle`) stają się samymi `<path>` we współrzędnych
bezwzględnych — krok przed fontami kolorowymi COLR i animacją SVG. Trybu `python -m picosvg` nie ma.

## CairoSVG — SVG do PDF i PNG

```python
import cairosvg
cairosvg.svg2png(url="znak.svg", write_to="znak.png", output_width=1024)
cairosvg.svg2pdf(url="znak.svg", write_to="znak.pdf")
```

Polecenie w środowisku: `…/srodowisko/bin/cairosvg znak.svg -o znak.pdf`. Do samego rastra SVG
szybszy i dokładniejszy jest `resvg`.

## skia-python i drawbot-skia — rysowanie programowe

```python
import skia
s = skia.Surface(200, 100)
c = s.getCanvas(); c.clear(skia.ColorWHITE)
c.drawCircle(50, 50, 40, skia.Paint(Color=skia.Color(75, 59, 255), AntiAlias=True))
s.makeImageSnapshot().save("kolo.png", skia.kPNG)
```

```python
from drawbot_skia.drawbot import newDrawing, newPage, fill, oval, saveImage
newDrawing(); newPage(200, 100); fill(1, 0.4, 0.16); oval(10, 10, 80, 80); saveImage("kolo.png")
```

drawbot-skia ma API DrawBota (typografia, ścieżki, strony) i zapisuje PNG, PDF, SVG, MP4.

## vpype — ścieżki dla plotera i lasera

```bash
/danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/vpype read znak.svg linemerge linesort write ploter.svg
```

`linemerge` scala odcinki, `linesort` skraca przejazdy pustego pióra. Generowanie szkiców plotera — `vsk`.

## fontmake i ufo2ft — budowa kroju

```bash
/danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/fontmake -u Krój-Regular.ufo -o ttf otf --output-dir build
```

Narzędzia kroju z tego środowiska: `fontmake`, `glyphs2ufo`, `ufolint`, `fontbakery`, `pyftsubset`,
`ttx`. Samodzielne paczki: `fontc` (szybsza budowa), `fonttools`, `pyftsubset`, `fontspector`.

## Jinja2 i WeasyPrint — dokument z danych

```python
from jinja2 import Template
from weasyprint import HTML
html = Template(open("oferta.html.j2", encoding="utf-8").read()).render(klient="Firma XYZ", pozycje=[])
HTML(string=html, base_url=".").write_pdf("oferta.pdf")
```

`base_url` jest potrzebny, gdy szablon odwołuje się do obrazów i krojów ścieżkami względnymi. Plik
HTML czytany z dysku musi mieć `<meta charset="utf-8">` — bez niego WeasyPrint czyta go jako Latin-1
i polskie litery w PDF stają się krzakami (sprawdzone). Pełne opcje CLI — paczka `weasyprint`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-druk` · danaco-id-0600 · plik `references/biblioteki.md`
