---
name: pdftoppm
description: "Zamienia strony PDF na obrazy rastrowe (pdftoppm z Poppler 26.01): PNG, JPEG, TIFF, PPM/PGM/PBM, wybrany zakres stron, rozdzielczość w DPI albo wymiar w pikselach, wycinek strony, hasło do pliku. Używaj zawsze, gdy zlecenie wymaga obrazu strony PDF: skan do OCR (tesseract, ocr-vlm przyjmują tylko obrazy), podgląd i miniatura dokumentu, zrzut strony do raportu, porównanie wizualne dwóch PDF, przygotowanie skanu do czyszczenia unpaper, także gdy użytkownik pisze tylko „zrób zdjęcie strony” albo „PDF do PNG”. Tekst z PDF wyciąga pdftotext, osadzone zdjęcia bez ponownego renderu pdfimages, a przeszukiwalny PDF z OCR daje ocrmypdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-1267"
  program: "pdftoppm"
  dziedzina: "dokumenty"
  plik: "SKILL.md"
  wersja-programu: "26.01.0"
---

# pdftoppm — strony PDF jako obrazy

`pdftoppm` renderuje strony PDF silnikiem Poppler do obrazów. To most między PDF a wszystkim,
co czyta tylko piksele: OCR, modele wizyjne, porównanie wyglądu, miniatury, wstawianie strony do
raportu. Renderuje wektory i tekst od zera, więc wynik jest ostry w dowolnej rozdzielczości, a dla
skanu (PDF z jednym obrazem na stronę) nie ma sensu renderować powyżej rozdzielczości tego obrazu.

## Kiedy `pdftoppm`, a kiedy inny program

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| obraz strony do OCR, podglądu, miniatury, raportu | `pdftoppm` | szybki render, kontrola DPI i zakresu |
| tekst z PDF z warstwą tekstu | `pdftotext` | bez renderu, tysiąc razy szybciej |
| zdjęcia osadzone w PDF w oryginalnej jakości | `pdfimages` | nie traci jakości przez ponowny render |
| przeszukiwalny PDF ze skanu | `ocrmypdf` | sam renderuje i dokłada warstwę tekstu |
| render z nakładkami, adnotacjami formularza, PDF/A | `mutool draw`, `pypdfium2` | inny silnik, gdy Poppler rysuje błędnie |
| czyszczenie skanu (prostowanie, krawędzie, szum) | `unpaper` po `pdftoppm` | `pdftoppm` tylko renderuje |
| porównanie dwóch PDF strona po stronie | `pdftoppm`, potem `magick compare` | piksele zamiast tekstu |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pdftoppm` → `/danaco-nexus/danaco-programs/bin/pdftoppm` → `/usr/bin/pdftoppm` (pakiet `poppler-utils`) |
| wersja | `pdftoppm version 26.01.0` (ta sama paczka co `pdftotext`, `pdfinfo`, `pdfimages`) |
| tryb | CPU, jedna strona po drugiej, bez okna i bez plików tymczasowych |
| kody wyjścia | 0 sukces; 1 nie otwarto pliku albo błąd PDF; 99 zły zakres stron |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-png`, `-jpeg`, `-tiff` | format wyniku; bez nich PPM (`.ppm`) |
| `-r DPI` | rozdzielczość; domyślnie 150 |
| `-scale-to N`, `-scale-to-x N`, `-scale-to-y N` | dłuższy bok albo szerokość lub wysokość w pikselach; zastępuje `-r` |
| `-f N`, `-l N`, `-o`, `-e` | pierwsza strona, ostatnia strona, tylko nieparzyste, tylko parzyste |
| `-singlefile` | jedna strona bez numeru w nazwie (`prefiks.png`) |
| `-forcenum` | numer w nazwie także przy jednej stronie |
| `-x -y -W -H` | wycinek strony w pikselach wynikowego obrazu |
| `-gray`, `-mono` | odcienie szarości (`.pgm`) albo czerń i biel (`.pbm`) |
| `-jpegopt quality=80` | jakość JPEG |
| `-tiffcompression lzw` | kompresja TIFF (`none`, `packbits`, `jpeg`, `lzw`, `deflate`) |
| `-cropbox` | obszar CropBox zamiast MediaBox |
| `-hide-annotations` | bez adnotacji |
| `-upw HASŁO`, `-opw HASŁO` | hasło użytkownika albo właściciela |

## Zasady

1. **Dobierz DPI do celu.** OCR 300 (drobny druk i ogonki wymagają tego, 150 gubi „ę” i „ą”), podgląd na ekranie
   100–150, miniatura `-scale-to 400`, druk 300–600. Tabela z pomiarami: `references/rozdzielczosc-i-format.md`.
2. **Policz piksele przed renderem dużego formatu.** A4 przy 300 DPI to 8,7 MP, przy 600 DPI 34,8 MP, plan A0
   przy 300 DPI około 140 MP (setki megabajtów pamięci). Dla dużych formatów użyj `-scale-to`.
   `scripts/rasteryzuj-pdf.sh` pilnuje budżetu pikseli i sam obniża DPI.
3. **Numery stron mają zera wiodące do szerokości liczby stron.** Dwie strony dają `s-1.png`, `s-2.png`, dwanaście —
   `s-01.png` … `s-12.png`. Do pętli używaj globa w kolejności nazw albo `-forcenum`, nie zakładaj
   formatu `s-1`.
4. **`-gray` z `-png` nie daje szarego PNG.** Wynik to nadal PNG RGB (zmierzone). Szary obraz to `-gray` bez
   formatu (`.pgm`, czyta go `unpaper`) albo konwersja `magick strona.png -colorspace Gray strona-szara.png`.
5. **Skan renderuj w jego własnej rozdzielczości.** `pdfimages -list plik.pdf` pokazuje `x-ppi` obrazu;
   wyższe `-r` tylko powiększa piksele i wydłuża OCR.
6. **Wynik zapisuj w katalogu roboczym.** Prefiks to ścieżka: `pdftoppm -png u.pdf wyniki/strona` nie zakłada
   katalogu `wyniki/` — załóż go `mkdir -p`.
7. **Kod 99 to zły zakres**, nie zepsuty PDF: `-f` większe niż liczba stron (`pdfinfo` podaje `Pages:`).

## Przepisy

Każdy przepis składa własny PDF przez `typst`; wersja bez sieci i bez skanowania krojów systemowych.

### 1. Strony do PNG: numeracja i wymiar

```bash przepis
printf '#set page(paper: "a4")\n#set text(lang: "pl")\n= Umowa najmu\nZażółć gęślą jaźń.\n#pagebreak()\n= Aneks\nDrugi akapit.\n' > u.typ
typst compile --ignore-system-fonts u.typ u.pdf
pdftoppm -r 100 -png u.pdf strona
ls strona-*.png
file -b strona-1.png | cut -d, -f2
# oczekiwane: strona-1.png
# oczekiwane: strona-2.png
# oczekiwane: 827 x 1170
```

A4 przy 100 DPI to 827 × 1170 pikseli (210 mm = 8,27 cala).

### 2. Zakres stron i jeden plik bez numeru

```bash przepis
printf '#for i in range(5) [Strona #(i+1) #pagebreak(weak: true)]\n' > p.typ
typst compile --ignore-system-fonts p.typ p.pdf
pdftoppm -r 40 -png -f 2 -l 3 p.pdf zakres
pdftoppm -r 40 -png -singlefile p.pdf pierwsza
pdftoppm -r 40 -png -e p.pdf parzyste
ls zakres-* pierwsza* parzyste-* | tr '\n' ' '
# oczekiwane: zakres-2.png zakres-3.png
# oczekiwane: pierwsza.png
# oczekiwane: parzyste-2.png parzyste-4.png
```

### 3. Zera wiodące i kolejność plików przy dwunastu stronach

```bash przepis
printf '#for i in range(12) [Strona #(i+1) #pagebreak(weak: true)]\n' > d.typ
typst compile --ignore-system-fonts d.typ d.pdf
pdftoppm -r 20 -png d.pdf s
ls s-*.png | head -n 2 | tr '\n' ' '
pdftoppm -r 20 -png -f 1 -l 1 d.pdf j
pdftoppm -r 20 -png -f 1 -l 1 -forcenum d.pdf k
ls j* k* | tr '\n' ' '
# oczekiwane: s-01.png s-02.png
# oczekiwane: j-01.png
# oczekiwane: k-01.png
```

Zera dopasowują się do liczby stron całego pliku, nie do zakresu `-f`/`-l`.

### 4. Wymiar w pikselach, wycinek i JPEG

```bash przepis
printf '#set page(paper: "a4")\n= Faktura 2026/10\nNabywca: Łódź Sp. z o.o.\n' > f.typ
typst compile --ignore-system-fonts f.typ f.pdf
pdftoppm -scale-to 400 -jpeg -jpegopt quality=80 -singlefile f.pdf mini
pdftoppm -r 150 -png -x 0 -y 0 -W 600 -H 200 -singlefile f.pdf naglowek
file -b mini.jpg | grep -o '283x400'
file -b naglowek.png | cut -d, -f2
# oczekiwane: 283x400
# oczekiwane: 600 x 200
```

`-scale-to 400` mieści stronę w polu 400 × 400 pikseli z zachowaniem proporcji.

### 5. Szarość: format PGM zamiast PNG

```bash przepis
printf '#set page(paper: "a4")\nTekst do skanu.\n' > g.typ
typst compile --ignore-system-fonts g.typ g.pdf
pdftoppm -r 100 -gray -singlefile g.pdf szary
pdftoppm -r 100 -gray -png -singlefile g.pdf rgb
ls szary.pgm
file -b rgb.png | cut -d, -f3
# oczekiwane: szary.pgm
# oczekiwane: 8-bit/color RGB
```

### 6. Kody wyjścia: brak pliku, zły zakres, uszkodzony PDF

```bash przepis
printf 'Strona\n' > k.typ
typst compile --ignore-system-fonts k.typ k.pdf
pdftoppm -png nie-ma.pdf x 2> /dev/null || echo "brak-pliku=$?"
pdftoppm -png -f 5 k.pdf x 2> /dev/null || echo "zakres=$?"
printf 'to nie jest pdf' > zly.pdf
pdftoppm -png zly.pdf x 2> /dev/null || echo "uszkodzony=$?"
# oczekiwane: brak-pliku=1
# oczekiwane: zakres=99
# oczekiwane: uszkodzony=1
```

### 7. Skrypt paczki: cel i budżet pikseli

```bash przepis
printf '#set page(paper: "a4")\n= Protokół\nTreść protokołu.\n' > r.typ
typst compile --ignore-system-fonts r.typ r.pdf
sh "$SKILL_DIR/scripts/rasteryzuj-pdf.sh" r.pdf wynik ocr > raport.txt
head -n 1 raport.txt
MAX_MP=4 sh "$SKILL_DIR/scripts/rasteryzuj-pdf.sh" r.pdf maly ocr > raport2.txt
head -n 1 raport2.txt
# oczekiwane: stron=1 dpi=300 cel=ocr
# oczekiwane: stron=1 dpi=203 cel=ocr obnizono-dpi
```

## Łańcuchy z innymi programami

- **OCR**: `pdftoppm -r 300 -png -f N -l N plik.pdf strona`, potem `tesseract strona-N.png - -l pol`. Skan już zawiera
  obraz — `pdfimages -list` i render w jego `x-ppi`. Przeszukiwalny PDF całego pliku: `ocrmypdf`.
- **Czyszczenie skanu**: `pdftoppm -r 300 -gray` daje `.pgm`, który `unpaper` czyta wprost; z powrotem do PDF przez
  `magick` albo `img2pdf`.
- **Porównanie wersji**: oba PDF tym samym `-r`, potem `magick compare -metric AE a-1.png b-1.png null:`.
- **Podgląd w raporcie**: `-scale-to 1200 -png -singlefile`, plik wstaw do dokumentu Typst lub HTML.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak plików `s-1.png`, są `s-01.png` | zera wiodące przy 10 i więcej stronach | glob `s-*.png`, `-forcenum` |
| `Syntax Error` i pusty katalog | prefiks wskazuje nieistniejący katalog | `mkdir -p` przed renderem |
| strona wyszła czarna albo pusta | adnotacja lub przezroczystość rysowane inaczej | `-hide-annotations`, drugi silnik `mutool draw` |
| brak polskich liter w renderze | PDF bez osadzonych krojów i bez zamiennika | `pdffonts plik.pdf` (kolumna `emb`), kroje w `/danaco-nexus/danaco-programs/zasoby/kroje` |
| plik ma kilka GB | 600 DPI na dużym formacie | `-scale-to` albo `scripts/rasteryzuj-pdf.sh` |
| `Incorrect password` | PDF zaszyfrowany | `-upw` (hasło użytkownika) albo `-opw` |
| ostrość gorsza niż w PDF | zbyt niskie `-r` | 150 DPI do podglądu, 300 do OCR |

## Pliki paczki

- `scripts/rasteryzuj-pdf.sh` — uruchom, gdy strony PDF mają trafić do OCR, podglądu, miniatury albo druku i trzeba
  pilnować liczby pikseli; wypisuje liczbę stron, użyte DPI i listę plików.
- `references/rozdzielczosc-i-format.md` — sięgnij po dobór DPI, formatu (PNG, JPEG, TIFF, PGM) i rozmiaru plików
  do celu oraz po pomiary czasu i wielkości.

## Powiązane programy

`pdftotext` (tekst), `pdfimages` (osadzone obrazy), `pdfinfo` (liczba i rozmiar stron), `unpaper` (czyszczenie
skanu), `tesseract`, `ocrmypdf`, `ocr-vlm` (rozpoznawanie tekstu), `magick` (obróbka i porównanie), `mutool`,
`pypdfium2` (inny silnik renderu), `typst` (skład PDF).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftoppm` · danaco-id-1267 · plik `SKILL.md`
