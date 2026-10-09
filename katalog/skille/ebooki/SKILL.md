---
name: ebooki
description: "Produkcja i kontrola e-booków — konwersja między formatami (EPUB, AZW3/Kindle, MOBI, PDF, DOCX) i zarządzanie metadanymi (Calibre `ebook-convert`/`ebook-meta`), oraz formalna walidacja pliku EPUB przed wysyłką do dystrybutora (`epubcheck`). Sięgaj po ten skill, gdy trzeba zamienić dokument (HTML, DOCX, tekst) w e-book, ustawić/poprawić tytuł-autora-okładkę-ISBN gotowego pliku, przygotować wersję na czytnik Kindle albo sprawdzić, czy plik EPUB przejdzie kontrolę jakości sklepu (Legimi, Publio, Amazon KDP, Empik) przed wysyłką."
license: Calibre (`ebook-convert`, `ebook-meta`) — licencja GNU GPLv3, użycie komercyjne dozwolone (produkcja i sprzedaż e-booków klienta nie podlega ograniczeniom GPL, o ile nie redystrybuuje się zmodyfikowanego kodu Calibre). EPUBCheck — licencja BSD-3-Clause (W3C/DAISY/Adobe), bez ograniczeń komercyjnych.
---

# ebooki — produkcja e-booka, który przejdzie sklep i spełni wymogi dostępności

Narzędzia: `ebook-convert` i `ebook-meta` (Calibre 9.2.1, `/usr/bin`), `epubcheck` (EPUBCheck 5.4.0),
a obok nich `pandoc` 3.9 i `ace` (DAISY Ace — kontrola dostępności). Sprawdzone 02.10.2026 na
danaco-nexus na wspólnym źródle Markdown/HTML z polskim tekstem, obrazem, przypisem i okładką.

## 1. Co odróżnia dobry e-book od przeciętnego

Przeciętny e-book „otwiera się w czytniku”. Dobry spełnia wszystkie punkty:

1. **EPUB 3**, zero błędów i ostrzeżeń `epubcheck` (sklepy odrzucają pliki z błędami; ostrzeżenia
   bywają powodem odrzucenia w KDP i Apple Books).
2. **Dostępność.** Od 28.06.2025 Europejski Akt o Dostępności (w Polsce ustawa o zapewnianiu
   spełniania wymagań dostępności) obejmuje e-booki sprzedawane konsumentom: struktura nagłówków,
   spis treści, kolejność czytania, teksty alternatywne obrazów, określony język, metadane
   `schema:accessibility*`. Kontrola: `ace` bez naruszeń.
3. **Metadane**: tytuł, autor, język `pl`, wydawca, ISBN (osobny ISBN dla każdego formatu: EPUB,
   PDF, MOBI/AZW3 to różne wydania), opis, prawa.
4. **Okładka** własna, 1600 × 2560 px (proporcja 1:1,6), JPEG lub PNG, RGB, czytelna jako miniatura
   ok. 150 px wysokości (tytuł dużym krojem).
5. **Nawigacja**: spis treści `nav` z rozdziałami w kolejności czytania, nagłówki h1/h2 zgodne
   z hierarchią.
6. **Polska typografia**: cudzysłowy „…”, półpauza – w zakresach i wtrąceniach, twarde spacje po
   jednoliterowych spójnikach i przyimkach (a, i, o, u, w, z) oraz między liczbą a jednostką; `lang="pl"`
   w każdym pliku XHTML (od tego zależy dzielenie wyrazów i wymowa w syntezie mowy).
7. **Obrazy** w rozmiarze docelowym (szerokość 1200–1600 px wystarcza), bez zbędnych megabajtów —
   KDP nalicza opłatę za dostarczenie od rozmiaru pliku.

## 2. Wybór narzędzia — pandoc czy Calibre

Sprawdzone 02.10.2026 na tym samym źródle:

| Ścieżka | epubcheck | ace (dostępność) | Uwagi |
|---|---|---|---|
| `pandoc ks.md -o x.epub --toc --epub-cover-image=…` | EPUB 3.4, 0 błędów, 0 ostrzeżeń | 1 naruszenie (brak `accessibilitySummary`); z polem w metadanych — **pass** | czysty HTML5, `lang` w plikach, metadane schema: dodane automatycznie |
| `ebook-convert ks.html x.epub` (domyślnie EPUB 2) | **3 błędy RSC-005** (`<header>`, atrybut `class` na `<html>` — HTML5 w EPUB 2) | — | domyślna wersja EPUB 2.0.1 nie nadaje się dla źródła HTML5 |
| `ebook-convert ks.html x.epub --epub-version 3` | 1 ostrzeżenie NAV-011 (przypis w spisie treści poza kolejnością) | 8 naruszeń, w tym `epub-lang`, brak metadanych dostępności | dzieli plik na części `*_split_*`, dorzuca własne klasy CSS |
| `pandoc dokument.docx -o x.epub` / `ebook-convert dokument.docx x.epub --epub-version 3` | oba 0 błędów | — | z DOCX obie drogi poprawne |

**Decyzja:** e-book do sprzedaży budujesz **pandoc z Markdown lub DOCX** (struktura i dostępność
od razu poprawne). Calibre służy do: konwersji gotowego EPUB na AZW3/PDF/DOCX, edycji metadanych
(`ebook-meta`), wyciągania okładki i przerabiania cudzych plików (MOBI, AZW3, FB2 → EPUB). Gdy
źródłem jest PDF — najpierw tekst (`pdftotext`, `docling`), redakcja, dopiero potem e-book.

## 3. Przepis główny — EPUB 3 do sklepu z Markdown

```bash
cat > meta.yaml <<'EOF'
title: "Poradnik testowy"
author: "Jan Kowalski"
lang: pl-PL
publisher: "Danaco"
rights: "© 2026 Danaco"
identifier:
  - scheme: ISBN-13
    text: "978-83-00000-00-0"
description: "Krótki opis do karty produktu."
accessibilitySummary: "Publikacja ma strukturę nagłówków, spis treści, teksty alternatywne obrazów i określony język."
EOF
pandoc rozdzialy/*.md --metadata-file=meta.yaml \
  --lua-filter=/danaco-nexus/danaco-programs/katalog/skille/ebooki/references/sierotki.lua \
  --toc --toc-depth=2 --split-level=1 \
  --epub-cover-image=okladka.jpg --css=styl.css -o ksiazka.epub
epubcheck --failonwarnings ksiazka.epub && ace -s -o "$TMPDIR/ace" ksiazka.epub
jq -r '.["earl:result"]["earl:outcome"]' "$TMPDIR/ace/report.json"      # musi być: pass
```

- Pandoc dodaje automatycznie `schema:accessMode`, `accessibilityFeature` (alternativeText,
  readingOrder, structuralNavigation, tableOfContents), `accessibilityHazard none`; brakuje tylko
  `accessibilitySummary` — po dodaniu do metadanych `ace` daje **pass** (sprawdzone).
- Teksty alternatywne: `![Wykres sprzedaży w 2026 r.](wykres.png)` — opis treści, nie „obrazek”.
  Obraz czysto dekoracyjny: `![](ozdobnik.png){alt=""}`.
- `references/sierotki.lua` (sprawdzony): „W domu i w pracy, z kotem o 5 kg w 2026 r.” →
  `W⍽domu i⍽w⍽pracy, z⍽kotem o⍽5⍽kg w⍽2026⍽r.` (⍽ = twarda spacja U+00A0). Cudzysłowy i półpauzy
  pandoc zostawia takie, jakie są w źródle — popraw je w tekście (`"` → „…”, ` - ` → ` – `).
- Arkusz `styl.css` minimalny: `body{hyphens:auto} p{text-indent:1.2em;margin:0}
  h1{page-break-before:always}` — czytnik i tak nadpisuje krój i rozmiar; nie ustawiaj kolorów
  tekstu ani tła (tryb nocny), stałych rozmiarów w px ani justowania bez `hyphens`.

## 4. Kontrola jakości przed wysyłką

| Kontrola | Polecenie | Próg |
|---|---|---|
| zgodność ze specyfikacją | `epubcheck --failonwarnings plik.epub` | kod 0, `0 fatals / 0 errors / 0 warnings` |
| raport do skryptu | `epubcheck plik.epub -j raport.json` | `jq '.messages|length'` = 0 |
| dostępność | `ace -s -o katalog plik.epub` | `earl:outcome` = `pass` |
| metadane | `ebook-meta plik.epub`; ISBN: `unzip -p plik.epub '*.opf' \| grep identifier` | tytuł, autor, `Languages: pol`, wydawca; ISBN z pandoc (`scheme: ISBN-13` → ONIX typ 15) jest w OPF, choć `ebook-meta` go nie wypisuje |
| okładka | `ebook-meta plik.epub --get-cover o.jpg && magick identify o.jpg` | 1600×2560 lub większa, proporcja 1,6 |
| język w treści | `unzip -p plik.epub '*.xhtml' \| grep -c 'lang="pl'` | > 0 w każdym pliku |
| sierotki | `unzip -p plik.epub '*.xhtml' \| grep -cP ' (?:[aiouwzAIOUWZ]) '` | 0 |
| rozmiar | `ls -l`; `unzip -l plik.epub \| sort -k1 -n \| tail` | obrazy < 1 MB każdy |
| wygląd | otwórz w czytniku lub `ebook-convert plik.epub podglad.pdf` i obejrzyj 3–4 strony | okładka, spis treści, przypisy działają |

Ostrzeżenia `epubcheck` bez `--failonwarnings` dają kod 0 — czytaj wiersz `Messages:`.

## 5. Calibre — konwersje i metadane

```bash
ebook-convert ksiazka.epub ksiazka.azw3                 # Kindle (wgrywanie na czytnik)
ebook-convert ksiazka.epub ksiazka.pdf                  # PDF roboczy (reflow, nie do druku)
ebook-convert ksiazka.epub ksiazka.docx                 # dla redaktora
ebook-convert stary.mobi nowy.epub --epub-version 3     # odzyskanie starego pliku
ebook-meta ksiazka.epub --title "…" --authors "…" --isbn 9788300000000 --tags "a,b"
ebook-meta ksiazka.epub --cover okladka.jpg             # zwykły odczyt nie pokazuje okładki
ebook-meta ksiazka.epub --get-cover sprawdz.jpg         # jedyna pewna kontrola okładki
```

- Każda konwersja małej książki: 0,2–1,5 s. EPUB → AZW3 rośnie z 37 KB do 147 KB (Kindle trzyma
  dwie wersje formatu w jednym pliku) — to normalne.
- Bez `--cover` Calibre generuje okładkę zastępczą (`Generating default cover`) — w produkcie
  nigdy jej nie zostawiaj.
- `--language` przyjmuje `pl` i `pol`; w OPF zapisuje się `pol` — oba poprawne dla sklepów.
- Brak spisu treści w źródle daje w AZW3 komunikat `Document has no ToC, MOBI will have no NCX index`
  — nawigacji nie naprawisz konwersją, popraw nagłówki w źródle.
- `ebook-convert … .pdf` to podgląd, nie skład do druku — wersję drukowaną składaj osobno
  (`typst`, `tectonic`, `weasyprint`, `scribus`; skill `pagedjs-cli` lub `quarto`).

**Kanały dystrybucji (stan wiedzy, nie sprawdzone na serwerze):** Amazon KDP przyjmuje EPUB i DOCX
(MOBI do KDP nie jest już przyjmowany); AZW3 służy do wgrania na własny czytnik. Polskie platformy
(Legimi, Publio, Empik, Woblink, Virtualo) przyjmują EPUB 3, często także MOBI generowany przez
nie same. Zabezpieczenie: znak wodny lub DRM nakłada dystrybutor, nie wydawca w pliku.

## 6. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `RSC-005 … element "header" not allowed` | Calibre zapisał EPUB 2 ze źródła HTML5 | `--epub-version 3` albo pandoc |
| `NAV-011 "toc" nav must be in reading order` | przypisy/odsyłacze trafiły do spisu treści | pandoc; w Calibre `--level1-toc '//h:h1'` |
| `PKG-007 mimetype` | plik spakowany zwykłym `zip` (mimetype nie pierwszy lub skompresowany) | `zip -X0 x.epub mimetype && zip -Xr9D x.epub META-INF EPUB` |
| ace: `epub-lang` | brak `lang` w plikach XHTML | `lang: pl-PL` w metadanych pandoc |
| ace: `metadata-accessibilitysummary` | brak opisu dostępności | pole `accessibilitySummary` |
| ace: `image-alt` | obraz bez opisu | tekst alternatywny w `![…](…)` |
| polskie znaki jako krzaki | źródło HTML bez `<meta charset="utf-8">` | deklaracja kodowania; Markdown zawsze UTF-8 |
| jedna litera na końcu wiersza | brak twardych spacji | `sierotki.lua` |
| okładka rozmyta w sklepie | za mała lub zła proporcja | 1600×2560, sprawdź `magick identify` |

## 7. Łączenie z innymi programami

- `pandoc` (skill `pandoc`) — budowa EPUB, filtry Lua, szablon DOCX dla redaktora.
- `ace` (skill `ace`) — pełny raport dostępności HTML.
- `languagetool` / `narzedzia-tekstu-pl` — korekta tekstu i typografii przed składem.
- `magick` — okładka: `magick okladka.png -resize 1600x2560^ -gravity center -extent 1600x2560 -quality 90 okladka.jpg`.
- `vips`, `oxipng`, `jpegoptim` — zmniejszenie obrazów przed wstawieniem.
- `verapdf` — gdy obok e-booka powstaje PDF do archiwum (PDF/A).

## 8. Licencja

Calibre — GPLv3 (produkcja i sprzedaż e-booków bez ograniczeń; GPL dotyczy kodu Calibre).
EPUBCheck — BSD-3-Clause. Pandoc — GPLv2+. Ace — MIT. Kroje osadzane w EPUB muszą mieć licencję
pozwalającą na osadzanie w e-bookach (OFL — tak; kroje systemowe komercyjne — zwykle nie).
