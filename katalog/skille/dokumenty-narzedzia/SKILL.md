---
name: dokumenty-narzedzia
description: "Pięć bibliotek Pythona ze środowiska „dokumenty\" (`srodowisko-dokumenty`), każda z małym, jednofunkcyjnym poleceniem CLI obok głównego użycia jako biblioteka — `filetype` (rozpoznanie typu pliku po sygnaturze bajtowej, nie po rozszerzeniu), `latex2mathml`/`latex2text` (LaTeX na MathML albo na czysty tekst Unicode), `pypdfium2` (renderowanie stron PDF do obrazu, ekstrakcja tekstu i metadanych przez silnik PDFium Google'a), `tifffile` (odczyt obrazów i metadanych wielostronicowych plików TIFF). Sięgaj po ten skill, gdy trzeba: sprawdzić prawdziwy typ pliku bez ufania rozszerzeniu, wstawić wzór matematyczny z LaTeX-a do strony HTML (MathML) albo do zwykłego tekstu/raportu, szybko wyciągnąć tekst/metadane/podgląd PNG z PDF-a bez zewnętrznego procesu, albo odczytać wymiary/liczbę stron/typ danych pliku TIFF (skan, mikroskopia, grafika techniczna) z poziomu Pythona."
---

# dokumenty-narzedzia — typ pliku, wzory, szybki PDF, TIFF

Pięć małych bibliotek ze środowiska `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko`
(interpreter `…/srodowisko/bin/python3`; polecenia CLI są też w `/danaco-nexus/danaco-programs/bin`). Bez modeli
AI, bez sieci. Wersje sprawdzone 02.10.2026: filetype 1.2.0, latex2mathml 3.81.1, pylatexenc 2.11,
pypdfium2 5.13.0 (PDFium 153.0.7999.0), tifffile 2026.9.15. Brak `pip` w środowisku — wersję
sprawdzaj `python3 -c "import x; print(x.__version__)"`.

Każde z tych narzędzi ma jedną granicę, której nieznajomość daje błędny wynik **z kodem 0**.
Najważniejsze, sprawdzone na serwerze:

| Narzędzie | Cicha pułapka |
|---|---|
| `filetype` | docx przemianowany na `.pdf` → „docx” (dobrze), ale CSV, SVG, JSON, pusty plik → „determination failure” z kodem 0; nie wykrywa doklejonego archiwum (poliglota) |
| `latex2mathml` | `aligned`, nieznane makra (`\SI`, `\foo`), niedomknięte `{` — wynik bez błędu, z `<mi>\foo</mi>` lub `<mi>&</mi>` w MathML |
| `latex2text` | `\frac{a+b}{c}` → `a+b/c` (gubi nawiasy — zmienia znaczenie) |
| `pypdfium2` | tekst z łącznikami przeniesień (`fa‐\r\nchowo`); CLI `render` domyślnie uruchamia 32 procesy |
| `tifffile` | LZW, Deflate, CCITT G4 (typowe skany) — `imread` kończy się `requires the 'imagecodecs' package` (pakietu brak) |

## 1. `filetype` — typ pliku po sygnaturze

```bash
filetype -f plik1 plik2 …          # "plik: rozszerzenie (mime)"; nierozpoznane: "File type determination failure."
```
```python
import filetype
t = filetype.guess("plik")          # None dla nierozpoznanych — zawsze sprawdzaj
```

Sprawdzone 02.10.2026 (`filetype` vs systemowe `file --mime-type`):

| Plik | filetype | file |
|---|---|---|
| `dokument.docx` przemianowany na `zmieniony.pdf` | docx | docx |
| EPUB | epub (`application/epub+zip`) | — |
| WebP, AVIF, ZIP | rozpoznane | rozpoznane |
| CSV, SVG, pusty plik | **failure, kod 0** | text/plain, image/svg+xml, octet-stream |
| WebP z doklejonym ZIP (`cat obraz.webp a.zip`) | webp | webp — a `unzip -l` widzi archiwum |
| tekst zaczynający się `%PDF-1.4` | pdf | — |

Wnioski:
- `filetype` zna tylko formaty binarne z sygnaturą (obrazy, wideo, audio, archiwa, PDF, OOXML,
  EPUB, czcionki). Formaty tekstowe (CSV, JSON, SVG, HTML, XML) — `file --mime-type` albo próba parsowania.
- Sygnatura mówi „jaki to prawdopodobnie format”, nie „czy plik jest poprawny” ani „czy jest
  bezpieczny”.
- 20 wywołań CLI — 0,36 s (start Pythona); w pętli po tysiącach plików używaj biblioteki, nie CLI.

**Przepis — kontrola pliku przyjmowanego od klienta (upload, załącznik):**
1. Rozmiar w granicy (np. ≤ 20 MB) — przed czytaniem czegokolwiek.
2. `filetype.guess` ∈ biała lista (`image/jpeg`, `image/png`, `application/pdf`, …); rozszerzenie
   z nazwy ignoruj, nadaj własne z wyniku.
3. Pełne sparsowanie właściwym narzędziem: PDF — `qpdf --check` lub `pypdfium2.PdfDocument`; obraz —
   otwarcie i **ponowne zakodowanie** (`magick in -strip out.png`), co usuwa doklejone dane
   (poliglota z tabeli) i metadane.
4. Dopiero zakodowaną ponownie kopię przekazuj dalej.

## 2. `latex2mathml` — wzór do HTML

```bash
latex2mathml -t '\sum_{i=1}^{n} i^2'          # inline (display="inline")
latex2mathml -b -t '\int_0^1 f(x)\,dx'        # blokowy (display="block")
echo '\alpha+\beta' | latex2mathml -s         # ze stdin
```
MathML Core renderują natywnie Firefox, Safari i Chrome/Edge od wersji 109 — bez MathJax/KaTeX.
Czytniki ekranu czytają MathML, a obrazka wzoru — nie; dlatego na stronę WWW wzór jako MathML, nie PNG.

Co działa, a co nie (sprawdzone 02.10.2026, wszystkie przypadki kod 0):

| Konstrukcja | Wynik |
|---|---|
| `\frac`, `\sqrt`, `\sum_{}^{}`, `\mathbb{R}` (ℝ), `\operatorname{sgn}`, `\text{dla } x` | poprawny |
| `pmatrix`, `cases`, `array{rl}`, `align*` | poprawny `<mtable>` |
| `aligned` | **zły**: `&` jako `<mi>&</mi>`, wiersze przez `mspace linebreak` — zamień na `align*` lub `array{rl}` |
| `\SI{5}{\metre}`, dowolne nieznane makro | **zły**: `<mi>\SI</mi>` — rozwiń makro ręcznie (`5\,\mathrm{m}`) |
| `\frac{1}{2` (niedomknięty) | po cichu „naprawiony” — sprawdź źródło |
| `3,14` | `<mn>3</mn><mo>,</mo><mn>14</mn>` — przeglądarka doda odstęp po przecinku jak po operatorze |

**Polski przecinek dziesiętny.** W LaTeX-u piszemy `3{,}14`; w MathML trzeba scalić liczbę:
```python
import re, subprocess
m = subprocess.run(["latex2mathml", "-t", r"\pi \approx 3{,}14"], capture_output=True, text=True).stdout
m = re.sub(r"<mn>(\d+)</mn>(?:<mrow>)?<mo>&#x0002C;</mo>(?:</mrow>)?<mn>(\d+)</mn>", r"<mn>\1,\2</mn>", m)
```
Po zamianie: `<mn>3,14</mn>` — jedna liczba, bez odstępu.

**Kontrola wyniku (obowiązkowa, bo błędy nie zmieniają kodu wyjścia):**
```bash
latex2mathml -t "$WZOR" | /usr/bin/grep -nE '<mi>\\|<mi>&amp;</mi>|<mi>&</mi>' && echo "WZÓR DO POPRAWY"
```
Potem obejrzyj stronę w przeglądarce (np. `shot-scraper`/Playwright) — przy kilkudziesięciu wzorach
zrzut ekranu jest jedynym pewnym sprawdzeniem.

## 3. `latex2text` (pylatexenc) — LaTeX do zwykłego tekstu

```bash
latex2text --code '\textbf{Pogrubiony} tekst i $\alpha+\beta$'   # → Pogrubiony tekst i α+β
latex2text --math-mode remove plik.tex                             # proza bez wzorów
```
```python
from pylatexenc.latex2text import LatexNodes2Text     # moduł to pylatexenc, nie latex2text
LatexNodes2Text(math_mode="remove").latex_to_text(tex)
```
Do czego się nadaje: **proza** z pliku `.tex` (streszczenie, indeks wyszukiwania, liczenie słów,
podgląd), litery greckie i symbole na Unicode. Do czego nie: zapis wzorów dla człowieka —
sprawdzone: `\frac{a+b}{c}` → `a+b/c` (znaczenie zmienione), `\sum_{i=1}^n` → `∑_i=1^n`.
Jeśli wzór ma trafić do tekstu czytanego przez ludzi, zostaw LaTeX (`with-delimiters`) albo daj MathML.

## 4. `pypdfium2` — szybki render i tekst z PDF

```python
import pypdfium2 as pdfium
pdf = pdfium.PdfDocument("plik.pdf")             # hasło: PdfDocument(p, password="…")
for i, strona in enumerate(pdf):
    strona.render(scale=150/72).to_pil().save(f"s{i+1}.png")   # scale = DPI / 72
    tekst = strona.get_textpage().get_text_range()
```

Pomiary 02.10.2026 (A4, tekst w dwóch kolumnach, 5 stron, biblioteka, jeden wątek):

| DPI (`scale`) | Rozmiar | Czas na stronę |
|---|---|---|
| 72 (1.0) | 596 × 842 | 5 ms |
| 150 (2.083) | 1241 × 1754 | 6 ms |
| 300 (4.167) | 2481 × 3508 | 22 ms |
| `pdftoppm -r 300` (Poppler) dla porównania | 2481 × 3508 | 440 ms |

PDFium jest ok. 20 razy szybszy od Popplera. Obraz różni się wygładzaniem krawędzi (średnio
5,7/255 na piksel, 3,5% pikseli różni się o > 64) — do podglądu, miniatur i OCR bez znaczenia; przy
kontroli materiału do druku porównaj z rasteryzatorem RIP-u, czyli `gs`/`pdftoppm`.

Dobór DPI: miniatura 72; podgląd ekranowy i OCR czystego tekstu 150–200; OCR drobnego druku i
kontrola druku 300. Powyżej 300 czas i pamięć rosną z kwadratem, a OCR nie zyskuje.

**Tekst — co trzeba poprawić po ekstrakcji** (sprawdzone na PDF z WeasyPrint z dzieleniem wyrazów):
wynik `'…rozstrzyganych fa‐\r\nchowo…'` — wiersze kończą się `\r\n`, przeniesienia zostają jako
U+2010. Ligatura `ﬁ` wychodzi poprawnie jako `fi`, polskie znaki bez strat.
```python
import re
t = t.replace("\r\n", "\n")
t = re.sub(r"(\w)[‐­-]\n(\w)", r"\1\2", t)   # scal przeniesienia
t = re.sub(r"(?<!\n)\n(?!\n)", " ", t)                   # wiersze w akapity
```
Uwaga: scalanie usuwa też prawdziwy łącznik na końcu wiersza (`biało-\nczerwony` → `białoczerwony`);
przy nazwach złożonych sprawdź wynik. PDF bez warstwy tekstowej (skan) zwraca pusty tekst — wtedy OCR
(`tesseract`, `ocrmypdf`, skill `paddleocr`).

**CLI:**
```bash
pypdfium2 pdfinfo plik.pdf                          # strony, wersja, producent, rozmiar strony w pt
pypdfium2 extract-text plik.pdf                     # tekst z nagłówkami "# Page N"
pypdfium2 toc plik.pdf                              # zakładki
pypdfium2 extract-images plik.pdf -o KATALOG        # flaga to -o/--output-dir, nie --dir
mkdir -p podglad && pypdfium2 render plik.pdf -o podglad --scale 2.083 -f png --processes 8
```
`render` wymaga **istniejącego** katalogu (`ValueError: Output path is not an existing directory`
— to nie awaria programu). Domyślnie zapisuje JPG i dla dokumentów powyżej 4 stron uruchamia
równolegle **32 procesy** — na współdzielonym serwerze zawsze `--processes 8` albo `--linear`.
Sprawdzone: 5 stron 300 dpi w 0,45 s.

## 5. `tifffile` — metadane skanów i obrazów naukowych

`tifffile` bez pakietu `imagecodecs` **nie dekoduje** skompresowanych TIFF (LZW, Deflate, JPEG,
CCITT G4 — czyli większości skanów) — sprawdzone 02.10.2026. Odczyt metadanych działa zawsze:

```python
import tifffile
with tifffile.TiffFile("skan.tif") as tf:
    for i, p in enumerate(tf.pages):
        r = p.tags.get("XResolution")
        dpi = r.value[0] / r.value[1] if r else None
        print(i + 1, p.shape, p.dtype, p.bitspersample, p.compression.name, p.photometric.name, dpi)
```
Wynik dla plików z `magick`: `(1754, 1241) uint8 8 LZW MINISBLACK 150.0` i
`(1754, 1241) bool 1 CCITTFAX4 MINISBLACK 150.0`.

Piksele skompresowanych TIFF czytaj Pillow (to samo środowisko, ma libtiff):
```python
from PIL import Image, ImageSequence
im = Image.open("skan.tif")                 # im.info["compression"] → 'tiff_lzw' / 'group4', im.info["dpi"]
strony = [s.copy() for s in ImageSequence.Iterator(im)]
```
`tifffile` zostaw do tego, w czym jest najlepszy: serie OME-TIFF, piramidy rozdzielczości, stosy
mikroskopowe, obrazy 16-bitowe i zmiennoprzecinkowe.

**Kryteria jakości skanu do archiwum** (co sprawdzać w metadanych):
- Rozdzielczość: tekst 300 dpi (min. 200), drobny druk i grafika 400–600; `dpi=None` albo 72 to
  zwykle błąd eksportu — OCR i druk dostaną złą skalę.
- Głębia: tekst czarno-biały 1 bit + G4 (najmniejszy), dokument z pieczątkami i podpisami 8-bit
  szarości lub 24-bit kolor — progowanie do 1 bitu niszczy kolor pieczęci.
- Kompresja bezstratna (NONE, LZW, Deflate, G4). JPEG w TIFF do archiwum — nie.
- Wielostronicowy: liczba stron zgodna z oryginałem. Pułapka sprawdzona: `magick a.tif b.tif wiele.tif`
  bez `-compress` zapisał strony bez kompresji (2,45 MB zamiast 0,52 MB) — dodawaj `-compress lzw`
  (lub `group4` dla 1 bitu).

CLI `tifffile PLIK` wymaga `matplotlib` (brak) — kończy się `ImportError` z kodem 0; nie używaj.

## 6. Łączenie z innymi programami

- Weryfikacja przyjmowanych plików: `filetype` → `qpdf --check` / `magick` (ponowne kodowanie).
- PDF: `pypdfium2` do masowych miniatur i tekstu; `pdftotext -layout` (skill `pdftotext`), gdy
  potrzebny układ kolumn; `docling` (skill `python-dokumenty`) do struktury (nagłówki, tabele);
  `qpdf`/`pdfcpu` do operacji na strukturze.
- Wzory: `latex2mathml` na stronę WWW; `tectonic`/`typst` do dokumentu z numeracją równań.
- TIFF: `tifffile`/Pillow do kontroli, `vips`/`magick` do konwersji, `ocrmypdf` do PDF z OCR.

## 7. Kontrola jakości wyniku

| Zadanie | Sprawdzenie |
|---|---|
| typ pliku | wynik ≠ failure; dla tekstowych `file --mime-type`; ponowne kodowanie obrazu |
| MathML | `grep '<mi>\\'` i `<mi>&</mi>` = 0 trafień; zrzut strony w przeglądarce |
| tekst z PDF | brak `‐\n`, liczba znaków na stronę > 0 (inaczej skan → OCR) |
| render PDF | wymiary = DPI × rozmiar strony / 72; `pdfinfo` ma tyle stron, ile plików |
| TIFF | dpi ≥ 300 dla tekstu, kompresja bezstratna, liczba stron zgodna |

Licencje: filetype, latex2mathml, pylatexenc — MIT; pypdfium2 — Apache-2.0/BSD-3-Clause, PDFium
BSD-3-Clause; tifffile — BSD-3-Clause.
