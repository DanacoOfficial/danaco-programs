---
skill: gs
danaco-id: danaco-id-0403
program: gs
plik: references/devices-and-options.md
temat: "Urządzenia wyjściowe Ghostscriptu, ujednolicanie rozmiaru stron, zapis PostScript i zmienne środowiskowe"
---

# gs — urządzenia wyjściowe i opcje rzadziej potrzebne

Kiedy czytać ten plik: gdy przepisy z `SKILL.md` nie wystarczają, bo potrzebujesz innego formatu wyjścia niż PDF
lub PNG, ujednolicenia rozmiaru stron, zapisu do PostScript/EPS albo ustawienia zmiennych środowiskowych.

## Urządzenia (`-sDEVICE=`)

| Urządzenie | Zastosowanie |
|---|---|
| `pdfwrite` | zapis PDF: kompresja, konwersja barw, PDF/A, łączenie |
| `ps2write`, `eps2write` | zapis PostScript albo EPS (stare RIP-y i programy DTP) |
| `png16m`, `pnggray`, `pngmono` | PNG kolor, szarość, 1 bit (do OCR i faksu) |
| `jpeg`, `jpeggray` | JPEG; jakość `-dJPEGQ=0…100` |
| `tiff24nc`, `tiffgray`, `tiffg4` | TIFF wielostronicowy; `tiffg4` to kompresja faksowa dla czarno-białych skanów |
| `pdfimage24`, `pdfimage8` | PDF złożony z samych obrazów stron (spłaszczenie, tekst przestaje być przeszukiwalny) |
| `inkcov` | bez obrazu: średnie pokrycie C, M, Y, K każdej strony na standardowe wyjście |
| `nullpage` | bez wyjścia: samo przetworzenie pliku; z `-dPDFSTOPONERROR` działa jako kontrola, czy plik się otwiera |

Przykłady:

```bash
gs -q -sDEVICE=tiffg4 -r300 -o skan.tif dokument.pdf          # wielostronicowy TIFF do archiwum faksowego
gs -q -sDEVICE=jpeg -r300 -dJPEGQ=90 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -o str_%02d.jpg dokument.pdf
gs -q -sDEVICE=pdfimage24 -r200 -o splaszczony.pdf dokument.pdf
```

## Jeden rozmiar strony dla wszystkich stron

```bash
gs -q -sDEVICE=pdfwrite -sPAPERSIZE=a4 -dFIXEDMEDIA -dPDFFitPage -o a4.pdf mieszane.pdf
```

`-dFIXEDMEDIA` blokuje rozmiar z pliku, a `-dPDFFitPage` skaluje treść każdej strony do A4. Dla rozmiaru
niestandardowego zamiast `-sPAPERSIZE` podaj `-dDEVICEWIDTHPOINTS=595 -dDEVICEHEIGHTPOINTS=842` (punkty 1/72 cala).

## Wersja PDF

`-dCompatibilityLevel=1.4` dla starych RIP-ów (spłaszcza przezroczystości), `1.7` domyślnie. `ps2pdf` domyślnie
zapisuje PDF 1.4.

## Zmienne środowiskowe

| Zmienna | Znaczenie |
|---|---|
| `GS_LIB` | dodatkowe katalogi plików inicjalizacyjnych; na tym serwerze niepotrzebna |
| `GS_FONTPATH` | dodatkowe katalogi krojów do podstawienia, gdy PDF ma nieosadzony font |
| `GS_OPTIONS` | opcje dołączane do każdego wywołania |

Znaki wodne i stemple rób narzędziami do tego przeznaczonymi (`pdfcpu stamp`, `qpdf --overlay`), nie kodem
PostScript w `-c`: są czytelniejsze i nie przepisują dokumentu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gs` · danaco-id-0403 · plik `references/devices-and-options.md`
