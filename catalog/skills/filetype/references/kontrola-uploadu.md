---
skill: filetype
danaco-id: danaco-id-0134
program: filetype
plik: references/kontrola-uploadu.md
temat: "Kontrola uploadu: granice sygnatury, poliglota, ponowne kodowanie"
---

# Kontrola pliku przyjmowanego od klienta

Kiedy czytać ten plik: gdy `filetype` ma filtrować upload lub załącznik (formularz, e-mail, import), albo gdy trzeba wiedzieć, czego sama sygnatura nie wykryje.

## Granice sygnatury (sprawdzone 02.10.2026, `filetype` 1.2.0 i systemowe `file --mime-type`)

| Plik | filetype | file |
|---|---|---|
| docx przemianowany na `zmieniony.pdf` | docx | docx |
| EPUB | epub (`application/epub+zip`) | — |
| CSV, SVG, pusty plik | brak rozpoznania, kod 0 | text/plain, image/svg+xml, octet-stream |
| WebP z doklejonym ZIP (`cat obraz.webp a.zip > p.webp`) | webp | webp — a `unzip -l` widzi archiwum |
| tekst zaczynający się od `%PDF-1.4` | pdf | — |

Wnioski: sygnatura mówi, jaki to prawdopodobnie format, nie czy plik jest poprawny ani bezpieczny.
Doklejone archiwum (poliglota) przechodzi sam test sygnatury. 20 wywołań CLI trwa 0,36 s (start
Pythona), więc w pętli po tysiącach plików używaj biblioteki (`filetype.guess`), nie CLI.

## Przepis: kontrola uploadu

1. Rozmiar w granicy (np. do 20 MB) — przed czytaniem czegokolwiek.
2. `filetype.guess` musi dać typ z białej listy (`image/jpeg`, `image/png`, `application/pdf`, …);
   rozszerzenie z nazwy ignoruj i nadaj własne z wyniku.
3. Pełne sparsowanie właściwym narzędziem: PDF — `qpdf --check` albo `pypdfium2.PdfDocument`; obraz —
   otwarcie i ponowne zakodowanie (`magick in -strip out.png`), co usuwa doklejone dane i metadane.
4. Dalej przekazuj wyłącznie ponownie zakodowaną kopię.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `filetype` · danaco-id-0134 · plik `references/kontrola-uploadu.md`
