---
name: scribus
description: "Scribus — skład DTP sterowany skryptem Pythona na serwerze Danaco Nexus, do broszur, katalogów, ulotek i materiałów PDF/X gotowych do druku offsetowego (CMYK, spady, znaczniki cięcia). Sięgaj po ten skill, gdy trzeba złożyć wielostronicowy dokument z tekstu, kolorów CMYK i obrazów programowo (bez ręcznej pracy w GUI) i wyeksportować gotowy PDF/X pod drukarnię — nie do prostego PDF z HTML (do tego WeasyPrint) ani do samej kontroli/naprawy istniejącego PDF (do tego pdfcpu)."
---

# Scribus — skład DTP ze skryptu Pythona

## 1. Do czego służy i kiedy sięgać

Scribus to program do **składu DTP** (Desktop Publishing) — układ stron z tekstu, obrazów i kolorów w precyzyjnej siatce, z pełną kontrolą typografii i przygotowaniem pod druk offsetowy (kolory CMYK, spady, znaczniki cięcia, eksport PDF/X). Na serwerze bezokiennym używa się go **wyłącznie przez wbudowany interpreter Pythona** (`scribus` jako moduł dostępny tylko wewnątrz uruchomionego procesu Scribusa, nie jako zwykła biblioteka pip) — skrypt `.py` tworzy dokument, dodaje ramki tekstowe/obrazowe, ustawia kolory, i na końcu eksportuje PDF.

**Do czego to praktycznie służy w pracy Nexusa**: programowe generowanie materiałów drukowanych marki — broszur produktowych, katalogów, ulotek, wizytówek — gdzie układ jest powtarzalny (ten sam szablon, różne dane), a chcesz to zautomatyzować zamiast klikać w GUI za każdym razem.

**Mocne strony**: pełna kontrola nad kolorami CMYK i profilami ICC (prawdziwy skład drukarski, nie przybliżenie), eksport PDF/X-1a/X-3/X-4 ze spadami i znacznikami cięcia w jednym wywołaniu, API Pythona pozwalające sparametryzować cały dokument (dane z CSV/JSON → wygenerowany katalog).

**Kiedy NIE używać i czym zastąpić**:
- **PDF z gotowego HTML/CSS** (oferta, faktura, prosty dokument tekstowy) → `weasyprint` — dużo prostsze, szybsze, bez narzutu uruchamiania środowiska graficznego Qt nawet w trybie headless.
- **Kontrola, naprawa, łączenie, szyfrowanie istniejącego PDF** → `pdfcpu`/`gs`/`mutool` — Scribus tworzy dokument od podstaw, nie edytuje gotowych plików PDF.
- **Skład jednorazowy, bez potrzeby automatyzacji/powtarzalności** → GUI Scribusa na stacji roboczej człowieka (poza zakresem tego serwera) — narzut uruchamiania headless (Xvfb, skrypt Pythona) ma sens dopiero przy powtarzalnym/programowym generowaniu.
- **Wektoryzacja logo, edycja SVG** → `resvg`/`inkscape` — Scribus importuje gotowe obrazy/wektory, nie edytuje ich.
- **Skład wielostronicowego dokumentu z płynącym tekstem jak książka/raport z automatycznym łamaniem akapitów na wiele stron** → rozważ `weasyprint`/`typst`/`pandoc`+LaTeX dla długich tekstów płynących — Scribus świetnie się sprawdza przy układach z precyzyjnym pozycjonowaniem elementów (marketing, DTP), gorzej przy bardzo długim płynącym tekście bez ręcznego zarządzania przepływem ramek.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `scribus` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/scribus` (uruchamiacz AppImage). Katalog programu: `/danaco-nexus/danaco-programs/grafika/scribus/program`. Wersja: **1.6.6** (`scribus --version` — ale patrz pułapka niżej). Licencja: Scribus to projekt **GNU GPL v2 lub nowsza** (część komponentów na LGPL) — wolne oprogramowanie, wygenerowane dokumenty PDF nie dziedziczą licencji programu.

**KRYTYCZNA PUŁAPKA środowiskowa, potwierdzona w próbie**: Scribus **wymaga zainicjowanego środowiska graficznego nawet do samego `--version`/`--help`**, mimo że docelowo ma pracować bezokienno. Bez displaya kończy się natychmiast błędem `qt.qpa.xcb: could not connect to display` i `Aborted`. **Rozwiązanie potwierdzone w próbie**: `xvfb-run -a` (wirtualny bufor X, dostępny na serwerze jako `/usr/bin/xvfb-run`) przed każdym wywołaniem `scribus`, **nawet z flagą `-g` (no-gui)** — `-g` wyłącza tylko okno interfejsu, nie eliminuje zależności od inicjalizacji Qt/OpenGL:
```
xvfb-run -a /danaco-nexus/danaco-programs/bin/scribus -g -ns -py "$(pwd)/skrypt.py"
```
Nawet przy poprawnym `xvfb-run` w logu pojawia się nieszkodliwe ostrzeżenie `qt.glx: qglx_findConfig: Failed to finding matching FBConfig...` — to nie błąd, program kontynuuje normalnie (kod wyjścia 0 przy poprawnym skrypcie); nie traktuj tego ostrzeżenia jako sygnału niepowodzenia.

Flagi CLI: `-g`/`--no-gui` (nie startuj okna), `-ns`/`--no-splash` (bez ekranu powitalnego), `-py SKRYPT [ARGUMENTY]` (uruchom skrypt Pythona — **musi być ostatnią opcją**, wszystko po niej trafia jako argumenty do skryptu). **Ścieżka do skryptu `-py` musi być bezwzględna** — potwierdzone w próbie: `scribus -g -ns -py test.py` (ścieżka względna) kończy się błędem „Python script test.py does not exist, aborting", mimo że plik istniał w bieżącym katalogu — Scribus najwyraźniej nie rozwiązuje ścieżek względem katalogu roboczego powłoki. Zawsze buduj wywołanie z `"$(pwd)/skrypt.py"` albo pełną ścieżką.

## 3. Przegląd API Pythona istotnego w praktyce

Wewnątrz skryptu uruchomionego przez `-py` dostępny jest moduł `scribus` (nie instalujesz go przez pip — działa tylko w procesie Scribusa).

**Tworzenie dokumentu**:
```python
scribus.newDocument(size, margins, orientation, firstPageNumber, unit, pagesType, firstPageOrder, numPages)
```
- `size` — tuple `(szerokość, wysokość)` **lub** stała `PAPER_A4` itd. **Stałe `PAPER_*` są zawsze wyrażone w punktach**, niezależnie od parametru `unit` — potwierdzona oficjalna dokumentacja (`scribus.newDocument.__doc__`) i zweryfikowane w próbie: jest osobna rodzina stałych `PAPER_A4_MM` (i analogiczne dla innych formatów A/B) do użycia razem z `UNIT_MILLIMETERS`. Patrz krytyczna pułapka w sekcji 5 — to najważniejsza rzecz do zapamiętania w tym skillu.
- `margins` — tuple `(lewy, prawy, górny, dolny)`.
- `unit` — `UNIT_MILLIMETERS`, `UNIT_INCHES`, `UNIT_POINTS`, `UNIT_PICAS`.
- `pagesType` — `PAGE_1` (pojedyncza), `PAGE_2` (rozkładówki), `PAGE_3`/`PAGE_4` (składanki).
- `numPages` — **niepewne w praktyce dla `PAGE_1`** — w próbie ustawienie `numPages=3` z `PAGE_1` nie utworzyło trzech dostępnych stron (kolejne `gotoPage` rzucały `IndexError: Page number out of range`); **niezawodna metoda dodawania stron to `scribus.newPage(-1)`** (dokłada stronę na końcu dokumentu) wywoływana tyle razy, ile dodatkowych stron potrzeba — patrz przepis 7.

**Kolory**: `scribus.defineColor(nazwa, C, M, Y, K)` (wartości 0–100, CMYK — do druku offsetowego) albo `scribus.defineColorRGB(nazwa, R, G, B)` (wartości 0–255×257 czyli 0–65535, skala 16-bit — **uwaga na skalowanie**, potwierdzone w próbie: `75*257` dla R=75 w 8-bit). Kolory nazwane przypisuje się obiektom przez `scribus.setFillColor(nazwa, obiekt)`, `scribus.setLineColor(nazwa, obiekt)`, `scribus.setTextColor(nazwa, ramka_tekstowa)`.

**Ramki i treść**: `scribus.createRect(x, y, szer, wys)`, `scribus.createText(x, y, szer, wys)` + `scribus.setText(tekst, ramka)` + `scribus.setFontSize(pt, ramka)`, `scribus.createImage(x, y, szer, wys)` + `scribus.loadImage(ścieżka, ramka)` + `scribus.setScaleImageToFrame(True, True, ramka)`.

**Nawigacja stron**: `scribus.gotoPage(N)` — **indeksowane od 1** (potwierdzone w próbie, mimo że dokumentacja `firstPageOrder` w `newDocument` liczy od 0 — to inny parametr, nie myl obu konwencji), `scribus.newPage(pozycja)` (`-1` = na końcu).

**Eksport PDF**: obiekt `scribus.PDFfile()` z atrybutami ustawianymi przed `.save()`:
- `pdf.file` — ścieżka wyjściowa (**bezwzględna**, patrz pułapka w sekcji 5).
- `pdf.version` — **liczba całkowita**, nie nazwana stała (`PDFVersion_X3` **nie istnieje** w tej wersji API, mimo intuicyjnej nazwy): `10`=PDF/X-4, `11`=PDF/X-1a, `12`=PDF/X-3, `13`=PDF 1.3, `14`=PDF 1.4, `15`=PDF 1.5 (potwierdzone przez `type(pdf).version.__doc__`).
- `pdf.resolution` — DPI dla obrazów rastrowych osadzonych w PDF.
- `pdf.compress` — kompresja (1=włączona).
- `pdf.bleedt`/`bleedb`/`bleedl`/`bleedr` — spady (w jednostce dokumentu) + `pdf.useDocBleeds = False` żeby użyć tych wartości zamiast spadów zdefiniowanych w dokumencie.
- `pdf.cropMarks = True` — znaczniki cięcia na wydruku.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Wszystkie przez `xvfb-run -a /danaco-nexus/danaco-programs/bin/scribus -g -ns -py "$(pwd)/skrypt.py"`.

**1. Sprawdzenie wersji (wymaga Xvfb nawet do tego)**
```
xvfb-run -a scribus --version
```
Wynik: `Scribus Version 1.6.6` — bez `xvfb-run` kończy się `Aborted` (brak displaya).

**2. Minimalny dokument: kolor, prostokąt, tekst z polskimi znakami**
```python
scribus.newDocument(scribus.PAPER_A4, (10,10,10,10), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
scribus.defineColorRGB("Iris", 75*257, 59*257, 255*257)
r = scribus.createRect(10, 10, 100, 60)
scribus.setFillColor("Iris", r)
t = scribus.createText(10, 80, 150, 30)
scribus.setText("Danaco Nexus — próbka ąęćłńóśźż", t)
scribus.saveDocAs("/ŚCIEŻKA/BEZWZGLĘDNA/test.sla")
```
**Pułapka potwierdzona**: `saveDocAs("test.sla")` (ścieżka względna) **kończy się bez błędu (kod wyjścia 0), ale plik nie powstaje nigdzie** — dopiero bezwzględna ścieżka (`/danaco/.../test2.sla`) faktycznie zapisała plik (15 278 B). Zawsze buduj wszystkie ścieżki wyjściowe w skrypcie Scribusa jako bezwzględne.

**3. Diagnostyka wewnątrz skryptu (log do pliku, bo stdout bywa niewidoczny)**
```python
log = open("/ŚCIEŻKA/BEZWZGLĘDNA/log.txt", "w")
try:
    ...
    log.write("krok X OK\n")
except Exception as e:
    log.write("ERROR: " + str(e) + "\n" + traceback.format_exc())
finally:
    log.close()
```
Ten wzorzec był kluczowy do zdiagnozowania błędów w kolejnych przepisach — `print()` w skrypcie `-py` nie zawsze jest widoczne w standardowym przechwytywaniu (Xvfb + Qt), zapis do pliku log jest niezawodny.

**4. Pełna ulotka: tło CMYK, tekst, obraz, eksport PDF/X-3 ze spadami**
```python
scribus.defineColor("IrisCMYK", 70, 76, 0, 0)
tlo = scribus.createRect(0, 0, 210, 100)
scribus.setFillColor("IrisCMYK", tlo)
img = scribus.createImage(15, 130, 50, 50)
scribus.loadImage("/ŚCIEŻKA/znak.png", img)
scribus.setScaleImageToFrame(True, True, img)
pdf = scribus.PDFfile()
pdf.file = "/ŚCIEŻKA/ulotka.pdf"
pdf.version = 12  # PDF/X-3
pdf.resolution = 300
pdf.useDocBleeds = False
pdf.bleedt = pdf.bleedb = pdf.bleedl = pdf.bleedr = 3
pdf.cropMarks = True
pdf.save()
```
Wynik: 590 ms, plik PDF 792 848 B, zweryfikowany przez `pdfcpu info` — poprawny PDF z osadzonym obrazem, spadami i znacznikami cięcia.

**5. KRYTYCZNY TEST: `PAPER_A4` + `UNIT_MILLIMETERS` daje stronę ~2,83× za dużą**
```python
scribus.newDocument(scribus.PAPER_A4, (10,10,10,10), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
# eksport PDF i kontrola pdfcpu:
# Page sizes: 1686.61 x 2386.77 points  (oczekiwano: 595.28 x 841.89 dla A4!)
```
**Przyczyna potwierdzona z oficjalnej dokumentacji API** (`scribus.newDocument.__doc__`): stałe `PAPER_*` są **zawsze wyrażone w punktach**; użycie ich razem z `UNIT_MILLIMETERS` powoduje, że Scribus traktuje wartości punktowe jakby były milimetrami i ponownie mnoży przez współczynnik mm→pt (2,8346) — stąd błąd rzędu (2,8346)² ≈ 2,834× powierzchni liniowej. **Poprawne rozwiązania, oba zweryfikowane**:
- Podaj rozmiar strony bezpośrednio jako tuple w tej samej jednostce co `unit`: `scribus.newDocument((210, 297), ..., scribus.UNIT_MILLIMETERS, ...)` → wynik poprawny: `595.28 x 841.89 points` dokładnie.
- Albo użyj dedykowanej stałej milimetrowej: `PAPER_A4_MM` z `UNIT_MILLIMETERS` (analogicznie `PAPER_A0_MM`…`PAPER_A9_MM`, `PAPER_B0_MM`…`PAPER_B10_MM`).
- Albo zostań przy `PAPER_A4` ale użyj `UNIT_POINTS` (`scribus.newDocument(scribus.PAPER_A4, ..., scribus.UNIT_POINTS, ...)`).
**Nigdy nie łącz nazwanej stałej `PAPER_*` (bez `_MM`) z jednostką inną niż punkty** — to najważniejsza pojedyncza pułapka w całym skillu, łatwa do przeoczenia, bo błąd nie rzuca wyjątku, tylko cicho generuje stronę złego rozmiaru.

**6. Poprawne ustawienie strony w milimetrach (potwierdzony wzorzec)**
```python
scribus.newDocument((210, 297), (15,15,15,15), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
```
Wynik: PDF `595.28 x 841.89 points` — dokładnie A4, potwierdzone `pdfcpu info`.

**7. Broszura wielostronicowa (3 strony, różna treść na każdej)**
```python
scribus.newDocument((148, 210), (10,10,10,10), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)
for i in range(2, 4):
    scribus.newPage(-1)  # dokladaj strony 2 i 3 na koncu
for strona in range(1, 4):
    scribus.gotoPage(strona)  # gotoPage liczy strony OD 1
    ...treść strony...
```
Wynik: PDF A5 (148×210mm), **3 strony** potwierdzone przez `pdfcpu info` (`Page count: 3`, `Page sizes: 419.53 x 595.28 points` = dokładnie A5), różna treść na każdej stronie. **Parametr `numPages` w `newDocument` przy `pagesType=PAGE_1` okazał się niewiarygodny** w tej wersji — próba utworzenia od razu 3 stron przez `numPages=3` kończyła się `IndexError` przy próbie przejścia na stronę 0/1 poza pierwszą; niezawodna metoda to zawsze jedna strona startowa + `newPage(-1)` dla każdej kolejnej.

## 4b. Plik dla drukarni ze Scribusa — co naprawdę powstaje (sprawdzone 01.10.2026)

Ulotka A5 wg przepisu 4 (tło CMYK na spad `createRect(-3,-3,154,100)`, tekst, obraz 600×600 px w ramce
50×50 mm, `pdf.version = 12`, spady 3 mm, znaczniki cięcia), sprawdzona skryptem preflight ze skilla
`python-druk` (`references/kontrola_druku.py`):
```
strona 1: netto 148.0x210.0 mm, spad 3.0 mm
PDF 1.3 | PDF/X: PDF/X-3:2002 | OutputIntent: ['Custom']      ← profil: „ISO Coated v2 300% (basICColor)”
  str. 1 obraz 600x600 rgb 305 ppi
wynik: ok
```
Wnioski:
- **Scribus robi prawdziwy PDF/X-3** — z OutputIntent i osadzonym profilem — w odróżnieniu od WeasyPrint,
  którego `--pdf-variant pdf/x-1a` jest tylko etykietą. Do druku offsetowego skład ze Scribusa nie wymaga
  późniejszej konwersji Ghostscriptem.
- **Domyślny profil wyjściowy to „ISO Coated v2 300% (basICColor)”** (`pdf.printprofc`); obrazy i kolory
  RGB są oznaczone profilem sRGB (`pdf.imagepr`, `pdf.solidpr`) — X-3 to dopuszcza, konwersję robi RIP
  drukarni. Próba zmiany `pdf.printprofc = "PSO Uncoated ISO12647 (basICColor)"` przed `pdf.save()` **nie
  zmieniła** OutputIntent w pliku. Gdy drukarnia żąda innego profilu albo czystego CMYK (X-1a), przepuść
  PDF przez Ghostscript z plikiem `PDFX_def.ps` (skill `python-druk`, sekcja 4b) albo ustaw profil w
  zarządzaniu kolorem dokumentu.
- **Krój**: bez `setFont` tekst idzie krojem domyślnym `DejaVuSans`. Lista krojów: `scribus.getFontNames()`
  (2587 pozycji na serwerze, np. `Inter Regular`, `Inter Bold`); ustaw jawnie `scribus.setFont("Inter
  Regular", ramka)` — `pdffonts` potwierdza osadzenie (`Inter-…`, `emb yes`).
- **Rozdzielczość obrazu** sprawdzaj w rozmiarze ramki: 600 px na 50 mm = 305 ppi (dobrze); ten sam plik
  w ramce 100 mm miałby 152 ppi (za mało do offsetu, minimum 250–300).
- **Kolor CMYK marki**: `defineColorCMYK` przyjmuje wartości **0–255**, nie procenty (z `__doc__`: „Color
  components should be in the range from 0 to 255”) — `defineColor("IrisCMYK", 70, 76, 0, 0)` z przepisu 4 to
  ok. 27/30/0/0%, nie 70/76/0/0%. Procenty wprost przyjmuje `defineColorCMYKFloat("Iris", 90, 74, 0, 0)` (0–100).
  Wartości CMYK dla koloru RGB marki i ocenę, czy kolor zmieści się w druku, daje skill `transicc`
  (sekcje 4b–4c — np. Iris `#4B3BFF` jest poza gamutem kredy, ΔE 12).
- Czas całego wywołania z `xvfb-run` to ok. 8,7 s (start Xvfb + Qt + Scribus); sam skład i eksport
  w środku to ułamek sekundy — wsadowo składaj wiele dokumentów w jednym uruchomieniu skryptu.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNA PUŁAPKA `PAPER_*` + `UNIT_MILLIMETERS`** — patrz przepis 5. To pojedynczy najważniejszy błąd do uniknięcia w całym skillu: cichy błąd bez wyjątku, strona ~2,83× za duża, wykrywalny dopiero przez zewnętrzną kontrolę (`pdfcpu info`), nie przez sam Scribus.
- **Środowisko graficzne wymagane zawsze**: `xvfb-run -a` przed każdym wywołaniem `scribus`, nawet do `--version`. Ostrzeżenie `qt.glx: qglx_findConfig...` jest nieszkodliwe (analogiczne do ostrzeżenia liblangtag w LibreOffice wspomnianego w CLAUDE.md) — o wyniku świadczy kod wyjścia i obecność pliku wynikowego, nie brak ostrzeżeń w logu.
- **Ścieżki względne cicho zawodzą**: zarówno argument `-py skrypt.py` (ścieżka do skryptu), jak i `saveDocAs`/`pdf.file` **wewnątrz** skryptu (ścieżki do plików wynikowych) muszą być bezwzględne — względne albo rzucają czytelny błąd (skrypt), albo **nic nie zapisują bez żadnego komunikatu błędu** (zapis pliku) — zawsze buduj pełne ścieżki, nigdy nie polegaj na katalogu roboczym.
- **`numPages` w `newDocument` niewiarygodny dla `PAGE_1`** — używaj `newPage(-1)` w pętli zamiast liczyć na parametr `numPages`.
- **`gotoPage` liczy strony od 1**, ale `firstPageOrder` (inny parametr `newDocument`) liczy od 0 — dwie różne konwencje w tym samym API, łatwe do pomylenia.
- **Kolory RGB w skali 16-bit**: `defineColorRGB` oczekuje wartości 0–65535 na kanał, nie 0–255 — przy typowych wartościach 8-bit (np. z brand booka) zawsze mnóż przez 257 (`255*257=65535`).
- **`PDFVersion_X3` i podobne nazwane stałe wersji PDF nie istnieją** w tej wersji API — `pdf.version` przyjmuje liczbę całkowitą (10–15), sprawdź znaczenie przez `type(pdf).version.__doc__` przy wątpliwości co do wersji API na innym serwerze.
- **Wydajność**: pełny dokument z kolorem, tekstem, obrazem i eksportem PDF/X-3 ze spadami wykonał się w ok. 590 ms — narzut startu Qt/Xvfb (kilkadziesiąt-kilkaset ms) dominuje nad samym składem przy małych dokumentach; przy dużych wielostronicowych katalogach czas rośnie z liczbą stron/obrazów, ale wciąż jest to rząd sekund, nie minut.
- **Brak natywnego trybu „szablon + dane”** w samym Scribusie — do generowania serii podobnych dokumentów (katalog produktowy z CSV) pisze się własną pętlę w skrypcie Pythona (przykład wzorca w `references/`).

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch „katalog produktowy z danych”**: dane produktów (CSV/JSON) → skrypt Pythona ze Scribusem generujący jedną stronę na produkt (pętla `newPage(-1)` + wypełnienie ramek danymi z rekordu) → `pdf.version=12` (PDF/X-3) eksport → `pdfcpu validate --mode strict` (bramka jakości) → `gs -dPDFX` jeśli potrzebna dodatkowa kontrola profilu ICC CMYK.

**Łańcuch „materiał z gotowym logo/grafiką marki”**: `resvg`/`inkscape` (eksport logo do PNG wysokiej rozdzielczości) → `scribus` (`loadImage` + `setScaleImageToFrame`, skład całości) → `pdfcpu boxes list` (kontrola spadów) → drukarnia.

**Weryfikacja wyniku bez GUI**:
- `pdfcpu info plik.pdf` — liczba stron, rozmiary — **jedyny pewny sposób wykrycia pułapki z sekcji 5** (Scribus sam nie zgłosi błędnego rozmiaru strony).
- `pdfcpu boxes list plik.pdf` — kontrola spadów/TrimBox po eksporcie z `pdf.bleedt` itd.
- `mutool draw -o podglad.png -r 150 plik.pdf` — rasteryzacja do PNG, wizualna kontrola układu bez otwierania w Acrobacie.
- Zawsze sprawdzaj plik log zapisany przez własny skrypt (wzorzec z przepisu 3) — jedyny niezawodny sposób na przechwycenie wyjątku Pythona rzuconego wewnątrz środowiska Scribusa.

## 7. Licencja

Scribus: **GNU GPL v2 lub nowsza** (część komponentów na LGPL v2/v2.1), zgodnie z plikiem `COPYING` dołączonym do instalacji — wolne oprogramowanie. Dokumenty wygenerowane przez Scribusa (pliki PDF) **nie są objęte licencją programu** — własny wytwór użytkownika, można wykorzystywać komercyjnie bez ograniczeń. Fonty i obrazy osadzone w dokumencie mają własne, osobne licencje — sprawdź je niezależnie (np. `manifest.json` katalogu `/danaco-nexus/danaco-programs/zasoby/kroje`).
