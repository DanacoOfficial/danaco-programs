---
name: scribus
description: "Składa dokumenty DTP w Scribusie 1.6.6 sterowanym skryptem Pythona bez ekranu: ulotki, broszury, katalogi z danych, wizytówki, z kolorami CMYK, krojami marki, obrazami, spadami i znacznikami cięcia, eksport do prawdziwego PDF/X-3 z OutputIntent albo PDF/X-4. Zawiera uruchamiacz pilnujący xvfb-run, ścieżek i wyjątków oraz wzór ulotki A5. Używaj zawsze, gdy materiał drukowany o precyzyjnym układzie ma powstać programowo i trafić do drukarni offsetowej, także przy serii dokumentów z jednego szablonu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie przez xvfb-run (AppImage z własnym Pythonem); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0607
  program: scribus
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.6.6"
---

# scribus — skład DTP ze skryptu

Scribus układa strony z ramek tekstu, obrazów i kształtów w precyzyjnej siatce, z kolorami CMYK
i profilem drukarni. Na serwerze pracuje wyłącznie przez wbudowany interpreter Pythona: skrypt
`-py` tworzy dokument, wypełnia ramki i eksportuje PDF. Moduł `scribus` istnieje tylko wewnątrz
procesu Scribusa — nie zaimportujesz go w zwykłym Pythonie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scribus` → AppRun obrazu AppImage w `/danaco-nexus/danaco-programs/grafika/scribus/program` |
| wersja | Scribus 1.6.6 |
| ekran | zawsze `xvfb-run -a`, także z `-g` i dla `--version` — inaczej `Aborted` |
| katalog roboczy | AppRun przechodzi do katalogu programu, więc ścieżki względne w skrypcie nie działają |
| czas | ok. 9 s na wywołanie (Xvfb i Qt); sam skład ułamek sekundy |
| kroje | `scribus.getFontNames()` — m.in. `Inter Regular`, `Inter Bold`, `DejaVu Sans` |

Kiedy co innego: PDF z HTML i CSS (oferta, faktura) — `weasyprint`; długi płynący tekst — `typst`,
`pandoc`; łączenie, naprawa, spady istniejącego PDF — `qpdf`, `pdfcpu`; inny profil CMYK lub PDF/X-1a
z gotowego PDF — `gs`; edycja PSD — `photopea`; wektory — `inkscape`.

## Wywołanie

```bash
xvfb-run -a scribus -g -ns -py "$PWD/sklad.py" [argumenty skryptu…]
bash "$SKILL_DIR/scripts/sklad.sh" sklad.py [argumenty skryptu…]
```

`-g` bez okna, `-ns` bez ekranu powitalnego, `-py` musi być ostatnią opcją i dostać ścieżkę
bezwzględną; reszta trafia do `sys.argv` skryptu. Wyjątek w skrypcie Scribus tylko wypisuje i kończy
się kodem 0 — dlatego używaj `scripts/sklad.sh`: podaje katalog wywołania w `SKLAD_KATALOG`, filtruje
szum Qt i diagnostykę kroju CFF, a przy wyjątku zwraca kod 1.

## Przepisy

### Wersja (wymaga Xvfb)

```bash przepis
xvfb-run -a scribus --version 2>/dev/null
# oczekiwane: 1.6.6
```

### Ulotka A5 ze spadem do PDF/X-3

```bash przepis
# limit: 240
python-druk -c "from PIL import Image; Image.radial_gradient('L').resize((600, 600)).convert('RGB').save('znak.png')"
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/ulotka.py" ulotka.pdf "Zażółć gęślą jaźń" znak.png
python-druk -c "import pikepdf; p = pikepdf.open('ulotka.pdf'); print(p.docinfo.get('/GTS_PDFXVersion'), [str(o.get('/OutputCondition')) for o in p.Root.OutputIntents])"
# oczekiwane: PDF/X-3:2002
# oczekiwane: ISO Coated v2 300% (basICColor)
```

Wzór `scripts/ulotka.py`: tło CMYK z procentów (`defineColorCMYKFloat`) wystające 3 mm na spad, tytuł
krojem `Inter Bold`, obraz 600 px w ramce 50 mm (305 ppi), spady i znaczniki cięcia. Kroje są
osadzone (`pdffonts`: `Inter-Bold`, `emb yes`), więc plik nie wymaga już konwersji `gs`.

### Rozmiar strony: PAPER_A4 z milimetrami to pułapka

```bash przepis
# limit: 240
printf '%s\n' 'import os, scribus' \
  'scribus.newDocument(scribus.PAPER_A4, (10, 10, 10, 10), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)' \
  'p = scribus.PDFfile(); p.file = os.path.join(os.environ["SKLAD_KATALOG"], "zly.pdf"); p.save()' \
  'scribus.newDocument((210, 297), (10, 10, 10, 10), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)' \
  'p = scribus.PDFfile(); p.file = os.path.join(os.environ["SKLAD_KATALOG"], "dobry.pdf"); p.save()' > strony.py
bash "$SKILL_DIR/scripts/sklad.sh" strony.py
python-druk -c "
import pikepdf
for f in ('zly.pdf', 'dobry.pdf'):
    p = pikepdf.open(f); print(f, [round(float(x), 2) for x in p.pages[0].MediaBox][2:])"
# oczekiwane: zly.pdf [1686.61, 2386.77]
# oczekiwane: dobry.pdf [595.28, 841.89]
```

Stałe `PAPER_*` są w punktach niezależnie od jednostki; z milimetrami Scribus mnoży je drugi raz
(×2,83) i nie zgłasza błędu. Podawaj krotkę w milimetrach albo `PAPER_A4_MM`.

### Ścieżka względna: kod 0 Scribusa, kod 1 uruchamiacza

```bash przepis
# limit: 240
printf '%s\n' 'import scribus' 'scribus.newDocument((100, 100), (5, 5, 5, 5), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)' 'p = scribus.PDFfile(); p.file = "wzgledny.pdf"; p.save()' > wzgledny.py
bash "$SKILL_DIR/scripts/sklad.sh" wzgledny.py 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=1
# oczekiwane: wyjątek w skrypcie składu
```

`xvfb-run -a scribus -g -ns -py …` z tym samym skryptem kończy się kodem 0 i bez pliku — na
wyjściu jest tylko `SystemError: Cannot write the File: wzgledny.pdf`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Aborted`, `could not connect to display` | brak Xvfb | `xvfb-run -a` albo `sklad.sh` |
| plik nie powstaje, kod 0 | ścieżka względna; wyjątek w skrypcie | ścieżki od `SKLAD_KATALOG`, `sklad.sh` |
| strona 2,83× za duża | `PAPER_*` z `UNIT_MILLIMETERS` | krotka w mm, `PAPER_*_MM` |
| `IndexError: Page number out of range` | `numPages` nie tworzy stron | `newPage(-1)` w pętli, `gotoPage` od 1 |
| kolor marki za blady | `defineColorCMYK` przyjmuje 0–255 | `defineColorCMYKFloat` w procentach |
| inny profil niż żąda drukarnia | `pdf.printprofc` ignorowany | konwersja `gs` z plikiem PDF/X drukarni |
| zdjęcie poniżej 250 ppi | obraz za mały do ramki | px ≥ mm × 11,8; kontrola `python-druk` (preflight) |

Kontrola wyniku: rozmiar strony i spady (`pdfinfo -box` albo pikepdf), osadzenie krojów (`pdffonts`),
podgląd (`pdftoppm -r 50 -png`). Sam Scribus błędnego rozmiaru nie zgłosi.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/sklad.sh](scripts/sklad.sh) | zawsze do uruchomienia skryptu składu: Xvfb, ścieżki, wykrycie wyjątku |
| [scripts/ulotka.py](scripts/ulotka.py) | wzór kompletnego składu: tło na spad, krój marki, obraz, PDF/X-3 |
| [references/api-i-wzorce.md](references/api-i-wzorce.md) | gdy piszesz własny skład: stałe, kolory, ramki, kolumny, strony, ustawienia PDF, katalog z danych |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `SKILL.md`
