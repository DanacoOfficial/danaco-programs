---
name: tifffile
description: "tifffile 2026.9.15 (środowisko python-dokumenty) wypisuje strukturę i znaczniki plików TIFF, BigTIFF i OME-TIFF: strony, serie, kompresję, głębię bitową, rozdzielczość, opisy; w Pythonie czyta też metadane bez dekodowania pikseli. Używaj, gdy trzeba sprawdzić skan lub obraz techniczny (DPI, kompresja, liczba stron, tryb koloru), ocenić jakość skanu do archiwum albo zrozumieć, czemu plik TIFF się nie otwiera. Piksele LZW, Deflate, JPEG i CCITT G4 nie są dekodowane (brak imagecodecs), a podgląd wymaga matplotlib. Konwersje robi magick lub vips, EXIF i XMP exiftool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0995
  program: tifffile
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "2026.9.15"
---

# tifffile

TIFF to kontener: jeden plik może mieć wiele stron, serii i kompresji, a skaner albo mikroskop zapisuje w nim
rozdzielczość, głębię i opisy. `tifffile` czyta tę strukturę bez okna. Najczęstsze pytanie, na które odpowiada,
brzmi „co tak naprawdę jest w tym pliku”, zanim ktokolwiek zacznie go konwertować lub przetwarzać OCR-em.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tifffile` → skrypt pakietu w środowisku `python-dokumenty`, wersja 2026.9.15 |
| interpreter z biblioteką | `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python3` (tifffile 2026.9.15, Pillow 12.3.0) |
| `imagecodecs` | brak: LZW, Deflate, JPEG i CCITT G4 nie dają się zdekodować |
| `matplotlib` | brak: na końcu wypisu `Generating report: ImportError: No module named 'matplotlib'` — to nie awaria, tagi są już wypisane |
| kod wyjścia | 0 także przy tym ostrzeżeniu |
| opcje | `-p STRONA` (jedna strona), `-s SERIA`, `-l POZIOM` (piramida), `--detail N`; argument może być wzorcem plików |

## Co sprawdzać w skanie

| Cecha | Dobrze | Źle |
|---|---|---|
| rozdzielczość | tekst 300 dpi (najmniej 200), drobny druk i grafika 400–600 | brak, 72 lub jednostka `NONE` |
| głębia i tryb | tekst 1 bit + CCITTFAX4, dokument z pieczątkami 8 bitów szarości lub kolor | pieczątki zbinaryzowane do 1 bitu |
| kompresja | bezstratna: NONE, LZW, Deflate, CCITTFAX4 | JPEG w archiwum |
| strony | liczba zgodna z oryginałem | brakujące lub zdublowane strony |
| jednostka rozdzielczości | `INCH` | `NONE` (dpi niejednoznaczne) |

`scripts/metadane-tiff.py` robi ten przegląd jednym poleceniem i zwraca kod 1, gdy cecha jest poniżej progu.

## Droga pracy

1. `tifffile plik.tif 2>&1 | head -40` — struktura i znaczniki, albo `scripts/metadane-tiff.py plik.tif`.
2. Piksele skompresowanych TIFF czytaj Pillow z tego samego środowiska (ma libtiff): `Image.open(...)`; nie `tifffile.imread`.
3. Konwersje: `magick skan.tif -compress lzw wynik.tif`, `vips tiffsave`; metadane EXIF i XMP: `exiftool`.
4. Wielostronicowy TIFF łącz z jawną kompresją: `magick a.tif b.tif -compress lzw wiele.tif`, bo domyślnie strony są zapisywane bez kompresji.

## Przepisy

### Wersja

```bash przepis
tifffile --version
# oczekiwane: 2026.9.15
```

### Struktura i tagi pliku bez kompresji

```bash przepis
magick -size 600x400 plasma:fractal -units PixelsPerInch -density 150 -compress none surowy.tif
tifffile surowy.tif 2>&1 | grep -E 'TiffPage |Compression|XResolution|ResolutionUnit'
# oczekiwane: TiffPage 0
# oczekiwane: Compression @
# oczekiwane: XResolution
# oczekiwane: ResolutionUnit
```

### Skompresowany plik: tagi czytelne, piksele nie

```bash przepis
magick -size 600x400 plasma:fractal -units PixelsPerInch -density 150 -compress lzw lzw.tif
tifffile lzw.tif 2>&1 | grep -oE "requires the 'imagecodecs' package|Compression @[0-9]+ SHORT @[0-9]+ = LZW"
# oczekiwane: requires the 'imagecodecs' package
# oczekiwane: = LZW
```

### Raport jakości skanu z kodem wyjścia

```bash przepis
magick -size 1240x1754 xc:white -fill black -draw 'rectangle 100,100 900,300' -monochrome -units PixelsPerInch -density 150 -compress group4 skan150.tif
magick -size 1240x1754 xc:white -fill black -draw 'rectangle 100,100 900,300' -monochrome -units PixelsPerInch -density 300 -compress group4 skan300.tif
"$SKILL_DIR/scripts/metadane-tiff.py" skan300.tif --min-dpi 300
"$SKILL_DIR/scripts/metadane-tiff.py" skan150.tif --min-dpi 300 || echo "kod=$?"
# oczekiwane: CCITTFAX4
# oczekiwane: dpi 300
# oczekiwane: za niska rozdzielczość
# oczekiwane: kod=1
```

### Wiele stron i serii

```bash przepis
magick -size 400x300 plasma:fractal -compress none a.tif
magick -size 400x300 plasma:fractal -compress none b.tif
magick a.tif b.tif -compress none dwie.tif
"$SKILL_DIR/scripts/metadane-tiff.py" dwie.tif | head -3
# oczekiwane: stron: 2
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `requires the 'imagecodecs' package` | LZW, Deflate, JPEG lub G4 wymagają `imagecodecs` | metadane są czytelne; piksele przez Pillow lub `magick` |
| `Generating report: ImportError: … matplotlib` | brak biblioteki podglądu | tagi są wypisane przed błędem; podgląd robi `magick` lub `vips` |
| `ResolutionUnit = NONE` | eksport bez jednostki (np. `magick -density` bez `-units`) | `-units PixelsPerInch`; dpi bez jednostki traktuj jako nieznane |
| wielostronicowy plik zajmuje kilka razy więcej | `magick a.tif b.tif wiele.tif` bez `-compress` | `-compress lzw` (kolor, szarość) albo `group4` (1 bit) |
| 16 bitów na kanał (`uint16`) w skanie tekstu | źródło lub eksport w 16 bitach | `magick -depth 8` przed archiwizacją |
| kilka serii w jednym pliku | strony o różnych wymiarach lub typach | `-s NUMER`; `tf.series` w Pythonie |
| plik `.tif` nie jest TIFF | nagłówek inny niż `II*` lub `MM*` | `file plik`, `exiftool` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skan-do-archiwum.md` | kryteria jakości skanu, przygotowanie do OCR, kompresja i jednostki, odczyt w Pythonie |
| `scripts/metadane-tiff.py` | raport stron (kształt, typ, bity, kompresja, tryb, dpi) z progami i kodem wyjścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tifffile` · danaco-id-0995 · plik `SKILL.md`
