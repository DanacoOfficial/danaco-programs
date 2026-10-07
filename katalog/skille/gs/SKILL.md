---
name: gs
description: "Ghostscript 10.06 (`gs`, `ps2pdf`) – przetwarzanie całych stron PDF/PostScript: zmniejszanie PDF z kontrolą jakości zdjęć, konwersja RGB→CMYK z profilem ICC (ISO Coated v2, PSO Uncoated – są na serwerze) i czysto czarnym tekstem, pokrycie farbą (inkcov), PDF/A-2b do archiwum, skala szarości, rasteryzacja do PNG/JPEG/TIFF z wygładzaniem, scalanie, wycinanie stron, ratowanie uszkodzonych plików. Sięgaj po ten skill przy „zmniejsz PDF do maila”, „przygotuj PDF do drukarni (CMYK)”, „PDF/A do archiwum”, „podgląd stron jako obrazy”, „połącz/wytnij strony”, „PDF się nie otwiera”. Ekstrakcja tekstu – pdftotext/mutool; bezstratne scalanie i szyfrowanie – qpdf; boxy i spady – pdfcpu."
---

# gs (Ghostscript) — przetwarzanie stron PDF i PostScript

## 1. Co robi i czym różni się od reszty narzędzi PDF

Ghostscript **interpretuje** każdą stronę i **zapisuje ją od nowa** (urządzenie `pdfwrite`) albo
rasteryzuje (urządzenia `png16m`, `jpeg`, `tiff…`). Z tego wynika wszystko inne:

- może zmienić to, czego narzędzia strukturalne nie ruszają: rozdzielczość i kompresję zdjęć,
  przestrzeń barw, czcionki, wersję PDF, zgodność z PDF/A;
- **zawsze przepisuje plik**: zmienia `Producer`, może zgubić zakładki, linki, formularze, warstwy,
  podpisy cyfrowe (podpis po `gs` jest zawsze nieważny);
- przy konwersji kolorów i zmianie rozdzielczości **ponownie koduje JPEG-i** (strata jakości).

| Zadanie | Narzędzie |
|---|---|
| zmniejszyć zdjęcia, CMYK, PDF/A, szarość, raster | **gs** |
| scalić, podzielić, obrócić, zaszyfrować bez zmiany treści | `qpdf` (bezstratnie), `pdfcpu` |
| spady, TrimBox/BleedBox, impozycja | `pdfcpu`, `pdfimpose` |
| szybki podgląd strony, wyciągnięcie fontów i obrazów | `mutool` |
| sprawdzenie PDF/A, PDF/UA | `verapdf` |
| tekst z PDF | `pdftotext`, `mutool`, `docling` |

## 2. Uruchamianie

- `gs` → `/usr/bin/gs` (GPL Ghostscript 10.06.0, pakiet systemowy), `ps2pdf` (skrypt na `gs`).
- **Żadne zmienne nie są potrzebne.** Sprawdzone 01.10.2026: `env -i PATH=/usr/bin:/bin gs …` działa,
  kod 0. Wcześniejsza informacja o obowiązkowym `GS_LIB` jest nieaktualna.
- Tryb `-dSAFER` jest domyślny: Ghostscript nie czyta plików spoza wejścia. Plik profilu ICC lub
  definicji PDF/A trzeba zezwolić: `--permit-file-read=/usr/share/color/icc/*` (z gwiazdką albo pełna
  ścieżka pliku; sam katalog z ukośnikiem na końcu nie wystarczył – sprawdzone).
- Profile ICC na serwerze (sprawdzone 01.10.2026), katalog `/usr/share/color/icc/`:

| Plik | Do czego |
|---|---|
| `ISOcoated_v2_300_bas.ICC` | offset, papier powlekany, limit farby 300% (FOGRA39) – bezpieczny wybór domyślny |
| `ISOcoated_v2_bas.ICC` | offset powlekany, limit 330% |
| `PSO_Coated_NPscreen_ISO12647_bas.ICC`, `PSO_Coated_300_NPscreen_ISO12647_bas.ICC` | nowszy standard powlekany (FOGRA43) |
| `PSO_Uncoated_ISO12647_bas.ICC` | papier niepowlekany (offsetowy, ulotki ekonomiczne) |
| `ISOnewspaper_v4_26_bas.ICC` | gazeta |
| `ghostscript/srgb.icc`, `sRGB.icc` | sRGB dla PDF/A i ekranu |

  Profil podany przez drukarnię ma pierwszeństwo – zapytaj o niego przed konwersją.

## 3. Wiedza: rozmiar a jakość zdjęć

Rozmiar PDF to prawie zawsze zdjęcia. O jakości decydują dwie liczby: **efektywna rozdzielczość
zdjęcia na stronie** (ppi, `pdfimages -list` kolumny `x-ppi y-ppi`) i **jakość JPEG**.

| Przeznaczenie | Docelowe ppi | Ustawienie |
|---|---|---|
| podgląd w mailu, telefon | 100–150 | `/ebook` albo własne 150 |
| oferta, katalog do czytania na ekranie i wydruku biurowego | 200 | własne 200 ppi, `JPEGQ=85` |
| druk biurowy | 300 | `/printer` |
| drukarnia | 300 (min. 240 przy rastrze 150 lpi) | `/prepress` lub bez zmian |

Pomiar 01.10.2026: katalog 3 strony z trzema zdjęciami 1920 px (271–452 ppi), **2,74 MB**. Strona 2
porównana z oryginałem po rasteryzacji 150 dpi (SSIM z `magick compare -metric SSIM`, które w
ImageMagick 7.1.2 wypisuje **1−SSIM**):

| Wariant | Rozmiar | ppi | SSIM | Czas |
|---|---|---|---|---|
| `/screen` | 125 KB | 72 | 0,88 | 1,3 s |
| `/ebook` | 410 KB | 150 | 0,89 | 1,4 s |
| własne 200 ppi, JPEG q85 | 547 KB | 200 | 0,97 | ok. 1 s |
| `/printer` | 2,22 MB | 271–300 | 1,00 | 0,3 s |
| `/prepress` | 2,47 MB | bez zmian | – | 0,2 s |
| bez `-dPDFSETTINGS` | 2,74 MB | bez zmian | – | 0,2 s |

Wniosek: `/ebook` daje 6,7× mniejszy plik, ale jakość spada mocniej niż wynikałoby z samej
rozdzielczości (niska jakość JPEG profilu). Gdy plik ma być mały **i** porządny – ustawienia własne
(przepis 2): 5× mniej przy SSIM 0,97. `/printer` i `/prepress` prawie nie zmniejszają, gdy zdjęcia
mają ≤300 ppi. Na dokumencie bez zdjęć gs nic nie zyska – sprawdź najpierw `pdfimages -list`.

## 4. Wiedza: CMYK do druku

- Ekran to RGB, offset to CMYK. Konwersję robi **profil ICC drukarni** – od niego zależy rozkład farb.
  Sprawdzone 01.10.2026 dla prawie czarnego RGB(5,5,5) i granatu RGB(0,40,120):

| Profil | Czerń C/M/Y/K, suma | Granat C/M/Y/K |
|---|---|---|
| bez profilu (wbudowany) | 72/67/67/87 = 293% | 100/94/23/13 |
| ISOcoated_v2_300 | 76/67/59/91 = 293% | 100/89/10/5 |
| PSO_Uncoated_ISO12647 | 77/59/55/95 = 286% | 100/100/3/12 |

- **Suma farb (TAC)** ma nie przekraczać limitu drukarni (zwykle 300–330% na powlekanym, 260–300%
  na niepowlekanym). Zdjęcia i ciemne tła sprawdzaj po konwersji (przepis 6).
- **Czarny tekst ze źródła RGB staje się czernią czterofarbową** (C=M=Y=K). Drobny tekst z czterech
  farb rozmazuje się przy niedokładnym pasowaniu. `-dBlackText` wymusza 100% K: sprawdzone `inkcov`
  strony tekstowej – bez opcji `0.00228 0.00228 0.00228 0.00228`, z opcją `0.00000 0.00000 0.00000
  0.00228`. Analogicznie `-dBlackVector` dla linii i kształtów.
- PDF/X (formalny standard wymiany z drukarnią) wymaga OutputIntent i metadanych. `-dPDFX` bez
  przygotowanego `PDFX_def.ps` daje plik „prawie PDF/X”. Gdy drukarnia wymaga PDF/X-1a/X-4 i ma
  preflight – wyślij próbkę na ich preflight; zgodności PDF/X nie sprawdzisz tu `verapdf`
  (obsługuje PDF/A i PDF/UA).

## 5. Przepisy

Wzorzec: `gs -q -dNOPAUSE -dBATCH -sDEVICE=… [opcje] -o wyjście wejście` (`-o` zawiera już NOPAUSE
i BATCH). Zawsze sprawdzaj **kod wyjścia** – przy błędzie gs bywa, że zostawia częściowy plik.

### Przepis 1. Szybkie zmniejszenie do maila
```bash
pdfimages -list we.pdf | head          # czy są zdjęcia i ile mają ppi
gs -q -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -o wy.pdf we.pdf
```

### Przepis 2. Mniejszy plik z kontrolowaną jakością (polecany)
```bash
gs -q -sDEVICE=pdfwrite -o wy.pdf \
  -dDownsampleColorImages=true -dColorImageResolution=200 -dColorImageDownsampleType=/Bicubic \
  -dColorImageDownsampleThreshold=1.0 -dAutoFilterColorImages=false -dColorImageFilter=/DCTEncode \
  -dJPEGQ=85 \
  -dDownsampleGrayImages=true -dGrayImageResolution=200 -dGrayImageDownsampleThreshold=1.0 \
  we.pdf
```
Sprawdzone: 2,74 MB → 547 KB, ppi 200, SSIM 0,97. `Threshold=1.0` zmniejsza każde zdjęcie powyżej
200 ppi (domyślnie 1,5 – zdjęcia do 300 ppi zostałyby nietknięte). Skany czarno-białe:
`-dMonoImageResolution=300 -dMonoImageDownsampleType=/Subsample`.

### Przepis 3. CMYK pod drukarnię z profilem i czystą czernią tekstu
```bash
gs -q -sDEVICE=pdfwrite -o druk-cmyk.pdf \
  -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK \
  -sOutputICCProfile=/usr/share/color/icc/ISOcoated_v2_300_bas.ICC \
  "--permit-file-read=/usr/share/color/icc/*" -dBlackText -dBlackVector \
  we.pdf
pdfimages -list druk-cmyk.pdf          # kolumna color: cmyk
```
Sprawdzone 01.10.2026: 1,6 s, zdjęcia `cmyk`, tekst 100% K. Przed konwersją sprawdź, czy dokument
ma spady i TrimBox (`pdfcpu boxes list`, `mutool pages`) – gs ich nie doda.

### Przepis 4. PDF/A-2b do archiwum
```bash
sed -e 's#(srgb.icc)#(/usr/share/color/icc/ghostscript/srgb.icc)#' \
    -e 's#/Title (Title)#/Title (Umowa 12-2026)#' \
    /usr/share/ghostscript/10.06.0/lib/PDFA_def.ps > PDFA_def_pl.ps
gs -q -dPDFA=2 -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=RGB -sDEVICE=pdfwrite \
   "--permit-file-read=/usr/share/color/icc/*" -o umowa-pdfa.pdf PDFA_def_pl.ps umowa.pdf
verapdf -f 2b umowa-pdfa.pdf | grep -o 'isCompliant="[a-z]*"'
```
Sprawdzone 01.10.2026: plik źródłowy z typst `isCompliant="false"`, po konwersji `isCompliant="true"`,
`failedRules="0"`. **Pułapka:** gdy gs nie może przeczytać profilu, wypisuje `Failed to open the
supplied ICCProfile… PDF/A processing aborted, output may not be a PDF/A file.`, ale kończy się
**kodem 0** i zapisuje plik. Dlatego zawsze `verapdf` po konwersji. Konwersja przekodowała JPEG-i
(994 KB → 510 KB zdjęcia) – przy dokumentach ze zdjęciami dodaj `-dJPEGQ=95`. PDF ze źródeł, które
same umieją PDF/A (`typst --pdf-standard a-2b`, LibreOffice), lepiej tworzyć od razu jako PDF/A.

### Przepis 5. Podgląd stron jako obrazy (z wygładzaniem)
```bash
gs -q -sDEVICE=png16m -r150 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -o strona_%02d.png we.pdf
gs -q -sDEVICE=png16m -r50 -dFirstPage=1 -dLastPage=1 -dTextAlphaBits=4 -o miniatura.png we.pdf
gs -q -sDEVICE=jpeg -r300 -dJPEGQ=90 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -o podglad_%02d.jpg we.pdf
```
**Bez `-dTextAlphaBits=4` tekst jest poszarpany**: sprawdzone 01.10.2026 – wycinek tekstu przy
100 dpi miał 2 odcienie szarości, z wygładzaniem 16. Do OCR i druku stron jako obrazów używaj
`pnggray`/`tiffgray` 300 dpi. A4 przy 150 dpi = 1240×1754 px, przy 300 dpi = 2480×3508 px.

### Przepis 6. Kontrola farby po konwersji
```bash
gs -q -o - -sDEVICE=inkcov druk-cmyk.pdf
#  0.77196  0.77196  0.77196  0.76841 CMYK OK      ← udział C M Y K na stronie (1.0 = 100% pola)
```
`inkcov` mierzy średnie pokrycie strony (koszt farby, puste strony = same zera, tekst nie
czysto czarny = niezerowe C/M/Y). Maksymalny TAC sprawdzisz na raster CMYK:
```bash
pdfimages -tiff druk-cmyk.pdf obr        # obrazy CMYK z PDF
magick obr-000.tif -crop 10x10+X+Y -format '%[pixel:p{0,0}]\n' info:   # cmyk(…) w skali 0–255
```

### Przepis 7. Skala szarości (druk biurowy, faks, archiwum)
```bash
gs -q -sDEVICE=pdfwrite -sColorConversionStrategy=Gray -dProcessColorModel=/DeviceGray -o szary.pdf we.pdf
```

### Przepis 8. Scalanie, zakres stron, wersja PDF
```bash
gs -q -sDEVICE=pdfwrite -o razem.pdf a.pdf b.pdf c.pdf                 # kolejność = kolejność plików
gs -q -sDEVICE=pdfwrite -dFirstPage=2 -dLastPage=5 -o str2-5.pdf we.pdf
gs -q -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -o pdf14.pdf we.pdf  # stare RIP-y; spłaszcza przezroczystości
ps2pdf -sPAPERSIZE=a4 plik.ps plik.pdf                                 # PostScript/EPS → PDF
```
Scalanie i cięcie przez gs przepisuje treść (ostrzeżenie `Outline has invalid link that was
discarded`, utrata zakładek). Gdy treść ma zostać nietknięta – `qpdf --empty --pages a.pdf b.pdf --
razem.pdf`.

### Przepis 9. Ratowanie uszkodzonego PDF
Kolejność: `qpdf --check` → `qpdf we.pdf naprawiony.pdf` (odbudowa xref) → `mutool clean -gggz` →
dopiero gs:
```bash
gs -q -sDEVICE=pdfwrite -dPDFSTOPONERROR=false -o naprawiony.pdf uszkodzony.pdf; echo $?
```
gs odbuduje strony z uszkodzoną strukturą, ale nie odzyska danych obciętych w środku strumienia
(`Unrecoverable error`, kod 1). Porównaj liczbę stron przed i po (`pdfinfo`).

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po kompresji prawie tej samej wielkości | brak zdjęć albo zdjęcia ≤ progu (`Threshold` 1,5) | `pdfimages -list`; przepis 2 z `Threshold=1.0` |
| zdjęcia rozmyte, „brudne” krawędzie | `/screen` lub `/ebook` | przepis 2 (200 ppi, q85) |
| `Failed to open the supplied ICCProfile` | `-dSAFER` blokuje odczyt | `--permit-file-read=/usr/share/color/icc/*` |
| PDF/A „gotowy”, verapdf odrzuca | konwersja przerwana mimo kodu 0 | czytaj komunikaty gs, sprawdzaj `verapdf` |
| drukarnia zgłasza czerń 4-farbową w tekście | RGB → CMYK bez `-dBlackText` | przepis 3 |
| drukarnia zgłasza przekroczony TAC | profil bez limitu, ciemne zdjęcia | profil `…_300_…` drukarni, przepis 6 |
| poszarpany tekst w podglądach | brak wygładzania | `-dTextAlphaBits=4 -dGraphicsAlphaBits=4` |
| zniknęły zakładki, linki, pola formularza | pdfwrite przepisuje dokument | operacje strukturalne przez `qpdf`/`pdfcpu` |
| podpis cyfrowy nieważny | każda zmiana gs unieważnia podpis | podpisuj po wszystkich konwersjach (`pyhanko`) |
| czcionka podmieniona w podglądzie | font nieosadzony w źródle | `pdffonts we.pdf` (kolumna `emb`), popraw źródło |

## 7. Kontrola wyniku

- Kod wyjścia 0 **i** komunikaty bez `Error`/`aborted`.
- `pdfinfo` – liczba stron i rozmiar papieru jak w źródle.
- `pdfimages -list` – ppi i przestrzeń barw zdjęć zgodne z celem.
- `pdffonts` – wszystkie kroje `emb yes` (warunek druku i PDF/A).
- `verapdf -f 2b` dla PDF/A; `gs -sDEVICE=inkcov` dla CMYK.
- Podgląd strony (przepis 5) obejrzany – zwłaszcza po CMYK i kompresji.

## 8. Łańcuchy

- `typst`/`pandoc`/`weasyprint` → PDF → przepis 2 (wersja do maila) i przepis 3 (wersja do drukarni).
- Skan → `ocrmypdf` (sam robi PDF/A i kompresję przez gs) → `verapdf`.
- `pdfcpu boxes add` (spady) → przepis 3 (CMYK) → `pdfcpu validate` → wysyłka.
- Podglądy stron (przepis 5) → `oxipng`/`magick` → strona WWW.

## 9. Licencja

GPL Ghostscript – AGPL-3.0. Użycie jako narzędzia przetwarzającego pliki na serwerze nie nakłada
obowiązków na dokumenty klientów; wbudowanie Ghostscriptu w rozpowszechniany produkt wymaga AGPL
albo licencji komercyjnej Artifex.
