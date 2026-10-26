---
skill: pdftoppm
danaco-id: danaco-id-1267
program: pdftoppm
plik: references/rozdzielczosc-i-format.md
temat: "Dobór DPI, formatu i rozmiaru pliku do celu: OCR, podgląd, miniatura, druk, archiwum"
---

# Rozdzielczość i format wyniku pdftoppm

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz `-r`, format (`-png`, `-jpeg`, `-tiff`, PGM) albo szacujesz rozmiar i czas
renderu dużej liczby stron. Podstawowe opcje i przepisy są w `SKILL.md`.

## Piksele wynikają z formatu strony i DPI

Strona A4 ma 8,27 × 11,69 cala. Liczba pikseli rośnie z kwadratem DPI:

| DPI | A4 w pikselach | megapiksele | zastosowanie |
|---|---|---|---|
| 72 | 596 × 842 | 0,5 | miniatura, skan w jego własnej rozdzielczości |
| 100 | 827 × 1170 | 1,0 | podgląd na ekranie |
| 150 | 1241 × 1754 | 2,2 | podgląd z możliwością powiększenia, domyślne `pdftoppm` |
| 300 | 2481 × 3508 | 8,7 | OCR, druk |
| 600 | 4961 × 7016 | 34,8 | druk wysokiej jakości, drobne rysunki techniczne |

Plan A0 (841 × 1189 mm) przy 300 DPI to około 140 MP, czyli setki megabajtów pamięci na jedną stronę.
Dla dużych formatów podaj docelowy wymiar: `-scale-to 4000` mieści stronę w polu 4000 × 4000 pikseli.

## Dobór formatu

| Format | Opcja | Rozszerzenie | Kiedy |
|---|---|---|---|
| PNG | `-png` | `.png` | domyślny wybór: bezstratny, czytelny dla OCR i modeli wizyjnych |
| JPEG | `-jpeg -jpegopt quality=80` | `.jpg` | podgląd i miniatura, gdy liczy się rozmiar pliku |
| TIFF | `-tiff -tiffcompression lzw` | `.tif` | archiwum i druk |
| PGM | `-gray` | `.pgm` | wejście dla `unpaper` i przetwarzania skanów |
| PBM | `-mono` | `.pbm` | czerń i biel po binaryzacji; dla OCR zwykle gorszy niż szarość |

`-gray` z `-png` nie zmienia typu PNG (zostaje RGB 8-bit). Szary PNG daje dopiero konwersja
`magick strona.png -colorspace Gray strona-szara.png`.

## OCR: ile DPI

Drobny druk i polskie znaki diakrytyczne wymagają 300 DPI; 150 DPI gubi ogonki. Dla skanu sprawdź
rozdzielczość osadzonego obrazu (`pdfimages -list plik.pdf`, kolumna `x-ppi`) i renderuj w niej:
renderowanie skanu 200 DPI przy 600 DPI tylko powiększa piksele i wydłuża OCR.

## Wycinek strony

`-x`, `-y`, `-W`, `-H` podają wycinek w pikselach wynikowego obrazu, nie w punktach PDF. Wycinek
nagłówka A4 przy 150 DPI: `-r 150 -x 0 -y 0 -W 1241 -H 300`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftoppm` · danaco-id-1267 · plik `references/rozdzielczosc-i-format.md`
