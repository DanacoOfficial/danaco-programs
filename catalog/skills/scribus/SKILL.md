---
name: scribus
description: "Trening składu do druku w Scribusie 1.6.6 sterowanym skryptem Pythona bez okna: koncepcja układu przed składem, siatka i spady 3 mm, style akapitu i znaków, polska typografia (twarde spacje, dzielenie wyrazów, wdowy i sieroty), kolory CMYK i profil ISO Coated v2 (FOGRA39), eksport PDF/X-4, PDF/X-3 albo PDF/X-1a, kontrola preflight i podgląd stron oglądany. Gotowe, sprawdzone wzory: wizytówka dwustronna, plakat A3 i A2, ulotka A5, katalog produktowy z danych JSON, papier firmowy DIN 5008. Używaj zawsze, gdy materiał drukowany o precyzyjnym układzie ma powstać programowo i trafić do drukarni: ulotka, plakat, wizytówka, katalog, broszura, papier firmowy, także gdy zlecenie mówi tylko „do druku” albo „PDF dla drukarni”. HTML do PDF robi weasyprint, długi tekst typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie przez xvfb-run (AppImage z własnym Pythonem); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0607
  program: scribus
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.6.6"
---

# scribus — skład do druku ze skryptu

Model składa drukowany układ poprawnie technicznie i bez charakteru: tytuł w środku, zdjęcie z podpisem,
równe odstępy, domyślny krój. Ta paczka uczy trzech rzeczy: **koncepcji przed składem**, **rzemiosła druku**
(spad, siatka, typografia, CMYK, PDF/X) i **pętli kontroli** (preflight plus obejrzany podgląd). Scribus jest tu
silnikiem, a gotowe wzory w `scripts/` to start od profesjonalnego układu zamiast od pustej strony.

## Kiedy scribus, a kiedy co innego

| Zadanie | Narzędzie |
|---|---|
| ulotka, plakat, wizytówka, katalog, papier firmowy o ścisłym układzie, PDF/X | `scribus` |
| dokument z HTML i CSS, faktura, oferta z danych | `weasyprint` (spad `@page { bleed }`) |
| długi płynący tekst, raport, książka | `typst`, `pandoc` |
| logo, znak, ilustracja wektorowa do wstawienia | `inkscape` (paczka wiodąca; PDF CMYK ze spadem opisuje `references/druk.md` skilla `inkscape`) |
| zdjęcia: kadr, ostrość, konwersja do CMYK | `magick`, `transicc`, `tificc` |
| edycja i formularze gotowego PDF, impozycja | `pdfcpu`, `qpdf` |
| edytowalne DOCX/ODT dla klienta | `libreoffice` |
| konwersja gotowego PDF do innego profilu lub PDF/X-4 | `gs` |

## Pętla pracy

1. **Wzorce.** `wzorce-przegladaj arkusz -k druk --arkuszy 3` i obejrzyj (Read). Nazwij 3 cechy dobrych prac i 3 banały,
   których unikniesz. Hook tego wymaga, ale chodzi o poziom: `references/quality-criteria.md`.
2. **Koncepcja.** Jedno zdanie: co ten materiał ma zrobić z odbiorcą i jaka jedna forma to niesie (skala tytułu,
   kolor, ucięty znak). Dopiero potem układ: `references/concept-and-grid.md`.
3. **Dane i wzór.** Weź wzór z `scripts/`, dane w JSON jak w `assets/`. Własny układ buduj na `scripts/skladlib.py`,
   nie od zera: styl, siatka, spad i eksport są tam rozwiązane.
4. **Skład.** `bash $SKILL_DIR/scripts/sklad.sh wzor.py dane.json wynik.pdf x4`. Skrypt przerywa się, gdy tekst wychodzi
   poza ramkę, zamiast po cichu go ukryć.
5. **Kontrola.** `bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.pdf` (preflight, kroje, ramki stron, podgląd PNG).
   **Obejrzyj podgląd (Read)**, najlepiej w 60 dpi całość i w 150 dpi wycinek z najdrobniejszym tekstem.
6. **Poprawka i oddanie.** Zmieniasz dane lub parametry, nie plik wynikowy. Do drukarni: profil, spad i wersja PDF/X
   zgodnie z jej wymaganiem (`references/color-and-export.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scribus` → AppRun obrazu AppImage, własny Python |
| wersja | Scribus 1.6.6 |
| ekran | zawsze `xvfb-run -a`, także z `-g` i dla `--version` — inaczej `Aborted` |
| katalog roboczy | AppRun przechodzi do katalogu programu, więc ścieżki względne w skrypcie nie działają |
| czas | 5–10 s na wywołanie (Xvfb i Qt); sam skład ułamek sekundy, wiele dokumentów składaj w jednym uruchomieniu |
| kroje | Inter, Bricolage Grotesque i inne z `scribus.getFontNames()`; polskie znaki w całym zbiorze |
| profil | wbudowany ISO Coated v2 300% (basICColor), odpowiednik FOGRA39, w PDF/X-4, X-3 i X-1a |

Moduł `scribus` istnieje tylko w procesie Scribusa. Wyjątek w skrypcie kończy Scribusa kodem 0; `sklad.sh` zamienia go
na kod 1 i pokazuje ślad, a podaje też `SKLAD_KATALOG` (katalog wywołania) do budowy ścieżek.

## Przepisy

### Wersja (wymaga Xvfb)

```bash przepis
xvfb-run -a scribus --version 2>/dev/null
# oczekiwane: 1.6.6
```

### Wizytówka 90 x 50 mm: skład, spad, preflight

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/wizytowka.json" .
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/wizytowka.py" wizytowka.json wizytowka.pdf x4
danaco-preflight wizytowka.pdf --spad-min 3 | grep -E "PDF/X|Spad|fonty|WYNIK"
pdfinfo -box wizytowka.pdf | grep -E "^(Pages|TrimBox)"
# oczekiwane: PDF/X-4
# oczekiwane: Spad ≥ 3.0 mm na wszystkich stronach.
# oczekiwane: WYNIK: OK
# oczekiwane: Pages:           2
# oczekiwane: TrimBox:            29.76    29.76   284.88   171.50
```

TrimBox 255,12 × 141,74 pt to 90 × 50 mm; MediaBox jest większy o spad i znaczniki cięcia.

### Plakat A3: tytuł dopasowany do ramki i obejrzany podgląd

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/plakat.json" .
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/plakat.py" plakat.json plakat.pdf x4 a3
bash "$SKILL_DIR/scripts/kontrola-wyniku.sh" plakat.pdf 3 60 | grep -E "Spad|^Pages|podglad|uwaga"
# oczekiwane: Spad ≥ 3.0 mm na wszystkich stronach.
# oczekiwane: znaczników cięcia
# oczekiwane: Pages:           1
# oczekiwane: plakat-podglad-1.png
```

Obejrzyj `plakat-podglad-1.png` (Read): tytuł ma wypełniać szerokość pola, a dane na siatce 12 kolumn stać pod nim.

### Ulotka A5 z obrazem, PDF/X-3 i kroje osadzone

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/ulotka.json" .
python-druk "$SKILL_DIR/scripts/obrazy-probne.py"
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/ulotka.py" ulotka.json ulotka.pdf x3
python-druk -c "import pikepdf; p = pikepdf.open('ulotka.pdf'); print(p.docinfo.get('/GTS_PDFXVersion'), [str(o.get('/OutputCondition')) for o in p.Root.OutputIntents])"
pdffonts ulotka.pdf | awk 'NR > 2 { print $(NF-4) }' | sort -u
# oczekiwane: PDF/X-3:2002
# oczekiwane: ISO Coated v2 300% (basICColor)
# oczekiwane: yes
```

### Katalog z danych: strony do wielokrotności 4 i numeracja

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/katalog.json" .
python-druk "$SKILL_DIR/scripts/obrazy-probne.py"
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/katalog.py" katalog.json katalog.pdf x4
pdfinfo katalog.pdf | grep Pages
danaco-preflight katalog.pdf | grep -E "Rozdzielczość|WYNIK"
# oczekiwane: Pages:           4
# oczekiwane: Rozdzielczość obrazów OK
# oczekiwane: WYNIK: OK
```

Okładka i 3 pozycje z pliku danych dają dokładnie jeden arkusz (4 strony); przy 5 stronach katalog dopełni się do 8.

### Papier firmowy DIN 5008 ze znacznikami składania

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/papier-firmowy.json" .
bash "$SKILL_DIR/scripts/sklad.sh" "$SKILL_DIR/scripts/papier-firmowy.py" papier-firmowy.json papier.pdf x4
danaco-preflight papier.pdf | grep -E "fonty|WYNIK"
pdftotext -layout papier.pdf - | grep -c "Oferta warsztatów"
# oczekiwane: Wszystkie fonty osadzone
# oczekiwane: WYNIK: OK
# oczekiwane: 1
```

### Polska typografia (czysty Python, bez Scribusa)

```bash przepis
python3 "$SKILL_DIR/scripts/typografia.py" 'Kupiłem a w domu w 1939-1945 ul. Długa 12 kosztuje 12 500 zł - tanio'
# oczekiwane: Kupiłem a␣w␣domu w␣1939–1945 ul.␣Długa 12 kosztuje 12␣500␣zł␣–␣tanio
```

Symbol ␣ oznacza twardą spację wstawioną przez program: spójnik `a` i przyimek `w` nie kończą wiersza, zakres dostaje półpauzę,
„zł” nie odrywa się od liczby, a pauza ma twardą spację przed sobą.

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

### Ścieżka względna: kod 0 Scribusa, kod 1 uruchamiacza

```bash przepis
# limit: 240
printf '%s\n' 'import scribus' 'scribus.newDocument((100, 100), (5, 5, 5, 5), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1)' 'p = scribus.PDFfile(); p.file = "wzgledny.pdf"; p.save()' > wzgledny.py
bash "$SKILL_DIR/scripts/sklad.sh" wzgledny.py 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=1
# oczekiwane: wyjątek w skrypcie składu
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Aborted`, `could not connect to display` | brak Xvfb | `xvfb-run -a` albo `sklad.sh` |
| plik nie powstaje, kod 0 | ścieżka względna; wyjątek w skrypcie | ścieżki od `SKLAD_KATALOG`, `sklad.sh` |
| strona 2,83× za duża | `PAPER_*` z `UNIT_MILLIMETERS` | krotka w mm, `PAPER_*_MM`, `skladlib.nowy_dokument` |
| tytuł łamie się w środku wyrazu | Scribus łamie po znakach i nie zgłasza przepełnienia | `dopasuj_rozmiar(..., wiersze=N)` |
| `tekst wychodzi poza ramkę` przy eksporcie | ramka niższa niż tekst | wysokość = wiersze × interlinia + ok. 1 mm |
| kolor marki za blady | `defineColorCMYK` przyjmuje 0–255 | `defineColorCMYKFloat` w procentach |
| preflight: TAC szczyt 400% | znaczniki cięcia w kolorze pasowania | poza TrimBox, ignoruj; kontroluj plik bez znaczników |
| inny profil niż żąda drukarnia | `pdf.printprofc` ignorowany | konwersja `gs` z plikiem PDF/X drukarni |
| obraz poniżej 300 ppi | zbyt mało pikseli na ramkę | px ≥ mm × 11,8; podmień źródło |
| `IndexError: Page number out of range` | `numPages` nie tworzy stron | `newPage(-1)`, `gotoPage` od 1 |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/workflow.md](references/workflow.md) | od zlecenia do pliku dla drukarni: pytania do klienta, kolejność, decyzje |
| [references/concept-and-grid.md](references/concept-and-grid.md) | zanim ułożysz stronę: idea, skala, siatka, marginesy, spady, formaty |
| [references/polish-typography.md](references/polish-typography.md) | styl akapitu, interlinia, dzielenie, wdowy i sieroty, twarde spacje, kroje |
| [references/color-and-export.md](references/color-and-export.md) | CMYK, czerń, TAC, profil ICC, wybór PDF/X-4, X-3 albo X-1a, preflight, verapdf |
| [references/quality-criteria.md](references/quality-criteria.md) | po czym poznać dobry druk; progi; lista kontrolna przed oddaniem |
| [references/common-agent-mistakes.md](references/common-agent-mistakes.md) | co model robi źle w składzie i jak to naprawić (złe → dobre) |
| [references/document-templates.md](references/document-templates.md) | parametry i klucze danych każdego wzoru, jak go przerobić |
| [references/integrations.md](references/integrations.md) | współpraca z inkscape, magick, transicc, libreoffice, pdfcpu, gs, verapdf |
| [references/api-and-patterns.md](references/api-and-patterns.md) | własny skrypt: stałe, kolory, ramki, kolumny, przepływ tekstu, ustawienia PDF |
| [scripts/sklad.sh](scripts/sklad.sh) | zawsze do uruchomienia skryptu składu |
| [scripts/skladlib.py](scripts/skladlib.py) | biblioteka składu: dokument w mm ze spadem, style, ramki, eksport z kontrolą przepełnienia |
| [scripts/typografia.py](scripts/typografia.py) | polska typografia tekstu także poza Scribusem (HTML, Typst) |
| [scripts/wizytowka.py](scripts/wizytowka.py), [plakat.py](scripts/plakat.py), [ulotka.py](scripts/ulotka.py), [katalog.py](scripts/katalog.py), [papier-firmowy.py](scripts/papier-firmowy.py) | wzory dokumentów |
| [scripts/kontrola-wyniku.sh](scripts/kontrola-wyniku.sh) | po każdym składzie: preflight, kroje, ramki, podgląd PNG |
| [scripts/obrazy-probne.py](scripts/obrazy-probne.py) | obrazy próbne o właściwej rozdzielczości do wzorów |
| `assets/*.json` | dane wejściowe wzorów do skopiowania i przerobienia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `SKILL.md`
