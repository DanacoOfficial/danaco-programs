---
skill: tifffile
danaco-id: danaco-id-0995
program: tifffile
plik: references/skan-do-archiwum.md
temat: "Kryteria jakości skanu TIFF do archiwum i OCR, kompresja bezstratna, jednostki rozdzielczości i odczyt metadanych w Pythonie"
---
# Skan do archiwum

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy oceniasz skan dokumentu od klienta, planujesz archiwizację dużej partii albo przygotowujesz pliki do OCR.

## Kryteria

| Zastosowanie | Rozdzielczość | Głębia | Kompresja |
|---|---|---|---|
| tekst czarno-biały | 300 dpi (najmniej 200) | 1 bit | CCITTFAX4 (Group 4), plik kilka razy mniejszy niż LZW |
| dokument z pieczątkami i podpisami | 300 dpi | 8 bitów szarości lub 24 bity koloru | LZW lub Deflate |
| drobny druk, mapy, rysunki techniczne | 400–600 dpi | 8 bitów | LZW lub Deflate |
| fotografia archiwalna | 600 dpi lub więcej | 16 bitów dozwolone | NONE lub LZW |

Zasady: kompresja zawsze bezstratna (JPEG w TIFF do archiwum nie), jednostka rozdzielczości `INCH`, liczba stron zgodna z
oryginałem, jeden typ koloru w całym dokumencie. Binaryzacja do 1 bitu niszczy kolor pieczęci, więc dokumenty
z pieczątkami zostaw w skali szarości.

## Przygotowanie do OCR

OCR potrzebuje 300 dpi i kontrastu. Skan 150 dpi daje wyraźnie więcej błędów znaków; przeskalowanie w górę nie odtwarza
szczegółów, więc ponów skanowanie, jeśli to możliwe. `ocrmypdf` przyjmuje TIFF bezpośrednio po zamianie na PDF
(`magick skan.tif skan.pdf`) i sam wykrywa orientację.

## Kompresja i rozmiar (zmierzone, 600 × 400 px)

| Plik | Kompresja | Rozmiar |
|---|---|---|
| kolor 16 bitów | NONE | 1 440 372 B |
| kolor 16 bitów, ta sama treść | LZW | 1 796 152 B (obraz o dużej entropii; LZW powiększa) |
| 1 bit, kształt prosty | CCITTFAX4 | 412 B |

Wniosek: dla zdjęć i obrazów o dużej entropii LZW może powiększyć plik; dla skanów tekstu CCITTFAX4 jest nieporównanie mniejszy.
Kompresję i głębię wybieraj do treści, nie na zasadzie jednego ustawienia dla całej partii.

## Jednostka rozdzielczości

Znacznik `ResolutionUnit` ma wartości `NONE`, `INCH`, `CENTIMETER`. `magick -density 300` bez `-units PixelsPerInch` zapisuje `NONE`,
a wtedy 300 nie jest jednoznacznie dpi. Poprawiaj eksport, nie interpretację. Konwersja cm na dpi: dpi = wartość × 2,54.

## Odczyt w Pythonie

```python
import tifffile
with tifffile.TiffFile("skan.tif") as tf:
    for numer, strona in enumerate(tf.pages, 1):
        rozdzielczosc = strona.tags.get("XResolution")
        dpi = rozdzielczosc.value[0] / rozdzielczosc.value[1] if rozdzielczosc else None
        print(numer, strona.shape, strona.dtype, strona.compression.name, strona.photometric.name, dpi)
```

Metadane są czytelne zawsze. Piksele skompresowanych stron czytaj `PIL.Image.open("skan.tif")` i `ImageSequence.Iterator`
(Pillow ma libtiff), a `tifffile.imread` zostaw dla plików bez kompresji, obrazów 16-bitowych i serii OME-TIFF.

## OME-TIFF i serie

Plik z kilkoma seriami (np. stos mikroskopowy, różne wymiary) pokazuje `tf.series`; `tifffile -s 1 plik.tif` wypisuje wybraną serię.
Opis OME to XML w znaczniku `ImageDescription`; odczyt: `tf.ome_metadata`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tifffile` · danaco-id-0995 · plik `references/skan-do-archiwum.md`
