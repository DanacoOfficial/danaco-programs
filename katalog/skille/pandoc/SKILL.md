---
name: pandoc
description: "Konwertuje dokumenty przez wspólne drzewo struktury (Pandoc 3.9): Markdown ↔ DOCX, ODT, HTML, EPUB, PPTX, LaTeX, Typst i dziesiątki innych formatów, PDF przez silnik typst, weasyprint albo tectonic, DOCX klienta do Markdown ze śledzonymi zmianami i obrazami, CSV i XLSX do tabeli, bibliografia (--citeproc), filtry Lua, firmowy szablon Word (--reference-doc), pliki ustawień (-d). Używaj zawsze, gdy pada: zamień Markdown na Word lub PDF, raport dla klienta z Markdown, odczytaj DOCX do edycji, szablon dokumentu firmy, przypisy i bibliografia, polskie cudzysłowy w dokumencie. PDF jako źródło czytają pdftotext i docling, wierną konwersję Worda do PDF robi libreoffice, skład od zera typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0427
  program: pandoc
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.9"
---

# pandoc

Pandoc czyta plik do **drzewa dokumentu** (`Header`, `Para`, `Table`, `Quoted`, `Note`, `Image`…)
i z niego pisze format docelowy. Przenosi strukturę i semantykę, nie wygląd:

- przechodzą: nagłówki z poziomami, akapity, listy, tabele, przypisy, cytaty, odnośniki, obrazy,
  wzory, metadane (tytuł, autor, data, język), style własne oznaczone w źródle;
- giną albo się upraszczają: kroje, kolory, odstępy, układ strony z DOCX, pola Worda i formularzy,
  SmartArt, komentarze, scalone komórki w formatach, które ich nie znają.

Wygląd wyniku pochodzi z szablonu formatu docelowego: `--reference-doc` (DOCX, ODT, PPTX), zmienne
`-V` (typst, LaTeX), `--css` (HTML, weasyprint). Gdy coś „zniknęło”, sprawdź drzewo:
`pandoc plik -t native | less`.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pandoc` → `dokumenty/pandoc/program/bin/pandoc` |
| wersja | pandoc 3.9, Lua 5.4; 51 formatów wejścia, 75 wyjścia (`--list-input-formats`, `--list-output-formats`) |
| polecenia pakietu | `pandoc-lua` (interpreter skryptów Lua z modułem `pandoc`), `pandoc-server` (zastępnik w Pythonie, niżej) |
| silniki PDF | `typst` 0,2–0,6 s (pierwszy wybór), `weasyprint` (wygląd z CSS), `tectonic` (dużo matematyki, pierwsze użycie pakietu około 10 s) |

## Kiedy nie pandoc

| Zadanie | Program |
|---|---|
| PDF jako źródło (pandoc nie czyta PDF) | `pdftotext -layout`, `docling`, `markitdown`; skan: `ocrmypdf` |
| skład od zera z pełną kontrolą strony | `typst` |
| HTML i CSS co do piksela → PDF | `weasyprint`, `vivliostyle` |
| dokument z szablonu DOCX z polami danych | `carbone-render` |
| wierna konwersja DOCX, XLSX, PPTX → PDF z układem Worda | `libreoffice`, `unoconvert` |
| operacje na gotowym PDF | `qpdf`, `pdfcpu`, `mutool` |
| raport z wykonywanym kodem | `quarto` |
| numeracja rysunków i tabel z odsyłaczami | `pandoc-crossref` jako filtr (`-F pandoc-crossref`) |

## Pułapki domyślnych ustawień

1. **Bez `--pdf-engine` pada.** Pandoc woła systemowy `pdflatex`, któremu brakuje pakietów:
   „LaTeX Error: File `xcolor.sty' not found”, kod 43. Zawsze `--pdf-engine=typst`.
2. **Papier Letter.** typst i tectonic dają 612 × 792 pt; dla polskiego odbiorcy `-V papersize=a4`.
3. **Angielskie cudzysłowy mimo `lang: pl-PL`.** DOCX, HTML i tekst dostają `“…”`; typst składa
   `„…”` tylko dla podwójnych (pojedyncze wychodzą `’…’`). Naprawa: filtr
   `scripts/pl-cudzyslowy.lua`. Rozszerzenie `smart` zamienia też `--` na `–` i `...` na `…`.
4. **Kroje motywu Office w DOCX.** Domyślny `reference.docx` korzysta z krojów motywu (Aptos):
   u klienta z nowym Office dokument wygląda inaczej niż w podglądzie. Ustal krój szablonem
   (`scripts/styl_ref.py`).
5. **GFM a złożone tabele.** `-t gfm` nie zna scalonych komórek ani podpisów rycin — pandoc wstawia
   surowy HTML (`<table>`, `<figure>`); czysty Markdown z tabelą siatkową daje `-t markdown`.
6. **Ostrzeżenie to nie błąd.** Brakujący obraz to `[WARNING] Could not fetch resource` i kod 0;
   w skryptach `--fail-if-warnings` (kod 3).
7. **`pandoc-server` z pakietu 3.9 zrywa połączenia** („TimerManager requires linking against the threaded
   runtime”, binarka bez środowiska wątkowego). Naprawa 2026-10-12:
   `bin/pandoc-server` to zastępnik w Pythonie z tym samym protokołem HTTP/JSON na `127.0.0.1` (domyślnie port 3030,
   `--port N`): `POST /` z polami `text`, `from`, `to`, `standalone`, `variables`, `metadata`, `citeproc`, `wrap`,
   `toc`…, `POST /batch`, `GET /version`. Każda konwersja to osobny proces `pandoc --sandbox` (bez filtrów i dostępu do
   plików); z `Accept: application/json` odpowiedź to `{"output","base64","messages"}`, formaty binarne (docx, epub,
   pptx) przychodzą jako base64. Porty wybieraj powyżej 20000 i dodaj `NO_PROXY=127.0.0.1` dla `curl`.

Dialekt wejścia wybieraj świadomie (`-f`): `markdown` (pandocowy: YAML, przypisy `[^1]`, atrybuty
`{#id .klasa}`, bloki `:::`, cytowania `[@klucz]`), `gfm` (Markdown GitHuba — czytaj tak pliki
z GitHuba, żeby `@słowo` nie stało się cytowaniem), `commonmark_x`.

## Przepisy

### Markdown → PDF A4 po polsku

```bash przepis
printf -- '---\ntitle: "Raport kwartalny"\nlang: pl-PL\n---\n\n# Wstęp\n\nKlient mówi "tak" -- a my...\n' > raport.md
pandoc raport.md -o raport.pdf --pdf-engine=typst -V papersize=a4 -V mainfont="DejaVu Sans" --toc --fail-if-warnings
pdfinfo raport.pdf | grep 'Page size'
pdftotext raport.pdf - | grep mówi
# oczekiwane: 595.276 x 841.89 pts (A4)
# oczekiwane: Klient mówi „tak” – a my…
```

Bez `mainfont` typst bierze Libertinus Serif. Numeracja rozdziałów: `-V section-numbering=1.1`.

### Plik ustawień `-d` z filtrem polskich cudzysłowów → DOCX

```bash przepis
printf 'Mówi "nie" i '"'"'tak'"'"'.\n' > tekst.md
printf 'from: markdown\nto: docx\nfilters:\n  - %s\nmetadata:\n  lang: pl-PL\n' "$SKILL_DIR/scripts/pl-cudzyslowy.lua" > ustawienia.yaml
pandoc -d ustawienia.yaml tekst.md -o tekst.docx
unzip -p tekst.docx word/document.xml | grep -o '„nie”\|«tak»'
pandoc tekst.md -t plain
# oczekiwane: „nie”
# oczekiwane: «tak»
# oczekiwane: Mówi “nie” i ‘tak’.
```

Ostatni wiersz pokazuje wynik bez filtra. Klucz filtrów w pliku ustawień to `filters:`; plik
ustawień trzymaj w repozytorium projektu razem ze źródłem.

### Firmowy szablon Word bez Worda

```bash przepis
pandoc -o reference.docx --print-default-data-file reference.docx
python-biuro "$SKILL_DIR/scripts/styl_ref.py" reference.docx szablon-firmy.docx "DejaVu Sans"
printf '# Oferta\n\n::: {custom-style="Ramka"}\nWarunki specjalne.\n:::\n' > oferta.md
pandoc oferta.md --reference-doc szablon-firmy.docx -o oferta.docx
unzip -p oferta.docx word/document.xml | grep -o '<w:pgSz[^>]*>\|w:val="Ramka"' | sort -u
# oczekiwane: szablon: szablon-firmy.docx
# oczekiwane: w:w="11906"
# oczekiwane: w:val="Ramka"
```

Style, które pandoc nadaje treści, zmieniasz w szablonie: `Title`, `Author`, `Date`,
`Heading 1…9`, `First Paragraph`, `Body Text`, `Compact`, `Table Caption`, `Image Caption`,
`Block Text`, `Source Code`, `Footnote Text`, `Hyperlink`. Blok `::: {custom-style="Nazwa"}`
nadaje akapitom styl własny; brakujący w szablonie styl pandoc tworzy jako pusty.

### DOCX klienta → Markdown: śledzone zmiany

```bash przepis
printf 'Tekst [DOPISANE]{.insertion author="Jan Nowak" date="2026-10-10T10:00:00Z"} i [USUNIĘTE]{.deletion author="Jan Nowak" date="2026-10-10T10:00:00Z"} koniec.\n' > zmiany.md
pandoc zmiany.md -o klient.docx
pandoc klient.docx --track-changes=accept -t gfm --wrap=none
pandoc klient.docx --track-changes=reject -t gfm --wrap=none
pandoc klient.docx --track-changes=all -t gfm --wrap=none | grep -o 'author="Jan Nowak"' | head -1
# oczekiwane: Tekst DOPISANE i koniec.
# oczekiwane: Tekst i USUNIĘTE koniec.
# oczekiwane: author="Jan Nowak"
```

Przy prawdziwym DOCX dodaj `--extract-media=.` — obrazy trafią do `./media/`, bez tej opcji
przepadają. `--wrap=none` daje akapit w jednym wierszu (czytelne różnice w git). Liczbę fragmentów
w HTML sprawdzisz `grep -c '<table\|<figure' klient.md`.

### CSV, bibliografia i ostrzeżenie jako błąd

```bash przepis
printf 'Nazwa,Cena\nUsługa,"1 200,00 zł"\n' > cennik.csv
pandoc cennik.csv -f csv -t gfm
printf '@book{kowalski2024,\n author = {Kowalski, Jan},\n title = {Typografia polska w praktyce},\n publisher = {Wydawnictwo Danaco},\n year = {2024}\n}\n' > zrodla.bib
printf -- '---\nlang: pl-PL\nbibliography: zrodla.bib\n---\nJak pisze Kowalski [@kowalski2024, s. 12], zasady są proste.\n' > praca.md
pandoc praca.md --citeproc -t plain
printf '![logo](brak.png)\n' > obraz.md
pandoc obraz.md -o obraz.docx --fail-if-warnings 2>&1 || echo "kod=$?"
# oczekiwane: | Usługa | 1 200,00 zł |
# oczekiwane: (Kowalski 2024, 12)
# oczekiwane: Kowalski, Jan. 2024. Typografia polska w praktyce.
# oczekiwane: Could not fetch resource brak.png
# oczekiwane: kod=3
```

Domyślny styl cytowań to Chicago author-date; wymagany przez uczelnię lub wydawcę podaj plikiem
`csl:` (katalog nie ma polskiej kolekcji CSL). XLSX czyta `pandoc cennik.xlsx -t gfm` (każdy arkusz
jako sekcja), ale plik zapisany przez openpyxl kończy się „Failed to parse XLSX” — przepuść go przez
`unoconvert` albo czytaj w Pythonie (`python-dane`).

### Błąd domyślnego silnika PDF

```bash przepis
printf '# Test\n' > t.md
pandoc t.md -o t.pdf 2>&1 | grep -o "File .xcolor.sty' not found" || true
pandoc t.md -o t.pdf > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: xcolor.sty' not found
# oczekiwane: kod=43
```

## Inne formaty wyjścia

| Wyjście | Polecenie | Uwaga |
|---|---|---|
| HTML samodzielny | `pandoc d.md -s --metadata title="…" -o d.html` | bez `-s` tylko fragment; `--embed-resources` wkleja obrazy i CSS |
| EPUB | `pandoc d.md -o d.epub --metadata title="…"` | poprawność `epubcheck`, dostępność `ace` |
| PPTX | `pandoc slajdy.md -o slajdy.pptx --reference-doc szablon.pptx` | slajd = nagłówek 2. poziomu; ładniejsze: `marp`, `slidev` |
| ODT | `pandoc d.md -o d.odt --reference-doc szablon.odt` | dla klientów na LibreOffice |
| Typst | `pandoc d.md -t typst -o d.typ` | dalszy skład w `typst` |
| PDF z CSS | `pandoc d.md -s -o d.pdf --pdf-engine=weasyprint --css firma.css` | A4 z domyślnego CSS |

Filtr Lua dostaje elementy drzewa i zwraca zmienione (wzór: `scripts/pl-cudzyslowy.lua`). Typowe
filtry: usunięcie obrazów (`function Image() return {} end`), podniesienie poziomu nagłówków, zamiana
bloku `::: uwaga` na styl. Kolejność: `pandoc-crossref` przed `--citeproc`. Samodzielny skrypt na
module `pandoc` uruchamia `pandoc-lua skrypt.lua`.

## Kontrola wyniku

| Co | Jak | Oczekiwane |
|---|---|---|
| bez ostrzeżeń | `--fail-if-warnings` | kod 0 |
| papier | `pdfinfo w.pdf \| grep 'Page size'` | `595.276 x 841.89 pts (A4)` |
| cudzysłowy | `pdftotext w.pdf - \| grep -c '“'` | 0 |
| kroje | `pdffonts w.pdf` | `emb yes`, właściwy krój |
| DOCX: papier | `unzip -p w.docx word/document.xml \| grep -o '<w:pgSz[^>]*>'` | `w:w="11906"` |
| kompletność odczytu DOCX | liczba nagłówków i tabel w źródle i w `.md` | zgodna |
| wygląd | `pdftoppm -png -r 80 -f 1 -l 1 w.pdf podglad` i obejrzenie | układ zgodny z zamiarem |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/pl-cudzyslowy.lua` | każdy polski dokument DOCX, HTML, ODT, EPUB albo tekst — zamienia `“…”` na `„…”` i `‘…’` na `«…»` |
| `scripts/styl_ref.py` | firmowy szablon `--reference-doc`: krój bez motywu Office, nagłówki, A4, marginesy, styl `Ramka` (uruchamiaj `python-biuro`) |

Łańcuchy: DOCX klienta → Markdown → redakcja (`languagetool`, `hunspell`) → PDF i DOCX z jednego
źródła; skan → `ocrmypdf` albo `docling` → Markdown → pandoc; PDF do archiwum → typst
z `--pdf-standard a-2b` i kontrola `verapdf`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pandoc` · danaco-id-0427 · plik `SKILL.md`
