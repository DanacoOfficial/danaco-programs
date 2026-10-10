---
name: ps2pdf
description: "Zamienia PostScript (.ps) i EPS na PDF jednym poleceniem (skrypt Ghostscriptu 10.06): wybór jakości i rozmiaru przez -dPDFSETTINGS (/screen, /ebook, /printer, /prepress), przycięcie EPS do BoundingBox (-dEPSCrop), rozmiar papieru, wersja PDF i potok przez standardowe wejście. Używaj zawsze, gdy trzeba otworzyć, wysłać albo wydrukować plik PS lub EPS jako PDF, gdy stary system lub drukarka wirtualna oddaje PostScript, albo gdy logo EPS ma trafić do dokumentu jako PDF. Kompresję, CMYK i PDF/A istniejącego PDF robi gs, a łączenie PDF bez strat qpdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie ps2pdf (/usr/bin/ps2pdf, pakiet ghostscript); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0433
  program: ps2pdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "Ghostscript 10.06.0"
---

# ps2pdf — PostScript i EPS do PDF

`ps2pdf` to skrypt powłoki z pakietu Ghostscript, który wywołuje `ps2pdf14` → `ps2pdfwr` → `gs -sDEVICE=pdfwrite`.
Przyjmuje plik `.ps` albo `.eps` (lub `-` ze standardowego wejścia) i zapisuje PDF. Wszystkie opcje `-d…` i `-s…`
przekazuje do Ghostscriptu, więc zachowuje się jak `gs` z ustawionym urządzeniem i nazwą pliku.

## 1. Kiedy ps2pdf, a kiedy inny program

| Zadanie | Program |
|---|---|
| plik `.ps` albo `.eps` do PDF | `ps2pdf` |
| logo EPS jako PDF w wymiarze rysunku | `ps2pdf -dEPSCrop` |
| istniejący PDF: kompresja, CMYK, PDF/A, raster | `gs` |
| łączenie i dzielenie PDF bez strat | `qpdf` |
| HTML do PDF | `weasyprint` |
| EPS do SVG albo PNG do strony | `inkscape` albo `gs -sDEVICE=png16m` |

## 2. Wywołanie

```
ps2pdf [opcje Ghostscriptu] wejście.ps|- [wyjście.pdf|-]
```

| Opcja | Działanie |
|---|---|
| `-dPDFSETTINGS=/screen\|/ebook\|/printer\|/prepress` | jakość obrazów: około 72, 150, 300 ppi, `/prepress` bez obniżania |
| `-dEPSCrop` | strona PDF w wymiarze `%%BoundingBox` z EPS zamiast całej kartki |
| `-sPAPERSIZE=a4\|letter` | rozmiar papieru dla PostScriptu bez własnego rozmiaru |
| `-dCompatibilityLevel=1.7` | wersja PDF (domyślnie 1.4) |
| `-` jako wejście lub wyjście | standardowe wejście, standardowe wyjście |

Bez drugiego argumentu PDF trafia obok wejścia pod tą samą nazwą z `.pdf`.

## 3. Przepisy

### Przepis 1: PostScript do PDF z kontrolą tekstu

```bash przepis
printf '%%!PS\n/Helvetica findfont 24 scalefont setfont 72 720 moveto (Raport PS) show showpage\n' > raport.ps
ps2pdf -sPAPERSIZE=a4 raport.ps raport.pdf
pdfinfo raport.pdf | grep -E 'Page size|PDF version'
pdftotext raport.pdf -
# oczekiwane: 595 x 842 pts (A4)
# oczekiwane: PDF version:     1.4
# oczekiwane: Raport PS
```

### Przepis 2: EPS przycięty do rysunku

```bash przepis
cat > logo.eps <<'EPS'
%!PS-Adobe-3.0 EPSF-3.0
%%BoundingBox: 0 0 200 100
newpath 10 10 moveto 190 10 lineto 190 90 lineto 10 90 lineto closepath 0 0 1 setrgbcolor fill showpage
EPS
ps2pdf -dEPSCrop logo.eps logo.pdf
ps2pdf logo.eps logo-kartka.pdf
pdfinfo logo.pdf | grep 'Page size'
pdfinfo logo-kartka.pdf | grep 'Page size'
# oczekiwane: 200 x 100 pts
# oczekiwane: 595 x 842 pts (A4)
```

Bez `-dEPSCrop` rysunek ląduje w rogu całej kartki.

### Przepis 3: nowsza wersja PDF i jakość do druku

```bash przepis
printf '%%!PS\n/Helvetica findfont 18 scalefont setfont 72 720 moveto (Druk) show showpage\n' > d.ps
ps2pdf -dCompatibilityLevel=1.7 -dPDFSETTINGS=/prepress d.ps d.pdf
pdfinfo d.pdf | grep 'PDF version'
pdffonts d.pdf | awk 'NR==3 {print "osadzony=" $(NF-4)}'
# oczekiwane: PDF version:     1.7
# oczekiwane: osadzony=yes
```

`/prepress` osadza kroje i nie obniża rozdzielczości obrazów.

### Przepis 4: potok przez standardowe wejście i wyjście

```bash przepis
printf '%%!PS\n/Helvetica findfont 12 scalefont setfont 72 720 moveto (x) show showpage\n' | ps2pdf - - > potok.pdf
head -c 8 potok.pdf; echo
# oczekiwane: %PDF-1.4
```

## 4. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| EPS na środku pustej kartki | brak `-dEPSCrop` | dodaj `-dEPSCrop` |
| PDF 1.4 zamiast nowszego | domyślnie `ps2pdf14` | `-dCompatibilityLevel=1.7` |
| rozmyte zdjęcia | `/screen` obniża obrazy do około 72 ppi | `/ebook` do maila, `/prepress` do druku |
| polskie znaki jako puste prostokąty | PostScript używa kroju bez polskich glifów | popraw źródło (krój z polskimi znakami) albo eksportuj od razu do PDF |
| plik nadpisany obok wejścia | brak argumentu wyjścia | podawaj zawsze nazwę wyjścia |
| zły rozmiar strony | PostScript bez `setpagedevice` | `-sPAPERSIZE=a4` |

## 5. Kontrola wyniku

1. `pdfinfo wynik.pdf`: liczba stron, rozmiar strony, wersja PDF.
2. `pdffonts wynik.pdf`: kroje osadzone (`emb yes`).
3. `pdftotext wynik.pdf -`: tekst czytelny, polskie znaki poprawne.
4. Podgląd: `gs -q -sDEVICE=png16m -r100 -dTextAlphaBits=4 -o podglad.png wynik.pdf`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ps2pdf` · danaco-id-0433 · plik `SKILL.md`
