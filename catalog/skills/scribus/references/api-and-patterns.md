---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/api-and-patterns.md
temat: "API modułu scribus: stałe papieru i jednostek, kolory, ramki, tekst, obrazy, strony, eksport PDF; wzór katalogu z danych"
---

# API modułu scribus i wzorce składu

## Kiedy czytać ten plik

Sięgnij tu, gdy piszesz własny skrypt składu (nie wystarczają wzory z `scripts/`, opisane w `document-templates.md`): potrzebujesz
stałych papieru, funkcji ramek i tekstu, kolumn i przepływu tekstu, warstw, ustawień `PDFfile` albo
pętli katalogu z danych. Opisy funkcji zgadzają się z `__doc__` Scribusa 1.6.6 na serwerze.

Gotowe funkcje na tym API (dokument w mm ze spadem, style, ramki z polską typografią, kontrola przepełnienia, eksport PDF/X)
są w `scripts/skladlib.py`; surowe API poniżej służy, gdy trzeba zrobić coś, czego biblioteka nie obejmuje.

## Dokument i jednostki

```python
scribus.newDocument(rozmiar, (lewy, prawy, gorny, dolny), scribus.PORTRAIT, 1,
                    scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
```

| Stała | Znaczenie |
|---|---|
| `UNIT_MILLIMETERS`, `UNIT_POINTS`, `UNIT_INCHES`, `UNIT_PICAS` | jednostka dokumentu |
| `PAPER_A4`, `PAPER_A3`, `PAPER_LETTER`… | rozmiar **w punktach** — tylko z `UNIT_POINTS` |
| `PAPER_A0_MM`…`PAPER_A9_MM`, `PAPER_B0_MM`…`PAPER_B10_MM` | rozmiar w milimetrach — z `UNIT_MILLIMETERS` |
| `PORTRAIT`, `LANDSCAPE` | orientacja |
| `PAGE_1`, `PAGE_2`, `PAGE_3`, `PAGE_4` | pojedyncze strony, rozkładówki, składanki |

Najprościej podawać rozmiar krotką w jednostce dokumentu: `(148, 210)` dla A5 w milimetrach.

## Strony

- `scribus.newPage(-1)` dokłada stronę na końcu — jedyna pewna metoda budowy wielu stron;
  parametr `numPages` w `newDocument` przy `PAGE_1` nie tworzy stron dostępnych dla `gotoPage`.
- `scribus.gotoPage(n)` liczy od 1; `scribus.pageCount()` podaje liczbę stron.

## Kolory

| Funkcja | Zakres wartości |
|---|---|
| `defineColorCMYKFloat(nazwa, c, m, y, k)` | procenty 0–100 — używaj do kolorów marki |
| `defineColorCMYK(nazwa, c, m, y, k)` (dawniej `defineColor`) | 0–255, nie procenty: 70 to ok. 27% |
| `defineColorRGB(nazwa, r, g, b)` | 0–255 |
| `setFillColor`, `setLineColor`, `setTextColor` | kolor nazwany dla obiektu; `"None"` usuwa obrys |

Wartości CMYK dla koloru RGB marki i ocenę, czy mieści się w gamucie druku, daje `transicc`.

## Ramki, tekst, obrazy

| Funkcja | Do czego |
|---|---|
| `createRect(x, y, w, h)`, `createText(…)`, `createImage(…)` | nowe ramki, zwracają nazwę obiektu |
| `setText(tekst, r)`, `setFontSize(pt, r)`, `setFont(nazwa, r)` | treść i krój; nazwa kroju z `getFontNames()` (np. `Inter Bold`) |
| `setLineSpacing(pt, r)`, `setTextAlignment(scribus.ALIGN_BLOCK, r)` | interlinia, wyrównanie |
| `createCharStyle`, `createParagraphStyle`, `setParagraphStyle(nazwa, r)` | style znaków i akapitu (wzór: `skladlib.styl_akapitu`) |
| `textOverflows(r)`, `getTextLines(r)`, `hyphenateText(r)` | przepełnienie ramki, liczba wierszy, dzielenie wyrazów |
| `setBleeds(l, p, g, d)` | spad dokumentu w jednostce dokumentu |
| `setColumns(n, r)`, `setColumnGap(mm, r)` | kolumny w ramce |
| `linkTextFrames(r1, r2)` | przepływ długiego tekstu przez ramki i strony |
| `loadImage(sciezka, r)`, `setScaleImageToFrame(True, True, r)` | obraz dopasowany proporcjonalnie do ramki |
| `fileExists(sciezka)` | sprawdź obraz przed `loadImage`, żeby brak pliku nie przerwał pętli |
| `createLayer(n)`, `setActiveLayer(n)`, `rotateObject(st, o)`, `groupObjects([…])` | warstwy i transformacje |
| `saveDocAs(sciezka)` | zapis `.sla` do dalszej ręcznej edycji (osobno od eksportu PDF) |

Bez `setFont` tekst idzie krojem `DejaVuSans`. Nazwy krojów w Scribusie bywają inne niż w `fc-list`.

## Eksport PDF

```python
pdf = scribus.PDFfile()
pdf.file = "/bezwzgledna/sciezka/wynik.pdf"
pdf.version = 12            # 10 PDF/X-4, 11 PDF/X-1a, 12 PDF/X-3, 13 PDF 1.3, 14 PDF 1.4, 15 PDF 1.5
pdf.resolution = 300
pdf.useDocBleeds = False
pdf.bleedt = pdf.bleedb = pdf.bleedl = pdf.bleedr = 3
pdf.cropMarks = True
pdf.save()
```

Nazwanych stałych w rodzaju `PDFVersion_X3` nie ma. PDF/X-3 ze Scribusa ma prawdziwy OutputIntent
„ISO Coated v2 300% (basICColor)” i osadzone kroje; zmiana `pdf.printprofc` przed `save()` nie
zmienia profilu w pliku — inny profil drukarni ustaw konwersją `gs`.

## Wzór: katalog produktowy z danych

```python
import json, os, scribus
K = os.environ["SKLAD_KATALOG"]
produkty = json.load(open(os.path.join(K, "produkty.json"), encoding="utf-8"))
scribus.newDocument((210, 297), (15, 15, 15, 15), scribus.PORTRAIT, 1,
                    scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
for _ in produkty[1:]:
    scribus.newPage(-1)
for nr, p in enumerate(produkty, start=1):
    scribus.gotoPage(nr)
    t = scribus.createText(15, 15, 180, 15); scribus.setText(p["nazwa"], t); scribus.setFontSize(24, t)
    obraz = os.path.join(K, p["obraz"])
    if scribus.fileExists(obraz):
        r = scribus.createImage(15, 40, 100, 100); scribus.loadImage(obraz, r)
        scribus.setScaleImageToFrame(True, True, r)
pdf = scribus.PDFfile(); pdf.file = os.path.join(K, "katalog.pdf"); pdf.version = 12; pdf.save()
```

Uruchom przez `scripts/sklad.sh katalog.py`. Wiele dokumentów składaj w jednym uruchomieniu — start
Xvfb i Qt trwa kilka sekund, sam skład ułamek sekundy.

## Komunikaty i przyczyny

| Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| `qt.qpa.xcb: could not connect to display`, `Aborted` | brak ekranu | `xvfb-run -a` (robi to `sklad.sh`) |
| `Python script X does not exist, aborting` | ścieżka względna w `-py` | ścieżka bezwzględna |
| `SystemError: Cannot write the File` przy kodzie 0 | ścieżka względna w `pdf.file` (katalog roboczy to katalog programu) | ścieżka od `SKLAD_KATALOG` |
| `IndexError: Page number out of range` | `gotoPage` na nieistniejącą stronę | `newPage(-1)`, `pageCount()` |
| strona 1686,61 × 2386,77 pt zamiast A4 | `PAPER_A4` z `UNIT_MILLIMETERS` | krotka w mm albo `PAPER_A4_MM` |
| `qt.glx: qglx_findConfig: Failed to finding matching FBConfig` | brak OpenGL pod Xvfb | nieszkodliwe |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/api-and-patterns.md`
