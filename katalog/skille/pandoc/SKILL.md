---
name: pandoc
description: "Pandoc 3.9 – konwersja dokumentów przez wspólne drzewo (AST): Markdown ↔ DOCX/ODT/HTML/EPUB/PPTX/LaTeX/Typst, PDF przez silnik typst, tectonic lub weasyprint, odczyt DOCX ze śledzonymi zmianami i obrazami, CSV/XLSX → tabela, cytowania (--citeproc), filtry Lua, szablon stylów Word (--reference-doc) i pliki ustawień (-d). Sięgaj po ten skill przy „zamień Markdown na Word/PDF”, „raport dla klienta z Markdown”, „odczytaj DOCX klienta do edycji”, „firmowy szablon dokumentu”, „bibliografia i przypisy”, „polskie cudzysłowy w dokumencie”. Nie czyta PDF (do tego pdftotext/docling) i nie robi składu precyzyjnego od zera (typst, weasyprint bezpośrednio)."
---

# pandoc — konwersja dokumentów, która zachowuje strukturę

## 1. Jak pandoc myśli (to wyjaśnia prawie każdy problem)

Pandoc czyta plik do **drzewa dokumentu** (AST: `Header`, `Para`, `Table`, `Quoted`, `Note`, `Image`…)
i z niego pisze format wyjściowy. Przenosi więc **strukturę i semantykę**, a nie wygląd:

- przechodzi: nagłówki z poziomami, akapity, listy, tabele, przypisy, cytaty, odnośniki, obrazy,
  wzory, metadane (tytuł, autor, data, język), style własne oznaczone w źródle;
- ginie lub się upraszcza: kroje, kolory, odstępy, układ strony z DOCX (wraca dopiero z szablonu),
  pola Worda, pola formularzy, SmartArt, komentarze (tylko w `--track-changes=all`), scalone komórki
  w formatach, które ich nie mają (Markdown GFM).

Wygląd wyniku pochodzi z **szablonu formatu docelowego**: `--reference-doc` (DOCX/ODT/PPTX),
zmienne `-V` (typst, LaTeX), `--css` (HTML, weasyprint). Gdy coś „zniknęło”, zajrzyj w drzewo:
`pandoc plik -t native | less` pokazuje, co pandoc faktycznie przeczytał.

Kiedy NIE pandoc:

| Zadanie | Narzędzie |
|---|---|
| PDF jako źródło (pandoc nie ma czytnika PDF) | `pdftotext -layout`, `docling`, `markitdown`, OCR: `ocrmypdf` |
| skład od zera z pełną kontrolą strony | `typst` bezpośrednio |
| strona HTML/CSS „co do piksela” → PDF | `weasyprint`, `vivliostyle`, `pagedjs-cli` |
| dokument z szablonu DOCX z polami danych (umowa, oferta) | `carbone-render` |
| wierna konwersja DOCX↔PDF z zachowaniem układu Worda | `unoserver`/`soffice` |
| operacje na gotowym PDF | `qpdf`, `pdfcpu`, `mutool` |

## 2. Uruchamianie na tym serwerze

- `pandoc` 3.9 (Lua 5.4) w `/danaco-nexus/danaco-programs/bin` → `/danaco-nexus/danaco-programs/dokumenty/pandoc/program/bin/pandoc`.
  Obok: `pandoc-lua` (interpreter filtrów) i `pandoc-crossref` 0.3.24 (numeracja rysunków/tabel –
  skill `narzedzia-dokumentow-dodatkowe`).
- `pandoc-server` usunięto z katalogu 30.09.2026 (zrywał połączenia); każdą konwersję wołaj jako proces.
- Wejście (51 formatów): m.in. `markdown`, `gfm`, `commonmark_x`, `docx`, `odt`, `html`, `epub`,
  `pptx`, `xlsx`, `csv`, `tsv`, `latex`, `typst`, `rst`, `org`, `ipynb`, `bibtex`. Wyjście: 75 formatów
  (`pandoc --list-output-formats`).
- **Silnik PDF zawsze jawnie.** Bez `--pdf-engine` pandoc woła `/usr/bin/pdflatex`, któremu brakuje
  pakietów: sprawdzone 01.10.2026 – `Error producing PDF. ! LaTeX Error: File 'xcolor.sty' not found.`

| Silnik | Czas (dokument testowy, 01.10.2026) | Kiedy |
|---|---|---|
| `--pdf-engine=typst` | 0,19 s | domyślny wybór: raporty, oferty, polskie znaki i cudzysłowy bez zabiegów |
| `--pdf-engine=weasyprint` (z `-s`) | 0,66 s | wygląd z własnego CSS (`--css firma.css`) |
| `--pdf-engine=tectonic` | 1,4 s (ciepła pamięć), ~10 s przy pierwszym pakiecie | dużo matematyki, wymóg LaTeX; pakiety z `/danaco-nexus/danaco-cache/tectonic` |

Pliki robocze i wyniki trzymaj w katalogu projektu lub `$TMPDIR`, nie w `~`.

Dialekt wejścia wybieraj świadomie (`-f`): `markdown` (domyślny, pandocowy) zna metadane YAML,
przypisy `[^1]`, atrybuty `{#id .klasa}`, bloki `:::`, cytowania `[@klucz]`, tabele siatkowe i
podpisy tabel `: Podpis`. `gfm` to Markdown GitHuba (tabele potokowe, listy zadań, bez cytowań i
atrybutów). `commonmark_x` – ścisła składnia CommonMark z rozszerzeniami. Tekst pisany przez agenta
dla pandoca pisz w `markdown`; plik z GitHuba czytaj jako `-f gfm`, żeby nie zinterpretować
przypadkowo `@słowo` jako cytowania.

## 3. Pułapki domyślnych ustawień – sprawdzone 01.10.2026

1. **Papier Letter.** `pandoc d.md -o d.pdf --pdf-engine=typst` dało `612 x 792 pts (letter)`; tak samo
   tectonic. Dla polskiego odbiorcy zawsze `-V papersize=a4` (wynik: `595.276 x 841.89 pts (A4)`).
   weasyprint daje A4 z domyślnego CSS.
2. **Angielskie cudzysłowy mimo `lang: pl-PL`.** Pandoc zamienia `"tekst"` na element `Quoted`; DOCX i
   HTML dostają `“tekst”`, tectonic też `“…”`. Tylko typst przy `lang: pl` składa `„tekst”`. Naprawa:
   filtr `references/pl-cudzyslowy.lua` (sprawdzony: DOCX `„cudzysłowem”`, wewnętrzne `«tak»`) albo
   w tectonic `-V csquotes=true`. Rozszerzenie `smart` zamienia też `--` na półpauzę `–`, a `...` na `…` –
   to jest pożądane.
3. **Kroje motywu Office w DOCX.** Domyślny `reference.docx` pandoca 3.9 korzysta z krojów motywu
   (Aptos). Na Linuksie LibreOffice podstawia NotoSerif; u klienta z nowym Office wygląda inaczej niż
   u nas. Ustal krój w szablonie (przepis 3).
4. **GFM a złożone tabele i ryciny.** `-t gfm` nie ma scalonych komórek ani podpisów rycin – pandoc
   wstawia wtedy surowy HTML (`<table>`, `<td colspan="2">`, `<figure>`). Treść jest, ale edycja
   trudniejsza. Sprawdź `grep -c '<table' wynik.md`; potrzebujesz czystego Markdownu z komórkami
   scalonymi – użyj `-t markdown` (tabele siatkowe).
5. **Ostrzeżenie to nie błąd.** Brakujący obraz daje `[WARNING] Could not fetch resource …` i kod 0.
   W skryptach dodawaj `--fail-if-warnings` (sprawdzone: kod 3).

## 4. Przepisy

### Przepis 1. Raport Markdown → PDF A4 po polsku

```markdown
---
title: "Raport kwartalny"
author: "Danaco"
date: 2026-10-01
lang: pl-PL
---
```
```bash
pandoc raport.md -o raport.pdf --pdf-engine=typst \
  -V papersize=a4 -V mainfont="DejaVu Sans" -V fontsize=10pt \
  -V section-numbering=1.1 --toc --fail-if-warnings
```
Sprawdzone 01.10.2026: A4, spis treści z numeracją `1 Wstęp`, `1.1 Tabela`, osadzone kroje
`DejaVuSans`, `„cudzysłowy”`, `–`, `…`, przypis dolny. Bez `mainfont` typst bierze Libertinus Serif.

### Przepis 2. Ustawienia w jednym pliku (`-d`) – powtarzalne budowanie

```yaml
# domyslne.yaml
from: markdown
to: pdf
pdf-engine: typst
filters:
  - pl-cudzyslowy.lua
variables:
  papersize: a4
  fontsize: 11pt
  mainfont: DejaVu Sans
metadata:
  lang: pl-PL
```
```bash
pandoc -d domyslne.yaml raport.md -o raport.pdf
```
Sprawdzone: 0,22 s, A4. Klucz filtrów to `filters:` – `lua-filter:` kończy się
`Unknown option "lua-filter"`. Plik ustawień trzymaj w repozytorium projektu razem ze źródłem.

### Przepis 3. Firmowy szablon Word bez otwierania Worda

```bash
pandoc -o reference.docx --print-default-data-file reference.docx
python-biuro references/styl_ref.py reference.docx szablon-firmy.docx "DejaVu Sans"
pandoc raport.md --reference-doc szablon-firmy.docx --lua-filter references/pl-cudzyslowy.lua -o raport.docx
```
`styl_ref.py` (python-docx 1.2.0) ustawia krój we wszystkich stylach i usuwa odwołania do krojów
motywu, nadaje rozmiar i kolor nagłówkom, A4 i marginesy 2,5 cm, dodaje styl akapitu `Ramka`.
Sprawdzone 01.10.2026: `<w:pgSz w:h="16838" w:w="11906"/>` (A4); po konwersji `soffice` do PDF w
`pdffonts` tylko DejaVuSans (przed usunięciem krojów motywu był jeszcze NotoSerif).

Nazwy stylów, które pandoc nadaje treści – je zmieniasz w szablonie: `Title`, `Author`, `Date`,
`Heading 1…9`, `First Paragraph`, `Body Text`, `Compact` (krótkie listy), `Table Caption`,
`Image Caption`, `Block Text` (cytat blokowy), `Source Code`, `Footnote Text`, `Hyperlink`.
Własny styl akapitu z Markdownu:

```markdown
::: {custom-style="Ramka"}
Akapit w stylu własnym.
:::
```
Sprawdzone: w DOCX pojawia się `w:pStyle w:val="Ramka"`; gdy szablon nie ma tego stylu, pandoc tworzy
pusty styl dziedziczący po domyślnym.

### Przepis 4. DOCX od klienta → Markdown do edycji

```bash
pandoc klient.docx --track-changes=accept --extract-media=. -t gfm --wrap=none -o klient.md
grep -c '<table\|<figure' klient.md      # ile fragmentów zostało w HTML
```
Decyzje:
- `--track-changes`: `accept` (domyślnie, stan „po zmianach”), `reject` (stan „przed”), `all` (zmiany
  jako `<span class="insertion" author=… date=…>` – do przeglądu, kto co zmienił). Sprawdzone 01.10.2026
  na DOCX z `w:ins`/`w:del`: accept → `DOPISANE Tekst…`, reject → `USUNIĘTE Tekst…`, all → oba z autorem.
- `--extract-media=.` zapisuje obrazy do `./media/` i podmienia ścieżki (sprawdzone: `./media/rId9.jpg`).
  Bez tej opcji obrazy z DOCX przepadają.
- `--wrap=none` – akapit w jednym wierszu, czytelne różnice w git.
- Tabele ze scalonymi komórkami wracają jako HTML (pułapka 4); chcesz Markdown – `-t markdown`.

### Przepis 5. Arkusz i CSV → tabela

```bash
pandoc dane.csv -f csv -t gfm -o dane.md
pandoc cennik.xlsx -t gfm                  # każdy arkusz jako sekcja ## Nazwa
```
Sprawdzone 01.10.2026: XLSX zapisany przez LibreOffice → `## Cennik` i tabela z wyliczoną formułą
(`25.0`). XLSX zapisany przez openpyxl → `Failed to parse XLSX: Entry not found: xl//xl/worksheets/
sheet1.xml`. Czytnik XLSX jest wrażliwy na budowę pliku: gdy zawiedzie, przepuść plik przez
`soffice --headless --convert-to xlsx` albo czytaj go w Pythonie (`python-dane`, `python-biuro`).
Liczby wychodzą z kropką dziesiętną – do polskiego dokumentu sformatuj je wcześniej.

### Przepis 6. Bibliografia i cytowania

```markdown
---
lang: pl-PL
bibliography: zrodla.bib
csl: styl.csl          # opcjonalnie; domyślnie Chicago author-date
---
Jak pisze Kowalski [@kowalski2024, s. 12], zasady są proste.

# Bibliografia
```
```bash
pandoc praca.md --citeproc -o praca.docx
```
Sprawdzone: `Jak pisze Kowalski (Kowalski 2024, 12)…` i wpis `Kowalski, Jan. 2024. Typografia polska
w praktyce. Wydawnictwo Danaco.` Bibliografia trafia na koniec dokumentu (pod ostatni nagłówek).
Styl CSL wymagany przez uczelnię lub wydawcę podaj plikiem `csl:` – katalog nie ma polskiej
kolekcji CSL, plik trzeba dostarczyć z zadaniem.

### Przepis 7. Filtr Lua – reguła redakcyjna w trakcie konwersji

Filtr dostaje elementy drzewa i zwraca zmienione. Wzorzec z `references/pl-cudzyslowy.lua`:

```lua
function Quoted(el)
  local otw, zam = '„', '”'
  if el.quotetype == 'SingleQuote' then otw, zam = '«', '»' end
  local wynik = pandoc.Inlines{pandoc.Str(otw)}
  wynik:extend(el.content)
  wynik:insert(pandoc.Str(zam))
  return wynik
end
```
Sprawdzone: `Mówi 'tak' i "nie".` → `Mówi «tak» i „nie”.` Inne typowe filtry: usunięcie obrazów
przed eksportem do tekstu (`function Image() return {} end`), podniesienie poziomu nagłówków,
zamiana bloku `::: uwaga` na styl. Filtry stosuj w kolejności podania; `pandoc-crossref` przed `--citeproc`.

### Przepis 8. Inne formaty wyjścia

| Wyjście | Polecenie | Uwaga |
|---|---|---|
| HTML samodzielny | `pandoc d.md -s --metadata title="…" -o d.html` | bez `-s` tylko fragment `<body>`; `--embed-resources` wkleja obrazy i CSS |
| EPUB | `pandoc d.md -o d.epub --metadata title="…"` | dostępność sprawdź `ace`, poprawność `epubcheck` (skill `ebooki`) |
| PPTX | `pandoc slajdy.md -o slajdy.pptx --reference-doc szablon.pptx` | slajd = nagłówek poziomu 2; ładniejsze slajdy: `marp`, `slidev` |
| ODT | `pandoc d.md -o d.odt --reference-doc szablon.odt` | dla klientów na LibreOffice |
| Typst (źródło) | `pandoc d.md -t typst -o d.typ` | potem ręczne dopracowanie składu w `typst` |
| Markdown ścisły | `-t markdown_strict` / `-t commonmark` | gdy odbiorca nie zna rozszerzeń pandoca |

## 5. Kontrola jakości wyniku

| Co | Jak | Oczekiwany wynik |
|---|---|---|
| konwersja bez ostrzeżeń | `--fail-if-warnings` | kod 0 |
| format papieru | `pdfinfo w.pdf \| grep 'Page size'` | `595.x x 841.89 pts (A4)` |
| polskie znaki i cudzysłowy | `pdftotext w.pdf - \| grep -c '„'` | > 0, brak `“` |
| kroje osadzone | `pdffonts w.pdf` | `emb yes` dla wszystkich, właściwy krój |
| DOCX: style i papier | `unzip -p w.docx word/document.xml \| grep -o '<w:pgSz[^>]*>'` | `w:w="11906"` |
| DOCX otwiera się poprawnie | `soffice --headless --convert-to pdf w.docx` + podgląd strony | brak pustych stron |
| kompletność odczytu DOCX | liczba nagłówków/tabel w źródle i w `.md` (`grep -c '^#'`) | zgodna |
| wygląd | `pdftoppm -png -r 80 -f 1 -l 1 w.pdf podglad` i obejrzenie | układ zgodny z zamiarem |

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `File 'xcolor.sty' not found` | brak `--pdf-engine`, użyto systemowego pdflatex | `--pdf-engine=typst` |
| PDF w formacie Letter | domyślny papier szablonu | `-V papersize=a4` |
| `“…”` w polskim DOCX | `Quoted` pisany po angielsku | filtr `pl-cudzyslowy.lua` |
| inny krój u klienta niż w podglądzie | kroje motywu (Aptos) w szablonie | `styl_ref.py` |
| obrazy zniknęły po DOCX → MD | brak `--extract-media` | `--extract-media=.` |
| `<table>` w Markdownie | scalone komórki/podpisy w GFM | `-t markdown` lub uproszczenie tabeli |
| `Unknown option "lua-filter"` w `-d` | zła nazwa klucza | `filters:` |
| `Failed to parse XLSX` | plik z biblioteki o nietypowej budowie | `soffice --convert-to xlsx` albo Python |
| HTML bez stylu i tytułu | brak `-s` | `-s --metadata title=…` |
| tectonic: `File 'X.sty' not found` przy pierwszym użyciu | pakietu brak we wspólnej pamięci | jednorazowa kompilacja z siecią na koncie admin, potem offline |

## 7. Łańcuchy z innymi programami

- Klient przysyła DOCX → przepis 4 → redakcja (`copy-redakcja`, `languagetool`, `hunspell`) →
  przepis 1 (PDF) i przepis 3 (DOCX) z tego samego Markdownu.
- Skan lub PDF jako źródło → `ocrmypdf`/`docling`/`markitdown` → Markdown → pandoc.
- Raport techniczny z numeracją rysunków → `pandoc --filter pandoc-crossref --citeproc`.
- PDF do archiwum → typst `--pdf-standard a-2b` (skill `typst`) lub `verapdf` do kontroli.
- Pliki pomocnicze: `references/pl-cudzyslowy.lua`, `references/styl_ref.py` (oba sprawdzone 01.10.2026).

## 8. Licencja

Pandoc – GPL-2.0-or-later. Użycie jako zewnętrznego programu do konwersji dokumentów klienta nie
nakłada obowiązków na treść dokumentów; obowiązki GPL dotyczą tylko rozpowszechniania zmienionego
kodu pandoca.
