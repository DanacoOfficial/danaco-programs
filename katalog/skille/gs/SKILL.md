---
name: gs
description: "Ghostscript 10.06 przetwarza całe strony PDF i PostScript: zmniejsza PDF z kontrolą rozdzielczości i jakości zdjęć, konwertuje RGB do CMYK z profilem ICC drukarni i czystą czernią tekstu, mierzy pokrycie farbą (inkcov), robi PDF/A-2b do archiwum, skalę szarości, rasteryzuje strony do PNG, JPEG i TIFF, wycina zakresy stron i ratuje uszkodzone pliki. Używaj zawsze, gdy pada: zmniejsz PDF do maila, przygotuj PDF do drukarni w CMYK, PDF/A do archiwum lub urzędu, podgląd stron jako obrazy, ile farby zużyje strona, PDF się nie otwiera. Bezstratne łączenie i hasła robi qpdf, spady i stemple pdfcpu, tekst z PDF pdftotext, a PostScript do PDF jednym poleceniem ps2pdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gs (/usr/bin/gs, pakiet systemowy); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0403
  program: gs
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "10.06.0"
---

# gs — Ghostscript: strony PDF i PostScript od nowa

Ghostscript **interpretuje każdą stronę i zapisuje ją od nowa** (urządzenie `pdfwrite`) albo rasteryzuje ją
(`png16m`, `jpeg`, `tiff…`). Dlatego potrafi zmienić to, czego narzędzia strukturalne nie ruszają (rozdzielczość
i kompresję zdjęć, przestrzeń barw, wersję PDF, zgodność z PDF/A), ale zawsze przepisuje plik: gubi zakładki,
część linków i pól formularzy, unieważnia podpis cyfrowy i ponownie koduje JPEG-i.

## 1. Kiedy gs, a kiedy inny program

| Zadanie | Program |
|---|---|
| mniejszy PDF ze zdjęciami, CMYK, PDF/A, szarość, raster stron | `gs` |
| łączenie, dzielenie, obrót, hasło bez zmiany treści | `qpdf` (bezstratnie) |
| spady, TrimBox, stemple, formularze | `pdfcpu` |
| impozycja (broszura, n-up) | `pdfimpose` |
| szybki podgląd strony, wyciąganie fontów i obrazów | `mutool` |
| walidacja PDF/A i PDF/UA | `verapdf` |
| tekst z PDF | `pdftotext` |
| PostScript lub EPS do PDF jednym poleceniem | `ps2pdf` |
| preflight pliku dla drukarni | `danaco-preflight` |

## 2. Uruchamianie i pliki na serwerze

- `gs` → `/usr/bin/gs`, Ghostscript 10.06.0. Zmienne środowiskowe nie są potrzebne (`GS_LIB` nie jest wymagane).
- Wzorzec: `gs -q -sDEVICE=… [opcje] -o wyjście wejście`; `-o` włącza `-dBATCH -dNOPAUSE`.
- `-dSAFER` jest domyślny: gs nie czyta plików spoza wejścia. Profil ICC trzeba zezwolić:
  `"--permit-file-read=/usr/share/color/icc/*"` (z gwiazdką; sam katalog nie wystarcza).
- Profile CMYK w `/usr/share/color/icc/`: `ISOcoated_v2_300_bas.ICC` (offset powlekany, FOGRA39, limit 300%,
  bezpieczny domyślny), `ISOcoated_v2_bas.ICC` (330%), `PSO_Coated_300_NPscreen_ISO12647_bas.ICC` (FOGRA43),
  `PSO_Uncoated_ISO12647_bas.ICC` (niepowlekany), `ISOnewspaper_v4_26_bas.ICC` (gazeta).
  sRGB dla PDF/A: `/usr/share/color/icc/ghostscript/srgb.icc`. Profil podany przez drukarnię ma pierwszeństwo.
- Definicja PDF/A: `/usr/share/ghostscript/10.06.0/lib/PDFA_def.ps` (kopiuj i podmieniaj ścieżkę profilu).

## 3. Rozmiar a jakość zdjęć

Rozmiar PDF to prawie zawsze zdjęcia. Sprawdź je przed kompresją: `pdfimages -list plik.pdf` (kolumny `x-ppi`,
`y-ppi`, `color`). Na dokumencie bez zdjęć gs niczego nie zyska.

| Przeznaczenie | Docelowe ppi | Ustawienie |
|---|---|---|
| mail, telefon | 150 | przepis 2 (własne 150 ppi, JPEG q85) albo `-dPDFSETTINGS=/ebook` |
| oferta czytana na ekranie i drukowana w biurze | 200 | przepis 2 z `ColorImageResolution=200` |
| druk biurowy | 300 | `-dPDFSETTINGS=/printer` |
| drukarnia | bez zmian | `/prepress` albo bez `PDFSETTINGS` |

`/ebook` obniża zdjęcia do około 150 ppi, ale przy niskiej jakości JPEG; ustawienia własne dają porównywalny
rozmiar przy wyraźnie lepszym obrazie (pomiar z 01.10.2026: 2,74 MB → 547 KB przy 200 ppi i SSIM 0,97, a `/ebook`
410 KB przy SSIM 0,89). `ColorImageDownsampleThreshold=1.0` zmniejsza każde zdjęcie powyżej celu; domyślny próg
1,5 zostawia zdjęcia do 1,5 × cel nietknięte.

## 4. CMYK do druku

- Konwersję RGB → CMYK robi profil ICC drukarni; od niego zależy rozkład farb i suma farb (TAC). Limit sumy
  (zwykle 300–330% na powlekanym, 260–300% na niepowlekanym) podaje drukarnia.
- Czarny tekst z RGB staje się czernią czterofarbową. `-dBlackText` i `-dBlackVector` wymuszają 100% K dla tekstu
  i grafiki wektorowej (linie tabel); sprawdzone `inkcov`: z obiema opcjami C=M=Y=0 na stronie tekstowej (przepis 3).
- Samo `-dPDFX` nie daje zgodnego PDF/X — potrzebny `PDFX_def.ps` z profilem wyjściowym. `verapdf` nie sprawdza
  PDF/X; zgodność PDF/X potwierdza preflight drukarni.
- gs nie dodaje spadów ani TrimBox; sprawdź je przed konwersją (`pdfcpu boxes list`).

## 5. Przepisy

Przepisy tworzą dane same (typst, ImageMagick `convert`) i działają w pustym katalogu.

### Przepis 1: wersja

```bash przepis
# opcja-spoza-pomocy: --version — dokumentacja Ghostscript, Use.htm
gs --version
# oczekiwane: 10.06
```

### Przepis 2: mniejszy PDF z kontrolowaną jakością zdjęć

```bash przepis
convert -size 1800x1200 gradient:navy-orange zdjecie.jpg
printf '#set text(lang: "pl")\n= Katalog\nZażółć gęślą jaźń.\n#image("zdjecie.jpg", width: 100%%)\n' > k.typ
typst compile k.typ katalog.pdf
gs -q -sDEVICE=pdfwrite -o maly.pdf \
  -dDownsampleColorImages=true -dColorImageResolution=150 -dColorImageDownsampleType=/Bicubic \
  -dColorImageDownsampleThreshold=1.0 -dAutoFilterColorImages=false -dColorImageFilter=/DCTEncode \
  -dJPEGQ=85 katalog.pdf
pdfimages -list maly.pdf | awk 'NR==3 {print "ppi=" $13}'
# oczekiwane: ppi=150
```

Zdjęcie 286 ppi spadło do 150 ppi. Do druku biurowego ustaw 200–300 i sprawdź podgląd (przepis 5).

### Przepis 3: CMYK z profilem drukarni i czystą czernią tekstu

```bash przepis
# opcja-spoza-pomocy: --permit-file-read — dokumentacja Ghostscript, Use.htm (SAFER)
printf '#set text(lang: "pl")\n= Oferta\nCzarny tekst do druku offsetowego.\n#table(columns: 2, [A], [B])\n' > o.typ
typst compile o.typ oferta.pdf
gs -q -sDEVICE=pdfwrite -o oferta-cmyk.pdf \
  -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK \
  -sOutputICCProfile=/usr/share/color/icc/ISOcoated_v2_300_bas.ICC \
  "--permit-file-read=/usr/share/color/icc/*" -dBlackText -dBlackVector oferta.pdf
gs -q -o - -sDEVICE=inkcov oferta-cmyk.pdf
# oczekiwane:  0.00000  0.00000  0.00000
# oczekiwane: CMYK OK
```

Kolumny `inkcov` to średnie pokrycie C, M, Y, K na stronie (1.0 = 100% pola). Zera w C, M i Y potwierdzają
tekst i linie wyłącznie farbą K.

### Przepis 4: PDF/A-2b z walidacją

```bash przepis
# limit: 240
# opcja-spoza-pomocy: --permit-file-read — dokumentacja Ghostscript, Use.htm (SAFER)
printf '#set text(lang: "pl")\n= Umowa 12/2026\nZawarta w Gdańsku.\n' > u.typ
typst compile u.typ umowa.pdf
sed -e 's#(srgb.icc)#(/usr/share/color/icc/ghostscript/srgb.icc)#' -e 's#/Title (Title)#/Title (Umowa 12-2026)#' \
  /usr/share/ghostscript/10.06.0/lib/PDFA_def.ps > PDFA_def_pl.ps
gs -q -dPDFA=2 -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=RGB -sDEVICE=pdfwrite \
  "--permit-file-read=/usr/share/color/icc/*" -o umowa-pdfa.pdf PDFA_def_pl.ps umowa.pdf
verapdf --flavour 2b umowa-pdfa.pdf 2>/dev/null | grep -o 'isCompliant="[a-z]*"'
# oczekiwane: isCompliant="true"
```

Gdy gs nie przeczyta profilu, wypisuje `Failed to open the supplied ICCProfile… PDF/A processing aborted`, ale
kończy się kodem 0 i zapisuje plik. Dlatego `verapdf` po konwersji jest obowiązkowy. Dokumenty, które powstają
w typst, LibreOffice albo WeasyPrint, twórz od razu jako PDF/A — gs przekodowuje zdjęcia.

### Przepis 5: podgląd stron jako PNG z wygładzaniem

```bash przepis
printf '= Strona testowa\nTekst do podglądu.\n' > p.typ
typst compile p.typ p.pdf
gs -q -sDEVICE=png16m -r150 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -o strona_%02d.png p.pdf
file strona_01.png
# oczekiwane: 1240 x 1754
```

A4 przy 150 dpi to 1240 × 1754 px, przy 300 dpi 2480 × 3508 px. Bez `-dTextAlphaBits=4` tekst jest poszarpany.
Do OCR: `-sDEVICE=pnggray -r300`.

### Przepis 6: skala szarości

```bash przepis
convert -size 600x400 gradient:red-blue kolor.jpg
printf '#image("kolor.jpg", width: 50%%)\n' > s.typ
typst compile s.typ kolor.pdf
gs -q -sDEVICE=pdfwrite -sColorConversionStrategy=Gray -dProcessColorModel=/DeviceGray -o szary.pdf kolor.pdf
pdfimages -list szary.pdf | awk 'NR==3 {print "kolor=" $6}'
# oczekiwane: kolor=gray
```

### Przepis 7: zakres stron i kontrola, czy plik się otwiera

```bash przepis
printf '= Jeden\n#pagebreak()\n= Dwa\n#pagebreak()\n= Trzy\n' > t.typ
typst compile t.typ trzy.pdf
gs -q -sDEVICE=pdfwrite -dFirstPage=2 -dLastPage=3 -o dwie.pdf trzy.pdf 2>/dev/null
pdfinfo dwie.pdf | grep Pages
head -c 300 trzy.pdf > uciety.pdf
gs -q -dPDFSTOPONERROR -sDEVICE=nullpage -o /dev/null uciety.pdf >/dev/null 2>&1 && echo caly || echo uszkodzony
# oczekiwane: Pages:           2
# oczekiwane: uszkodzony
```

Bez `-dPDFSTOPONERROR` urządzenie `nullpage` kończy się kodem 0 nawet na uciętym pliku.

### Przepis 8: ratowanie uszkodzonego PDF

```bash przepis-bez-uruchomienia
# powód: wynik zależy od rodzaju uszkodzenia konkretnego pliku klienta
qpdf --check uszkodzony.pdf
qpdf uszkodzony.pdf naprawiony-qpdf.pdf
gs -q -sDEVICE=pdfwrite -o naprawiony.pdf uszkodzony.pdf
pdfinfo naprawiony.pdf | grep Pages
```

Kolejność: najpierw `qpdf` (bezstratna odbudowa xref), dopiero potem gs. Porównaj liczbę stron przed i po.

## 6. Błędy: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po kompresji prawie tej samej wielkości | brak zdjęć albo zdjęcia poniżej progu | `pdfimages -list`; przepis 2 z `Threshold=1.0` |
| rozmyte zdjęcia | `/screen` albo `/ebook` | przepis 2 (150–200 ppi, q85) |
| `Failed to open the supplied ICCProfile` | `-dSAFER` blokuje odczyt profilu | `--permit-file-read=/usr/share/color/icc/*` |
| PDF/A „gotowy”, `verapdf` odrzuca | konwersja przerwana mimo kodu 0 | czytaj komunikaty gs, waliduj zawsze |
| drukarnia zgłasza czerń czterofarbową | brak `-dBlackText -dBlackVector` | przepis 3 |
| drukarnia zgłasza przekroczony TAC | profil bez limitu, ciemne zdjęcia | profil `…_300_…` lub profil drukarni |
| zniknęły zakładki, linki, pola | `pdfwrite` przepisuje dokument | operacje strukturalne przez `qpdf` |
| podpis cyfrowy nieważny | każda zmiana gs | podpisuj na końcu (`pyhanko`) |
| `Outline has invalid link that was discarded` | wycięcie stron, do których prowadzą zakładki | ostrzeżenie; do cięcia bez strat `qpdf --pages` |
| podmieniona czcionka | font nieosadzony w źródle | `pdffonts` (kolumna `emb`), popraw źródło |

## 7. Kontrola wyniku

1. Kod wyjścia 0 i komunikaty bez `Error` i `aborted`.
2. `pdfinfo`: liczba stron i rozmiar papieru jak w źródle.
3. `pdfimages -list`: ppi i przestrzeń barw zdjęć zgodne z celem.
4. `pdffonts`: wszystkie kroje `emb yes` (warunek druku i PDF/A).
5. `verapdf --flavour 2b` dla PDF/A; `gs -sDEVICE=inkcov` dla CMYK.
6. Podgląd strony (przepis 5) obejrzany, zwłaszcza po CMYK i kompresji.

## 8. Pliki paczki

- `references/urzadzenia-i-opcje.md` — sięgnij, gdy potrzebujesz innego urządzenia wyjściowego (TIFF, JPEG,
  `pdfimage24`), ujednolicenia rozmiaru stron, `ps2write`/`eps2write` albo zmiennych środowiskowych Ghostscriptu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gs` · danaco-id-0403 · plik `SKILL.md`
