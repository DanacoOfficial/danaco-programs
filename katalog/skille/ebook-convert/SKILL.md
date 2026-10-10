---
name: ebook-convert
description: "Konwertuje e-booki i dokumenty między formatami (Calibre 9.2 ebook-convert): HTML, DOCX, EPUB, AZW3 (Kindle), MOBI, FB2, PDF, TXT, z metadanymi, okładką i spisem treści; format wyniku wynika z rozszerzenia. Używaj zawsze, gdy trzeba zrobić e-book z dokumentu klienta, przerobić EPUB na Kindle (AZW3), odzyskać stary plik MOBI lub FB2 jako EPUB, zrobić roboczy PDF albo DOCX z e-booka dla redaktora, także gdy użytkownik nie wymienia Calibre. Sam zapis metadanych to ebook-meta, walidacja przed sklepem to epubcheck, EPUB do sprzedaży z Markdown najlepiej buduje pandoc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0397
  program: ebook-convert
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "9.2.1"
---

# ebook-convert

Konwerter Calibre. Najważniejsza decyzja to wersja EPUB: domyślnie powstaje EPUB 2, który odrzuca
elementy HTML5 (`header`, `section`) — przy źródle HTML5 zawsze `--epub-version 3`. Każdy EPUB po
konwersji przepuść przez `epubcheck`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ebook-convert WEJŚCIE WYJŚCIE [opcje]` → `/usr/bin/ebook-convert` przez nakładkę w `/danaco-nexus/danaco-programs/bin` |
| wersja | `ebook-convert (calibre 9.2.1)` |
| komunikaty | po polsku (np. `Plik wyjściowy zapisany do …`) |
| czas | HTML → EPUB 3–6 s, EPUB → AZW3 2,7 s, EPUB → PDF 6,4 s (bez ekranu) |

## Przepisy

### HTML do EPUB 3 z metadanymi i kontrolą

```bash przepis
# opcja-spoza-pomocy: --epub-version — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --title — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --authors — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --language — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --no-default-epub-cover — ebook-convert we.html wy.epub --help
cat > k.html <<'EOF'
<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><title>Poradnik</title></head>
<body><h1>Rozdział pierwszy</h1><p>Zażółć gęślą jaźń.</p><h1>Rozdział drugi</h1><p>Tekst.</p></body></html>
EOF
ebook-convert k.html k.epub --epub-version 3 --title Poradnik --authors 'Jan Kowalski' --language pl --no-default-epub-cover >/dev/null 2>&1
epubcheck k.epub 2>&1 | grep Messages
ebook-meta k.epub | grep -E 'Title|Languages'
# limit: 300
# oczekiwane: Messages: 0 fatals / 0 errors / 0 warnings / 0 infos
# oczekiwane: Poradnik
# oczekiwane: pol
```

Bez `--cover` i bez `--no-default-epub-cover` Calibre generuje okładkę zastępczą z tytułem — w
produkcie nigdy jej nie zostawiaj. `--language pl` zapisuje się w OPF jako `pol`.

### Źródło HTML5 i domyślny EPUB 2: błędy RSC-005

```bash przepis
# opcja-spoza-pomocy: --epub-version — ebook-convert we.html wy.epub --help
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><header><h1>Rozdział</h1></header><section><p>Tekst.</p></section></body></html>\n' > h5.html
ebook-convert h5.html e2.epub >/dev/null 2>&1
ebook-convert h5.html e3.epub --epub-version 3 >/dev/null 2>&1
epubcheck e2.epub 2>&1 | grep -m1 -o 'element "header" not allowed anywhere' || true
epubcheck e3.epub 2>&1 | grep Messages
# limit: 300
# oczekiwane: element "header" not allowed anywhere
# oczekiwane: 0 errors
```

### EPUB na Kindle (AZW3) i roboczy PDF

```bash przepis
# opcja-spoza-pomocy: --epub-version — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --no-default-epub-cover — ebook-convert we.html wy.epub --help
printf '<html lang="pl"><head><meta charset="utf-8"><title>K</title></head><body><h1>Jeden</h1><p>Tekst.</p></body></html>\n' > k.html
ebook-convert k.html k.epub --epub-version 3 --no-default-epub-cover >/dev/null 2>&1
ebook-convert k.epub k.azw3 >/dev/null 2>&1
ebook-convert k.epub k.pdf >/dev/null 2>&1
ebook-meta k.azw3 | grep -c 'Book Producer'
head -c 5 k.pdf
# limit: 300
# oczekiwane: 1
# oczekiwane: %PDF-
```

AZW3 jest kilka razy większy od EPUB (Kindle trzyma dwie wersje formatu) — to normalne. PDF
z Calibre to podgląd z przepływem tekstu, nie skład do druku (do druku `typst`, `weasyprint`,
`tectonic`).

### DOCX klienta do EPUB i zły format wyjścia

```bash przepis
# opcja-spoza-pomocy: --epub-version — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --language — ebook-convert we.html wy.epub --help; # opcja-spoza-pomocy: --no-default-epub-cover — ebook-convert we.html wy.epub --help
python-biuro -c "
from docx import Document
d = Document(); d.add_heading('Rozdział 1', 1); d.add_paragraph('Treść po polsku: żółw.'); d.save('r.docx')"
ebook-convert r.docx r.epub --epub-version 3 --language pl --no-default-epub-cover >/dev/null 2>&1
epubcheck r.epub 2>&1 | grep Messages
ebook-convert r.docx r.xyz 2>&1 | tail -1 || true
# limit: 300
# oczekiwane: 0 errors
# oczekiwane: No plugin to handle output format: xyz
```

## Opcje warte znajomości

| Opcja | Działanie |
|---|---|
| `--epub-version 3` | EPUB 3 zamiast domyślnego 2 |
| `--title`, `--authors 'A & B'`, `--language pl`, `--isbn`, `--publisher` | metadane przy konwersji |
| `--cover plik.jpg` / `--no-default-epub-cover` | własna okładka / bez okładki zastępczej |
| `--level1-toc '//h:h1'` | spis treści z nagłówków h1 (gdy przypisy trafiają do spisu) |
| `--dont-split-on-page-breaks` | bez dzielenia na pliki `*_split_*` |

Pełna lista: `ebook-convert WEJŚCIE.html WYJŚCIE.epub --help` (opcje zależą od pary formatów).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `RSC-005 … "header" not allowed` | EPUB 2 ze źródła HTML5 | `--epub-version 3` |
| `NAV-011 … reading order` | przypisy w spisie treści | `--level1-toc '//h:h1'` albo pandoc |
| okładka z samym tytułem | okładka zastępcza | `--cover` albo `--no-default-epub-cover` |
| `No plugin to handle output format` | literówka w rozszerzeniu | popraw rozszerzenie |
| `Document has no ToC, MOBI will have no NCX index` | brak nagłówków w źródle | popraw nagłówki w źródle |
| polskie znaki jako krzaki | HTML bez `<meta charset="utf-8">` | deklaracja kodowania |

Kiedy co innego: EPUB do sprzedaży z Markdown lub DOCX z pełną dostępnością — `pandoc` (`--toc`,
`--epub-cover-image`, metadane `accessibilitySummary`); zmiana samych metadanych — `ebook-meta`;
walidacja — `epubcheck`; dostępność — `ace`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ebook-convert` · danaco-id-0397 · plik `SKILL.md`
