---
name: python-druk
description: "Środowisko Pythona do pracy z PDF i wektorami na serwerze Danaco Nexus — WeasyPrint (HTML/CSS→PDF: oferty, faktury, księga znaku, dokumenty z polskimi znakami i numeracją stron), pikepdf i PyMuPDF (metadane, łączenie, renderowanie podglądu, ekstrakcja tekstu), vtracer (bitmapa→SVG), img2pdf (obrazy→PDF bezstratnie), fontTools (subsetting fontów do WOFF2/web). Sięgaj po ten skill, gdy trzeba wygenerować PDF programowo z szablonu HTML z danymi (nie ręcznym składem — do tego Scribus), przetworzyć PDF w Pythonie (metadane, scalanie, podgląd), zwektoryzować logo z bitmapy, albo przygotować font do stron WWW."
---

# python-druk — środowisko Pythona do PDF i wektorów

## 1. Do czego służy i kiedy sięgać

`python-druk` to środowisko Pythona (`/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python`) z zestawem bibliotek do pracy z dokumentami PDF i grafiką wektorową **programowo, z pełnią logiki Pythona** — w przeciwieństwie do samodzielnych narzędzi CLI (`pdfcpu`, `gs`), tutaj masz pętle, warunki, dane z bazy/CSV, wszystko w jednym skrypcie.

**Najważniejsze narzędzie w tym środowisku: WeasyPrint** — silnik HTML/CSS→PDF. To naturalny wybór do każdego dokumentu, który da się opisać stylowanym HTML-em (oferta, faktura, raport, księga znaku, certyfikat) — piszesz szablon jak stronę WWW (z pełnym CSS: `@page`, liczniki stron, `@font-face`, `page-break`), wypełniasz danymi (Jinja2/f-string), renderujesz do PDF jednym wywołaniem.

**Pozostałe biblioteki**:
- **pikepdf** (nakładka na QPDF) — metadane, łączenie/scalanie stron, edycja niskopoziomowa istniejących PDF-ów w Pythonie (gdy `pdfcpu` nie wystarcza, bo potrzeba logiki warunkowej).
- **PyMuPDF (moduł `fitz`, przemianowany na `pymupdf`)** — renderowanie strony PDF do obrazu, ekstrakcja tekstu, **bardzo szybkie**, ale **ma inną licencję niż reszta środowiska — patrz krytyczne ostrzeżenie w sekcji 5, to najważniejsza rzecz do zapamiętania w tym skillu**.
- **vtracer** — wektoryzacja bitmapy (PNG/JPEG) do SVG (kontury ze ścieżkami Béziera) — do zamiany zeskanowanego/rastrowego logo na wektor.
- **img2pdf** — konwersja obrazów do PDF **bezstratnie** (bez rekompresji JPEG-a w środku, w przeciwieństwie do wielu innych konwerterów).
- **fontTools** — manipulacja plikami fontów: subsetting (obcięcie do używanych znaków — drastyczna redukcja rozmiaru pod web), konwersje formatów.
- **picosvg** — normalizacja SVG do płaskiej postaci (bez grup/transformacji zagnieżdżonych) — przydatne przed dalszym programowym przetwarzaniem SVG.
- **psd-tools** — odczyt plików PSD (Photoshop) programowo (nie testowano w tym przebiegu — brak przykładowego pliku PSD na serwerze; API dostępne, patrz `references/`).

**Kiedy NIE używać i czym zastąpić**:
- **Ręczny skład DTP z precyzyjnym pozycjonowaniem elementów** (broszura, katalog z niestandardowym układem) → `scribus` — WeasyPrint układa jak przeglądarka (przepływ CSS), nie jak program DTP z absolutnym pozycjonowaniem punkt-po-punkcie.
- **Renderowanie SVG do PNG** → `resvg` — dokładniejsze i szybsze niż cokolwiek w tym środowisku do tego zadania.
- **Kontrola/naprawa/szyfrowanie gotowego PDF z wiersza poleceń bez potrzeby logiki Pythona** → `pdfcpu` — prostsze, szybsze, bez narzutu uruchamiania interpretera.
- **Renderowanie strony PDF do obrazu, gdy liczy się licencja** (patrz sekcja 5) → `mutool draw`/`pdftoppm` zamiast PyMuPDF, jeśli kontekst użycia mógłby wymagać zgodności AGPL.

## 2. Uruchamianie na serwerze Nexusa

Interpreter: `/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python` (Python **3.13.15**). Polecenie `weasyprint` jest dodatkowo dostępne jako samodzielny CLI w `/danaco-nexus/danaco-programs/bin/weasyprint` (ten sam silnik, bez potrzeby pisania skryptu Pythona do prostego wywołania).

Wersje kluczowych bibliotek (potwierdzone `--version`/`__version__`): WeasyPrint **70.0**, pikepdf **10.13.0**, PyMuPDF **1.28.2**, vtracer (przez binding Rust, wersja generatora widoczna w nagłówku SVG: **0.6.12**), fontTools (aktualna z tego środowiska).

Praca bezokienna, tylko CPU, brak zależności sieciowych przy normalnym użyciu (WeasyPrint **nie ładuje** zasobów zewnętrznych przez internet w piaskownicy — lokalne ścieżki plików działają, `url()` do zdalnych zasobów wymagałoby pośrednika sieciowego). Operacje testowane (renderowanie 2-stronicowego PDF, subsetting fontu, wektoryzacja małej bitmapy) trwały dziesiątki-setki milisekund — `nice`/`timeout` niepotrzebne dla typowych dokumentów tekstowych; przy bardzo dużych/wielostronicowych dokumentach z wieloma obrazami czas rośnie proporcjonalnie.

## 3. Przegląd API istotnego w praktyce

**WeasyPrint (CLI lub Python)**:
```bash
weasyprint szablon.html wynik.pdf
weasyprint --pdf-variant pdf/a-3b szablon.html archiwum.pdf   # PDF/A do archiwizacji długoterminowej
```
```python
from weasyprint import HTML
HTML(filename="szablon.html").write_pdf("wynik.pdf")
```
CSS obsługiwany w pełni pod kątem druku: `@page { size: A4; margin: 20mm; @bottom-center { content: "Strona " counter(page) " z " counter(pages); } }`, `@font-face` (osadzanie własnego kroju — **ważne dla polskich znaków w niestandardowym foncie marki**, choć w przeciwieństwie do resvg/OpenSCAD, WeasyPrint **poprawnie realizuje fallback nawet bez `@font-face`**, patrz przepis 2), `page-break-before`/`page-break-inside: avoid` (kontrola łamania stron). `--pdf-variant` (lista: `pdf/a-1b`…`pdf/a-4f`, `pdf/ua-1`/`-2`, `pdf/x-1a`/`x-3`/`x-4`/`x-5g`) — do materiałów wymagających zgodności z konkretnym standardem archiwizacji/druku/dostępności.

**pikepdf**:
```python
import pikepdf
pdf = pikepdf.open("wejście.pdf")
with pdf.open_metadata() as meta:
    meta['dc:title'] = "Tytuł"
    meta['dc:creator'] = ["Autor"]
pdf.save("wyjście.pdf")

# łączenie
a = pikepdf.open("a.pdf"); b = pikepdf.open("b.pdf")
a.pages.extend(b.pages)
a.save("połączone.pdf")
```

**PyMuPDF (`import fitz` — ostrzeżenie deprecacji, docelowo `import pymupdf`)**:
```python
import fitz  # albo: import pymupdf as fitz
doc = fitz.open("plik.pdf")
pix = doc[0].get_pixmap(dpi=150)
pix.save("podglad.png")
tekst = doc[0].get_text()
```

**vtracer**:
```python
import vtracer
vtracer.convert_image_to_svg_py("logo.png", "logo.svg", colormode="color", mode="spline")
```

**img2pdf**:
```python
import img2pdf
with open("wynik.pdf", "wb") as f:
    f.write(img2pdf.convert(["zdjecie1.png", "zdjecie2.png"]))
```

**fontTools** (subsetting — CLI, nie trzeba pisać skryptu):
```bash
python -m fontTools.subset "font.ttf" --output-file="font-subset.ttf" --text="ABCĄĘĆŁŃÓŚŹŻ..."
```

**picosvg** — **binarne polecenie w `bin/` środowiska**, nie moduł `-m` (patrz pułapka w sekcji 5):
```bash
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/picosvg wejście.svg --output_file wyjście.svg
```

## 4. Przepisy krok po kroku (przetestowane na serwerze)

**1. Oferta PDF z HTML/CSS, polskimi znakami, własnym fontem i numeracją stron**
```bash
weasyprint oferta.html oferta.pdf
```
Szablon z `@font-face` (Inter z `/danaco-nexus/danaco-programs/zasoby/kroje`), `@page` z licznikiem `"Strona " counter(page) " z " counter(pages)`, tabelą, `page-break-before: always`. Wynik: 344 ms, PDF 27 965 B, **2 strony** (zgodnie z podziałem CSS), rozmiar `595.28×841.89pt` (dokładnie A4). Zweryfikowano `pdftotext -layout`: polskie znaki (`ąęćłńóśźż`) poprawnie wyekstrahowane z warstwy tekstowej PDF-a (nie jako obraz) — dobra bramka jakości, tekst jest przeszukiwalny.

**2. Kontrola fallbacku fontu — WeasyPrint radzi sobie lepiej niż resvg/OpenSCAD**
```bash
weasyprint bez-fontu.html bez-fontu.pdf   # CSS: font-family: sans-serif; bez @font-face
```
Wynik: tekst z polskimi znakami wyrenderowany **poprawnie i w pełni czytelnie**, bez ostrzeżeń, mimo generycznej nazwy `sans-serif` (potwierdzone przez `pdftotext`). **To pozytywny kontrast wobec resvg i OpenSCAD** (gdzie generyczne nazwy CSS potrafią spowodować zniknięcie tekstu) — WeasyPrint ma solidniejszy mechanizm dopasowania fontów przez fontconfig z realnym fallbackiem, nie trzeba się martwić generycznymi nazwami tak bardzo jak w innych narzędziach renderujących na tym serwerze. Mimo to, do pełnej kontroli typograficznej (konkretny krój marki) zawsze deklaruj `@font-face` jawnie.

**3. Edycja metadanych istniejącego PDF (pikepdf)**
```python
pdf = pikepdf.open("oferta.pdf")
with pdf.open_metadata() as meta:
    meta['dc:title'] = 'Oferta Nexus - test'
pdf.save("oferta-metadane.pdf")
```
Wynik: 51 ms, metadane potwierdzone odczytem zwrotnym (`dc:title` == wartość ustawiona).

**4. Podgląd PDF jako obraz + weryfikacja tekstu (PyMuPDF)**
```python
doc = fitz.open("oferta.pdf")
pix = doc[0].get_pixmap(dpi=150)
pix.save("strona1-podglad.png")
tekst = doc[0].get_text()
```
Wynik: 103 ms, PNG 1241×1754 (dokładnie A4 przy 150 DPI: 8.27in×150=1240,5 ≈ 1241), tekst wyekstrahowany zawiera polskie znaki — dobra, szybka bramka „czy PDF wygląda i czyta się poprawnie" bez zewnętrznego narzędzia.

**5. Wektoryzacja bitmapowego logo do SVG**
```python
vtracer.convert_image_to_svg_py("znak-bitmap.png", "znak-wektor.svg", colormode="color", mode="spline")
```
Wynik: PNG 100×100 (proste koło w kolorze marki) → SVG 1 328 B z pojedynczą ścieżką `<path fill="#4B3BFF" d="...">` — czysta wektoryzacja bez szumu, do prostych kształtów logo daje bardzo kompaktowy wynik. Na złożonych, zaszumionych bitmapach (skan) spodziewaj się więcej ścieżek i większego pliku — testuj `mode` (`spline`/`polygon`/`none`) i parametry progowania na reprezentatywnym materiale.

**6. Obrazy do PDF bez utraty jakości (katalog zdjęć jako jeden plik)**
```python
with open("obrazy.pdf", "wb") as f:
    f.write(img2pdf.convert(["znak-bitmap.png", "strona1-podglad.png"]))
```
Wynik: PDF z 2 stronami, każda strona = jeden obraz osadzony **bez rekompresji** (img2pdf owija oryginalne dane obrazu w kontener PDF, nie dekoduje-koduje ponownie) — najlepszy wybór, gdy jakość źródłowa musi być zachowana 1:1 (np. skan dokumentu, zdjęcie produktowe wysokiej rozdzielczości).

**7. Obcięcie fontu do używanych znaków (drastyczna redukcja rozmiaru pod web)**
```bash
python -m fontTools.subset "Inter[opsz,wght].ttf" --output-file="inter-subset.ttf" --text="AaĄąĆćĘꣳŃńÓóŚśŹźŻż0123456789 ,.-zł"
```
Wynik: **876 576 B → 30 304 B** (redukcja do ~3,5% oryginalnego rozmiaru) — font zmienny (variable font) z 2933 glifami obcięty do tylko znaków faktycznie użytych w konkretnym tekście. Do fontów na stronę WWW (`web-kit`) zawsze rób subsetting pod docelowy alfabet (polski: podstawowe litery + ąćęłńóśźż + cyfry + typowa interpunkcja), nie ładuj pełnego fontu ze wszystkimi glifami świata.

**8. Normalizacja SVG do płaskiej postaci (picosvg)**
```bash
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/picosvg znak-wektor.svg --output_file znak-picosvg.svg
```
Wynik: SVG z pojedynczym `<path>` bez zagnieżdżonych `<g>`/transformacji — przydatne jako krok pośredni przed dalszym programowym przetwarzaniem (np. animacją SVG albo eksportem do formatów wymagających płaskiej struktury, jak niektóre pipeline'y fontów kolorowych COLR).

**9. Łączenie dwóch PDF-ów w Pythonie (gdy potrzebna logika warunkowa)**
```python
a = pikepdf.open("oferta.pdf"); b = pikepdf.open("obrazy.pdf")
a.pages.extend(b.pages)
a.save("połączone.pdf")
```
Wynik: 4 strony (2+2), potwierdzone odczytem `pikepdf.open(...).pages`. Do prostego łączenia bez logiki warunkowej `pdfcpu merge` jest szybszy i prostszy (jedna komenda CLI) — pikepdf ma sens, gdy trzeba decydować programowo, które strony/z którego pliku dołączyć.

**10. PDF/A do archiwizacji długoterminowej**
```bash
weasyprint --pdf-variant pdf/a-3b oferta.html oferta-pdfa.pdf
verapdf --flavour 3b --format text oferta-pdfa.pdf      # PASS/FAIL — zawsze sprawdź
```
Wynik: 350 ms, PDF 1.7 oznaczony jako PDF/A-3b (osadzone fonty). Zgodność potwierdza dopiero `verapdf`
(dokument z obrazami bez `image-rendering: crisp-edges` nie przechodzi — sekcja 4b) — do dokumentów wymagających długoterminowej czytelności (umowy, faktury archiwalne) zamiast zwykłego PDF.

## 4b. Plik dla drukarni: od HTML do PDF/X (sprawdzone 01.10.2026)

PDF, który dobrze wygląda na ekranie, często nie nadaje się do offsetu. Drukarnia sprawdza (preflight)
pięć rzeczy — sprawdź je sam, zanim wyślesz plik:

| Kryterium | Wymóg typowej drukarni | Jak spełnić | Jak sprawdzić |
|---|---|---|---|
| Spady | 3 mm z każdej strony (plakaty: 5 mm), tło i zdjęcia „na spad” sięgają krawędzi BleedBox | `@page { bleed: 3mm; marks: crop cross }` | `pdfinfo -box`: TrimBox mniejszy od BleedBox o 8,5 pt |
| Rozdzielczość obrazów | ≥ 300 ppi w rozmiarze druku (minimum 250; < 150 to błąd) | zdjęcia w pikselach ≥ mm × 11,8 | `pdfimages -list` (kolumna `x-ppi`) |
| Fonty | wszystkie osadzone | WeasyPrint osadza zawsze (podzbiory) | `pdffonts` (kolumna `emb` = yes) |
| Kolor | CMYK z profilem drukarni (FOGRA39 dla kredy), tekst czarny = 100% K | konwersja `gs` (niżej) z `-dBlackText` | `pdfimages -list` (cmyk), `gs -sDEVICE=inkcov` |
| Standard | PDF/X-4 (albo X-1a/X-3, jeśli drukarnia żąda) z OutputIntent | `gs -dPDFX=4` z plikiem definicji | `pikepdf`: `/OutputIntents`, `GTS_PDFXVersion` |

**Przepis 11 — ulotka A5 ze spadami do offsetu, krok po kroku**

1. Szablon: `@page { size: A5; margin: 12mm; bleed: 3mm; marks: crop cross; background: #0B0D14 }` —
   tło strony w `@page` sięga spadu; elementy „na spad” pozycjonuj ujemnym marginesem −3 mm.
   Wynik `weasyprint ulotka.html ulotka.pdf` (0,37 s): MediaBox = BleedBox 436,5×612,3 pt, TrimBox
   419,5×595,3 pt (dokładnie A5), znaczniki cięcia w polu spadu.
2. Kontrola: `references/kontrola_druku.py ulotka.pdf` — w próbie zgłosił
   `BLAD … obraz 300x200 rgb 76 ppi: za mała rozdzielczość do druku` (zdjęcie 300 px rozciągnięte na 100 mm)
   i ostrzeżenia `RGB bez OutputIntent`; kod 1. Za małego zdjęcia nie naprawi żadna konwersja —
   podmień źródło (1800 px na 100 mm = 457 ppi przeszło).
3. Konwersja do CMYK i PDF/X-4 (Ghostscript 10.06):
   ```bash
   sed -e 's|^/ICCProfile (.*) def|/ICCProfile (/usr/share/color/icc/ISOcoated_v2_bas.ICC) def|' \
       -e 's|(CGATS TR001)|(FOGRA39)|' /usr/share/ghostscript/10.06.0/lib/PDFX_def.ps > "$PWD/PDFX_def.ps"
   gs -q -dBATCH -dNOPAUSE -dSAFER --permit-file-read=/usr/share/color/icc/ -dPDFX=4 \
      -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress -sColorConversionStrategy=CMYK \
      -sProcessColorModel=DeviceCMYK -dBlackText -o ulotka-x4.pdf "$PWD/PDFX_def.ps" ulotka.pdf
   ```
   Wynik: PDF 1.6, `GTS_PDFXVersion = PDF/X-4`, OutputIntent `FOGRA39` z osadzonym profilem (plik rośnie
   do ok. 0,8 MB — to profil ICC), obrazy CMYK, fonty osadzone, TrimBox/BleedBox zachowane;
   `/prepress` przeskalował zdjęcie 457 ppi do 300 ppi.
4. Ponowna kontrola `kontrola_druku.py ulotka-x4.pdf` → bez ostrzeżeń o kolorze; podgląd
   `pdftoppm -r 50 -png ulotka-x4.pdf pod`.

**Pułapki tego łańcucha (każda sprawdzona):**
- **`weasyprint --pdf-variant pdf/x-1a` to tylko etykieta**: plik dostaje `GTS_PDFXVersion = PDF/X-1a:2003`,
  ale obrazy zostają RGB, a `/OutputIntents` brak — taki plik odpadnie w preflighcie drukarni. Do PDF/X
  zawsze przez `gs` jak wyżej.
- **`-dPDFX` (X-3) spłaszcza całą stronę do bitmapy**: WeasyPrint wstawia stany grafiki z `/ca 1`, które
  Ghostscript traktuje jak przezroczystość zabronioną w X-3 — wynik to jeden obraz 1818×2551 i **zero
  fontów** (tekst przestaje być wektorem). Używaj `-dPDFX=4` (przezroczystość dozwolona, tekst zostaje).
- **`-dSAFER` bez `--permit-file-read=/usr/share/color/icc/`** kończy się `Permission denied` /
  `invalidfileaccess` przy odczycie profilu. Plik `PDFX_def.ps` podawaj ścieżką bezwzględną — inaczej `gs`
  weźmie systemowy z przykładowym profilem „ISO Coated sb.icc”, którego nie ma.
- **Czarny tekst bez `-dBlackText` zamienia się w czerń czterokolorową** `86/78/66/93` (zmierzone na
  `#000` po konwersji do ISO Coated v2) — mały tekst rozmyje się przy najmniejszym przesunięciu pasowania.
  Z `-dBlackText` tekst jest czystym K (`0 g` w strumieniu, `inkcov` tylko kanał K).
- **PDF/A-2b z WeasyPrint nie przechodzi veraPDF**, gdy są obrazy: reguła 6.2.8 (`Interpolate` musi być
  false). Dodaj `img { image-rendering: crisp-edges }` — po tej zmianie `verapdf --flavour 2b` daje `PASS`
  (0,6 s na plik).
- Wartości kolorów marki w CMYK, limit sumy farb i ocena, czy kolor zmieści się w druku — skill `transicc`
  (sekcje 4b–4c).

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNE OSTRZEŻENIE LICENCYJNE — PyMuPDF (moduł `fitz`)**: biblioteka jest **podwójnie licencjonowana: GNU AGPL v3 lub komercyjna licencja Artifex** (potwierdzone w metadanych pakietu: `Dual Licensed - GNU AFFERO GPL 3.0 or Artifex Commercial License`). AGPL to licencja **copyleft sieciowy** — w przeciwieństwie do zwykłego GPL, obowiązek udostępnienia kodu źródłowego aktywuje się już przy **udostępnieniu funkcjonalności przez sieć** (np. jako część usługi SaaS), nie tylko przy dystrybucji binarnej. Danaco Nexus jest produktem serwerowym świadczącym usługi klientom przez sieć — **użycie PyMuPDF w kodzie produkcyjnym Nexusa może rodzić obowiązki AGPL wobec całego stosu usługi, jeśli nie ma wykupionej licencji komercyjnej Artifex**. To pytanie prawne wykraczające poza zakres tego skilla, ale **musi zostać rozstrzygnięte przed użyciem PyMuPDF w kodzie produkcyjnym** (nie tylko w doraźnych skryptach/próbach jak w tym skillu) — do renderowania podglądu PDF bez tego ryzyka rozważ `mutool draw`/`pdftoppm` (Poppler, licencja GPL bez klauzuli sieciowej) jako zamiennik.
- **Pułapka `import fitz`**: nazwa modułu `fitz` jest **przestarzała** (ostrzeżenie deprecacji przy każdym imporcie: „Use `import pymupdf` instead") — w nowym kodzie używaj `import pymupdf as fitz` albo bezpośrednio `import pymupdf`, żeby nie polegać na nazwie, która zniknie w przyszłej wersji.
- **Pułapka `picosvg`**: **nie ma trybu `python -m picosvg`** — pakiet nie jest bezpośrednio wykonywalny jako moduł (`No module named picosvg.__main__`), mimo że taka składnia działa dla wielu innych narzędzi Pythona w tym ekosystemie. Właściwe wywołanie to samodzielne polecenie `picosvg` w `bin/` środowiska.
- **WeasyPrint a fonty — pozytywny wyjątek na tym serwerze**: w przeciwieństwie do resvg/OpenSCAD, generyczne nazwy CSS (`sans-serif`) **nie powodują** znikania tekstu — WeasyPrint ma solidniejszy fallback. Mimo to `@font-face` jawny pozostaje jedynym sposobem na kontrolę **dokładnego** kroju marki (bez niego dostaniesz jakiś sensowny font systemowy, ale niekoniecznie ten właściwy dla identyfikacji wizualnej).
- **Wydajność**: wszystkie testowane operacje (render 2-stronicowego PDF, metadane, podgląd PNG, wektoryzacja małej bitmapy, subsetting fontu, łączenie PDF) trwały 50–350 ms — środowisko jest szybkie do typowych dokumentów tekstowych; renderowanie WeasyPrint rośnie z liczbą stron i złożonością CSS (tabele, obrazy wysokiej rozdzielczości), testuj na reprezentatywnym szablonie przed masową generacją (np. setki faktur).
- **Limit**: WeasyPrint **nie wykonuje JavaScriptu** w HTML (statyczny silnik CSS, nie przeglądarka) — jeśli szablon polega na dynamicznym renderowaniu przez skrypt, wygeneruj finalny statyczny HTML przed przekazaniem do WeasyPrint (np. przez `chrome --headless` albo po prostu budując HTML bezpośrednio w Pythonie/Jinja2 zamiast po stronie klienta).
- **`vtracer` na złożonych obrazach**: prosty test (jednolite koło) dał czysty wynik jednościeżkowy; na zaszumionych/wielokolorowych bitmapach liczba ścieżek i rozmiar SVG rosną znacząco — zawsze testuj parametry (`mode`, progi kolorów) na docelowym materiale, nie ekstrapoluj z prostego testu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch „oferta/faktura z danych"**: dane (baza/CSV) → szablon HTML z Jinja2 (wypełnienie danymi) → `weasyprint`/`HTML().write_pdf()` (render) → `pikepdf` (dodanie metadanych, ew. hasła przez `pdfcpu encrypt` jako osobny krok) → `pdfcpu validate --mode strict` (bramka jakości) → dostarczenie klientowi.

**Łańcuch „logo z bitmapy do materiałów wektorowych"**: skan/bitmapa logo → `vtracer` (wektoryzacja) → `picosvg` (normalizacja) → `resvg`/`svgo` (dalsza obróbka/optymalizacja) → osadzenie w `scribus`/`weasyprint` jako wektor.

**Łańcuch „font marki na stronę WWW"**: pełny font TTF/OTF z `/danaco-nexus/danaco-programs/zasoby/kroje` → `fontTools.subset` (obcięcie do polskiego alfabetu + cyfr + interpunkcji) → `pyftsubset`/konwersja do WOFF2 (`fonttools` CLI, poza tym środowiskiem) → osadzenie w CSS strony.

**Weryfikacja wyniku bez GUI**:
- `pdftotext -layout plik.pdf -` — kontrola, że tekst jest w warstwie tekstowej (nie obrazem), polskie znaki poprawne.
- `pdfcpu info plik.pdf` / `pdfcpu validate --mode strict plik.pdf` — bramka strukturalna.
- `fitz.open(plik).get_pixmap(dpi=150).save(...)` — szybki podgląd wizualny bez zewnętrznego narzędzia (z zastrzeżeniem licencyjnym z sekcji 5 dla kodu produkcyjnego).
- Dla subsettingu fontu: porównaj `os.path.getsize()` przed/po i sprawdź `TTFont(plik).getGlyphOrder()` po obcięciu — upewnij się, że wszystkie potrzebne znaki (w tym polskie diakrytyki) przetrwały subsetting.

## 7. Licencja

Środowisko `python-druk` łączy biblioteki o **różnych licencjach — sprawdzaj każdą osobno przed użyciem produkcyjnym**:
- **WeasyPrint**: BSD (permisywna, wolna komercyjnie).
- **pikepdf**: Mozilla Public License 2.0 (MPL-2.0, permisywna z obowiązkiem udostępnienia zmian w plikach MPL, nie całego projektu).
- **PyMuPDF (fitz)**: **GNU AGPL v3 lub komercyjna licencja Artifex** — patrz krytyczne ostrzeżenie w sekcji 5, wymaga decyzji prawnej przed użyciem w kodzie produkcyjnym Nexusa.
- **img2pdf**: GNU LGPL v3.
- **fontTools**: MIT (permisywna).
- **vtracer**: dual MIT/Apache-2.0 (typowe dla ekosystemu Rust).
- **picosvg**: rozwijany przez Google Fonts, licencja Apache-2.0 (zgodnie z pozostałymi narzędziami tego zespołu).
Fonty użyte w testach (`/danaco-nexus/danaco-programs/zasoby/kroje`) mają własne, osobne licencje — sprawdź `manifest.json` katalogu przed użyciem w materiale komercyjnym.
