---
name: python-druk
description: "Uruchamia Pythona 3.13 ze środowiskiem do PDF, druku i wektorów: pikepdf (łączenie, metadane, strony), img2pdf (obrazy do PDF bez rekompresji), WeasyPrint z Jinja2 (dokumenty z danych), psd-tools (warstwy PSD), PyMuPDF (podgląd i tekst stron), picosvg, CairoSVG, skia-python, drawbot-skia, vpype, fontmake, vtracer. Zawiera preflight PDF przed drukarnią (spady, fonty, ppi, kolor). Używaj zawsze, gdy skrypt ma przetwarzać PDF z logiką warunkową, złożyć zdjęcia w PDF bez utraty jakości, odczytać PSD, sprawdzić plik przed drukiem albo rysować grafikę programowo w Pythonie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (python-druk, img2pdf); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0600
  program: python-druk
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "Python 3.13.15"
---

# python-druk — Python do PDF, druku i wektorów

`python-druk` to interpreter środowiska `/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko`
(nakładka wywołuje go pełną ścieżką, bo dowiązanie gubiło pakiety). Sięgaj po niego, gdy operacja na
PDF lub grafice wymaga pętli, warunków albo danych — proste jednorazowe operacje szybciej zrobią
narzędzia wiersza poleceń.

## Na tym serwerze

| Biblioteka | Wersja (10.10.2026) | Do czego |
|---|---|---|
| pikepdf | 10.13.0 | łączenie, wybór i obrót stron, metadane, obrazy w PDF |
| img2pdf (także polecenie `img2pdf`) | 0.6.3 | JPEG i PNG do PDF bez dekodowania |
| weasyprint | 70.0 | HTML i CSS do PDF z Pythona (z Jinja2 3.1.6) |
| psd-tools | 1.19.0 | odczyt warstw i spłaszczenie PSD |
| PyMuPDF (`pymupdf`) | 1.28.2 | podgląd strony jako PNG, tekst strony |
| vtracer | 0.6.15 | wektoryzacja kolorowa (osobne polecenie `vtracer`) |
| picosvg, CairoSVG | 0.23.0, 2.9.1 | spłaszczenie SVG; SVG do PDF i PNG |
| skia-python, drawbot-skia | 144.0, 0.5.1 | rysowanie programowe |
| vpype | 1.15.0 | ścieżki dla plotera |
| fontmake, ufo2ft, fontbakery, fonttools | 3.12.1, 3.9.0, 1.1.0, 4.66.0 | budowa i kontrola krojów |

Kiedy co innego: łączenie i hasła PDF jedną komendą — `qpdf`, `pdfcpu`; konwersja do CMYK i PDF/X —
`gs`; HTML do PDF z wiersza poleceń — `weasyprint`; skład DTP z ręcznym układem — `scribus`, `typst`;
wektoryzacja kolorowa — `vtracer`, jednokolorowa — `potrace`; zmiana warstw PSD i zapis do PSD —
`photopea`; raster SVG — `resvg`.

## Wywołanie

```bash
python-druk skrypt.py
python-druk -c 'import pikepdf; print(pikepdf.__version__)'
img2pdf zdjecie1.jpg zdjecie2.jpg -o katalog.pdf
```

Polecenia pomocnicze środowiska (`picosvg`, `cairosvg`, `vpype`, `fontmake`, `psd-tools`, `pymupdf`)
leżą w `…/python-druk/srodowisko/bin/` i nie mają nakładek w `bin/` — wywołuj je pełną ścieżką.

## Przepisy

### Biblioteki środowiska się ładują

```bash przepis
python-druk -c 'import pikepdf, pymupdf, img2pdf, weasyprint, psd_tools, vtracer, skia, cairosvg; print("środowisko ok", pikepdf.__version__)'
# oczekiwane: środowisko ok 10.13.0
```

### Zdjęcie do PDF bez rekompresji (img2pdf)

```bash przepis
python-druk -c "from PIL import Image; Image.radial_gradient('L').resize((600, 400)).convert('RGB').save('zdj.jpg', quality=85)"
img2pdf zdj.jpg -o zdj.pdf
python-druk -c "import pikepdf; p = pikepdf.open('zdj.pdf'); im = list(p.pages[0].get_images().values())[0]; print(im.Filter, 'identyczny', im.read_raw_bytes() == open('zdj.jpg', 'rb').read())"
# oczekiwane: /DCTDecode identyczny True
```

Strumień JPEG w PDF jest bajtowo tym samym plikiem — żadnej utraty jakości. Inne konwertery
(`magick`, LibreOffice) dekodują i kodują ponownie.

### Łączenie PDF i metadane (pikepdf)

```bash przepis
python-druk -c "import pikepdf; p = pikepdf.new(); p.add_blank_page(); p.add_blank_page(); p.save('a.pdf')"
cp a.pdf b.pdf
python-druk -c "
import pikepdf
a = pikepdf.open('a.pdf'); b = pikepdf.open('b.pdf')
a.pages.extend(b.pages)
with a.open_metadata() as m:
    m['dc:title'] = 'Oferta Danaco'
a.save('razem.pdf')
r = pikepdf.open('razem.pdf')
print('stron', len(r.pages), r.open_metadata()['dc:title'])
"
# oczekiwane: stron 4 Oferta Danaco
```

`pikepdf.open()` trzyma plik otwarty — wynik zapisuj pod inną nazwą niż źródło. Obiekt `Pdf` trzymaj
w zmiennej, dopóki czytasz jego strony i obrazy: wyrażenie `pikepdf.open(…).pages[0]` kończy się błędem
`object … destroyed`, bo dokument zostaje zwolniony.

### Warstwy PSD i podgląd (psd-tools)

```bash przepis
M=/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups
python-druk -c "
from psd_tools import PSDImage
psd = PSDImage.open('$M/iPhone7Hand_2/iphone 7 mockup PSD.psd')
print('dokument', psd.width, psd.height)
for w in psd.descendants():
    print(w.kind, w.name, w.bbox)
psd.composite().save('podglad.png')
"
# oczekiwane: dokument 846 1340
# oczekiwane: smartobject PUT YOUR DESIGN HERE (349, 105, 706, 738)
```

### Preflight ulotki ze spadem przed drukarnią

```bash przepis
python-druk -c "from PIL import Image; Image.radial_gradient('L').resize((600, 400)).convert('RGB').save('zdj.jpg')"
printf '<meta charset="utf-8"><style>@page { size: A5; margin: 12mm; bleed: 3mm; marks: crop cross } img { width: 100mm }</style><h1>Zażółć gęślą jaźń</h1><img src="zdj.jpg">' > ulotka.html
python-druk -c "from weasyprint import HTML; HTML('ulotka.html').write_pdf('ulotka.pdf')"
python-druk "$SKILL_DIR/scripts/kontrola-druku.py" ulotka.pdf
# oczekiwane: netto 148.0x210.0 mm, spad 3.0 mm
# oczekiwane: za mała rozdzielczość do druku
# oczekiwane: wynik: ok z ostrzeżeniami
```

Zdjęcie 600 px na 100 mm to 152 ppi — za mało do offsetu (wymóg 300, minimum 250, poniżej 150 błąd
i kod 1). Żadna konwersja tego nie naprawi: podmień źródło. Konwersja do CMYK, czysta czerń tekstu
i PDF/X-4 — paczka `gs`; `weasyprint --pdf-variant pdf/x-1a` daje tylko etykietę bez OutputIntent.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| krzaki zamiast polskich liter w PDF z WeasyPrint | plik HTML bez deklaracji kodowania czytany jako Latin-1 | `<meta charset="utf-8">` w szablonie |
| `DeprecationWarning` przy `import fitz` | stara nazwa modułu | `import pymupdf` |
| `DeprecationWarning: Page.images is deprecated` | nowe API pikepdf | `Page.get_images()` |
| `operation … attempted on object of type destroyed` | dokument zwolniony w trakcie wyrażenia | `p = pikepdf.open(…)` w osobnej zmiennej |
| `No module named picosvg.__main__` | pakiet bez trybu `-m` | polecenie `…/srodowisko/bin/picosvg` |
| `import pikepdf` nie działa w `python3` | to inne środowisko | zawsze `python-druk` |
| WeasyPrint nie widzi obrazu z szablonu tekstowego | brak `base_url` | `HTML(string=…, base_url=".")` |

WeasyPrint nie wykonuje JavaScriptu i nie pobiera zasobów z sieci w piaskownicy — szablon musi być
statycznym HTML z lokalnymi ścieżkami.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/kontrola-druku.py](scripts/kontrola-druku.py) | przed wysłaniem PDF do drukarni: spady, fonty, ppi i przestrzeń barw obrazów, OutputIntent |
| [references/biblioteki.md](references/biblioteki.md) | gdy potrzebujesz psd-tools, PyMuPDF, picosvg, CairoSVG, skia, drawbot, vpype, fontmake albo szablonu Jinja2 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-druk` · danaco-id-0600 · plik `SKILL.md`
