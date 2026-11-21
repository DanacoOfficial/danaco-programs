---
name: pypdfium2
description: "pypdfium2 5.13 (silnik PDFium z Chrome 153) renderuje strony PDF do PNG i JPG około dwadzieścia razy szybciej niż Poppler, wyciąga tekst, obrazy, załączniki, spis treści i listę fontów, łączy dokumenty (arrange), układa strony po kilka na arkuszu (tile) i zamienia obrazy na PDF; jako biblioteka Pythona daje render w zadanym DPI i tekst strony w kilka milisekund. Używaj, gdy pada: strony PDF do obrazów, miniatury lub podgląd PDF, PDF do PNG pod OCR, szybki tekst z PDF w Pythonie, zakładki i fonty PDF, połącz PDF albo dwie strony na jednej kartce. Tekst z układem kolumn daje pdftotext, struktura i tabele docling, operacje na strukturze qpdf. PDFium w WebAssembly dla Bun i Node jest w katalogu pdfium-wasm programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0435
  program: pypdfium2
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "5.13.0 (PDFium 153.0.7999.0)"
---

# pypdfium2

PDFium to silnik PDF przeglądarki Chrome. Renderuje stronę A4 w 300 dpi w ok. 20 ms (Poppler
`pdftoppm` ok. 440 ms), więc przy setkach stron do OCR albo miniatur różnica to minuty. Polecenie
`pypdfium2` jest według autorów narzędziem testowym bez gwarancji stabilności — w skryptach używaj
biblioteki (`scripts/strony.py`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pypdfium2` w środowisku `dokumenty/python-dokumenty/srodowisko` |
| wersja | pypdfium2 5.13.0, PDFium 153.0.7999.0 (`pypdfium2 -v`) |
| interpreter dla biblioteki | `/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python` |
| szum na stderr | `Evaluating lazy import 'PIL.Image' ...` — informacyjny |

Kiedy co innego: tekst z zachowaniem kolumn i tabel — `pdftotext -layout`; struktura, nagłówki,
tabele — `docling`; łączenie, dzielenie, szyfrowanie, naprawa — `qpdf`; render do kontroli druku
zgodnej z RIP-em — `gs`, `pdftoppm`; skan bez warstwy tekstu — OCR (`ocrmypdf`, `tesseract`).

## Podpolecenia

| Polecenie | Działanie |
|---|---|
| `pdfinfo PLIK` | liczba stron, wersja, metadane, rozmiar i ramki każdej strony w pt |
| `extract-text PLIK` | tekst stron z nagłówkami `# Page N` |
| `render PLIK -o KATALOG` | strony do obrazów: `--scale` (DPI/72), `--format png`, `--pages 1-3`, `--grayscale`, `--crop`, `--linear`, `--processes N` |
| `toc PLIK` | zakładki z numerem strony |
| `fonts PLIK` | fonty z osadzeniem (`Emb`) i stronami |
| `extract-images PLIK -o KATALOG` | obrazy z PDF |
| `attachments PLIK list\|extract` | załączniki (np. XML faktury) |
| `arrange A.pdf B.pdf -o WYNIK` | łączenie, `--pages` dla każdego pliku |
| `tile PLIK -r R -c K --width W --height H -u mm -o WYNIK` | kilka stron na arkuszu |
| `imgtopdf OBRAZY -o WYNIK` | obrazy do PDF |

Dobór DPI: miniatura 72 (`--scale 1`); podgląd i OCR czystego tekstu 150–200 (`--scale 2.0833`);
drobny druk i kontrola 300 (`--scale 4.1667`). Powyżej 300 czas i pamięć rosną z kwadratem.

## Przepisy

### Informacje, tekst i zakładki

```bash przepis
printf -- '---\nlang: pl-PL\ntitle: Raport\n---\n# Wstęp\n\nZażółć gęślą jaźń. Kwota 1 200,00 zł.\n\n```{=typst}\n#pagebreak()\n```\n\n# Wyniki\n\nDruga strona.\n' > r.md
pandoc r.md -o r.pdf --pdf-engine=typst -V papersize=a4
pypdfium2 pdfinfo r.pdf 2>/dev/null | grep -E 'Page Count|Title'
pypdfium2 extract-text r.pdf 2>/dev/null | grep Kwota
pypdfium2 toc r.pdf 2>/dev/null
# oczekiwane: Page Count: 2
# oczekiwane: Title: Raport
# oczekiwane: Zażółć gęślą jaźń. Kwota 1 200,00 zł.
# oczekiwane: [*] Wyniki -> 2
```

### Render do PNG: katalog musi istnieć, format jawnie

```bash przepis
printf '# Strona\n\nTekst.\n' > a.md && pandoc a.md -o a.pdf --pdf-engine=typst -V papersize=a4
pypdfium2 render a.pdf -o brak 2>&1 | grep -o 'Output path is not an existing directory' || true
mkdir -p png && pypdfium2 render a.pdf -o png --scale 2.0833 --format png --linear 2>/dev/null
python3 -c "import struct; d=open('png/a_1.png','rb').read(); print('%dx%d' % struct.unpack('>II', d[16:24]))"
# oczekiwane: Output path is not an existing directory
# oczekiwane: 1241x1754
```

Bez `--format png` zapisuje JPG. Dla dokumentów powyżej 4 stron uruchamia równolegle tyle procesów,
ile rdzeni (32) — na współdzielonym serwerze zawsze `--linear` albo `--processes 4`.

### Biblioteka: PNG w zadanym DPI i oczyszczony tekst stron

```bash przepis
printf -- '---\nlang: pl-PL\n---\n# Umowa\n\nStrona pierwsza.\n\n```{=typst}\n#pagebreak()\n```\n\nStrona druga.\n' > u.md
pandoc u.md -o u.pdf --pdf-engine=typst -V papersize=a4
"$SKILL_DIR/scripts/strony.py" u.pdf wynik --dpi 150 2>/dev/null
cat wynik/strona-002.txt | head -1
# oczekiwane: 1	1241x1754	
# oczekiwane: Strona druga.
```

Liczba znaków 0 w trzeciej kolumnie oznacza stronę bez warstwy tekstu (skan) — wtedy OCR na
zapisanym PNG. Surowy tekst z PDFium ma końce `\r\n` i przeniesienia z łącznikiem U+2010
(`fa‐\r\nchowo`); skrypt je scala, co jednak skleja też prawdziwy łącznik na końcu wiersza
(`biało-\nczerwony`) — przy nazwach złożonych sprawdź wynik.

### Łączenie, dwie strony na arkuszu, fonty

```bash przepis
printf '# A\n\n```{=typst}\n#pagebreak()\n```\n\n# B\n' > d.md && pandoc d.md -o d.pdf --pdf-engine=typst -V papersize=a4
pypdfium2 arrange d.pdf d.pdf -o razem.pdf 2>/dev/null && pypdfium2 pdfinfo razem.pdf 2>/dev/null | head -1
pypdfium2 tile d.pdf -r 1 -c 2 --width 297 --height 210 -u mm -o a4poziomo.pdf 2>/dev/null
pypdfium2 pdfinfo a4poziomo.pdf 2>/dev/null | grep -m2 -E 'Page Count|Size'
pypdfium2 fonts d.pdf 2>/dev/null | grep -c '| yes '
# oczekiwane: Page Count: 4
# oczekiwane: Page Count: 1
# oczekiwane: Size: (841.8898, 595.2756)
# oczekiwane: 1
```

`tile` wymaga `--width` i `--height` arkusza. Do druku broszur i impozycji z marginesami użyj
`pdfimpose`.

### PDFium w WebAssembly dla Node i Bun

Danaco Code CLI czyta PDF pakietem @hyzyla/pdfium 3.0.0, czyli PDFium skompilowanym do WebAssembly (plik
`dist/pdfium.wasm`). Wariant nie zależy od systemu, więc jeden zestaw plików obsługuje pięć celów Code CLI:
linux-x64, linux-arm64, darwin-x64, darwin-arm64 i windows-x64. Pakiet leży w
`/danaco-nexus/danaco-programs/documents/pypdfium2/pdfium-wasm/node_modules/@hyzyla/pdfium` (suma SHA-512 w pliku
`INTEGRITY` obok). Pakiet ma moduł ESM, więc w Bun używaj `import` z pełną ścieżką do `dist/index.esm.js`.

```bash przepis
printf '#set page(width: 8cm, height: auto, margin: 6mm)\nZażółć gęślą jaźń 2026\n' > a.typ
typst compile --ignore-system-fonts a.typ a.pdf
cat > pdf.mjs <<'EOF'
import { readFileSync } from "node:fs";
import { PDFiumLibrary } from "/danaco-nexus/danaco-programs/documents/pypdfium2/pdfium-wasm/node_modules/@hyzyla/pdfium/dist/index.esm.js";
const biblioteka = await PDFiumLibrary.init();
const dokument = await biblioteka.loadDocument(readFileSync("a.pdf"));
console.log("stron", dokument.getPageCount(), dokument.getPage(0).getText().trim());
dokument.destroy();
biblioteka.destroy();
EOF
bun pdf.mjs
# oczekiwane: stron 1 Zażółć gęślą jaźń 2026
```

Zawsze wywołuj `destroy()` dokumentu i biblioteki, bo pamięć WebAssembly nie jest zwalniana samoczynnie. Wariant
Pythona (`pypdfium2`) renderuje i wyciąga tekst szybciej na tym serwerze; wariant WebAssembly służy do pracy w Bun
i do zgodności z plikiem wykonywalnym Code CLI.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValueError: Output path is not an existing directory` | `render` nie zakłada katalogu | `mkdir -p` przed wywołaniem |
| pliki `.jpg` zamiast `.png` | domyślny format zależny od strony | `--format png` |
| 32 procesy na serwerze | równoległy render dla ponad 4 stron | `--linear` albo `--processes 4` |
| `\r\n` i `‐` w tekście | surowe wyjście PDFium | `scripts/strony.py` albo własne scalenie |
| pusty tekst strony | skan | OCR na PNG |
| obraz różni się drobno od `pdftoppm` | inne wygładzanie krawędzi | do kontroli druku `gs` albo `pdftoppm` |
| zmiana wyjścia CLI po aktualizacji | CLI bez gwarancji stabilności | w skryptach biblioteka |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/strony.py` | gdy trzeba zapisać strony jako PNG w zadanym DPI i tekst każdej strony, np. przed OCR albo do indeksu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pypdfium2` · danaco-id-0435 · plik `SKILL.md`
