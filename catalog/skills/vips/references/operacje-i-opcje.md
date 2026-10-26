---
skill: vips
danaco-id: danaco-id-0997
program: vips
plik: references/operacje-i-opcje.md
temat: "vips: operacje, opcje zapisu i odczytu, zmienne"
---

# vips: operacje, opcje zapisu i odczytu, zmienne

Kiedy czytać ten plik: potrzebujesz operacji spoza przepisów (kadrowanie, płótno, obrót o kąt, ICC,
statystyki, kafelki), pełnej listy opcji zapisu formatu albo zmiennych sterujących wątkami i pamięcią.

## Składnia

`vips OPERACJA WEJŚCIE WYJŚCIE [argumenty] [--opcja wartość]`. Opis operacji: `vips OPERACJA` bez
argumentów (np. `vips dzsave`). Lista klas i operacji: `vips -l` (około 390), formatów: `vips -l foreign`.
Opcje zapisu i odczytu w nawiasach przy nazwie pliku, zawsze w apostrofach: `'wynik.webp[Q=80,effort=6]'`,
`'dokument.pdf[page=2,dpi=150]'`.

## Operacje

| Narzędzie lub operacja | Do czego |
|---|---|
| `vipsheader PLIK`, `-a`, `-f POLE` | wymiary, typ, pasma, przestrzeń, loader; wszystkie pola; jedno pole (`width`, `n-pages`, `orientation`) |
| `vipsthumbnail PLIK -s ROZMIAR --path WZÓR` | miniatury; `-s 800`, `800x600`, `'800x600>'` (tylko zmniejszaj), `'800x600<'`, `'800x600!'` (wymuś); `-m attention\|entropy\|centre`; `--no-rotate`; `-a` (liniowo); `--input-profile`, `--output-profile` |
| `vips thumbnail WE WY SZER [--height H] [--crop …] [--size down\|up\|both\|force]` | to samo jako operacja; `thumbnail_source` czyta ze strumienia |
| `vips copy WE 'WY.ext[opcje]'` | zmiana formatu bez zmiany pikseli; `--xres`/`--yres` w pikselach na mm (11,811 = 300 dpi) |
| `vips resize WE WY SKALA`, `reduce`, `shrink` | skalowanie mnożnikiem, nie rozmiarem docelowym |
| `vips extract_area WE WY LEWO GÓRA SZER WYS` | wycinek (szerokość i wysokość, nie prawy dolny róg) |
| `vips smartcrop WE WY SZER WYS --interesting attention` | kadr najciekawszego obszaru |
| `vips rot WE WY d90\|d180\|d270`, `vips rotate WE WY KĄT --background "255 255 255"`, `vips flip WE WY horizontal`, `vips autorot` | obroty i odbicia; `autorot` stosuje i usuwa EXIF `Orientation` |
| `vips gravity WE WY centre SZER WYS --extend background --background "255 255 255"`, `vips embed` | płótno, ramki |
| `vips text WY "napis" --font "Sans Bold 48" --dpi 144 --rgba` | tekst (czarny na przezroczystym tle) |
| `vips composite2 TŁO NAKŁADKA WY over --x X --y Y` | nakładanie |
| `vips arrayjoin "a b c …" WY --across N --shim PX --background "255 255 255"` | stykówki, siatki |
| `vips colourspace WE WY srgb\|b-w\|cmyk\|lab` | przestrzenie barw |
| `vips icc_transform WE WY srgb`, `vips icc_export WE WY --output-profile cmyk` | ICC; wbudowane profile `srgb`, `cmyk`, `p3` |
| `vips sharpen --sigma`, `vips gaussblur`, `vips linear`, `vips cast` | korekty i arytmetyka |
| `vips avg`, `min`, `max`, `getpoint`, `stats` | statystyki; `stats` zapisuje macierz (CSV) |
| `vips dzsave WE NAZWA [--tile-size 256 --overlap 0 --layout dz\|zoomify\|google\|iiif]` | kafelki DeepZoom (`.dzi` + `_files`, albo `.zip`) |
| `vips replicate WE WY W H` | powielenie kafla (duże obrazy testowe) |

## Opcje zapisu

| Format | Opcje |
|---|---|
| JPEG | `Q`, `optimize_coding`, `interlace`, `subsample_mode`, `trellis_quant` |
| WebP | `Q`, `effort` (0–6), `lossless`, `near_lossless`, `smart_subsample` |
| AVIF, HEIF | `Q`, `effort` (0–9), `compression=av1\|hevc`, `lossless`, `bitdepth` |
| JPEG XL | `Q`, `distance`, `effort`, `lossless` |
| PNG | `compression` (0–9), `palette`, `Q` (przy palecie), `bitdepth`, `interlace` |
| TIFF | `compression=jpeg\|deflate\|lzw\|zstd\|webp`, `tile`, `pyramid`, `bigtiff`, `Q` |
| GIF | `effort`, `bitdepth`, `dither` |
| wszystkie | `keep=none\|exif\|xmp\|iptc\|icc\|other\|all` (dawne `strip` = `keep=none`) |

## Opcje odczytu

| Źródło | Opcje |
|---|---|
| PDF, SVG | `dpi`, `scale`, `page` (od 0), `n` (`-1` = wszystkie strony) |
| GIF, WebP, TIFF, HEIF | `page`, `n` (`n=-1` wszystkie klatki, ułożone pionowo, pole `page-height`) |
| JPEG | `shrink` (2, 4, 8 — zmniejszanie podczas dekodowania), `autorotate` |

## Zmienne i opcje globalne

`VIPS_CONCURRENCY` / `--vips-concurrency=N` (wątki na obraz), `VIPS_DISC_THRESHOLD` /
`--vips-disc-threshold` (od jakiego rozmiaru dekompresja na dysk w `$TMPDIR`), `--vips-progress`,
`--vips-profile` (gdzie ginie czas), `--vips-cache-max-memory`, `--vips-leak`.

## Formaty na serwerze (`vips --vips-config`, 10.10.2026)

Odczyt i zapis: JPEG, PNG (z kwantyzacją imagequant), WebP, HEIC i AVIF (moduł libheif), JPEG XL
(moduł libjxl), JPEG 2000, TIFF, GIF (zapis cgif), EXR (odczyt), FITS, PPM, RAD, CSV, Matlab (odczyt),
PDF (moduł poppler, odczyt), SVG (librsvg, odczyt), openslide (preparaty mikroskopowe), formaty
ImageMagick (moduł). Brak: RAW z aparatów (libraw), NIfTI, UltraHDR.

## Wzorce spoza przepisów

Stykówka z dziewięciu zdjęć (kwadraty 300 px, odstęp 10 px, białe tło — wynik 920×920):

```bash
i=0; for f in $(find /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/1920 -name "*.jpg" | head -9); do
  i=$((i+1)); vips thumbnail "$f" m$i.v 300 --height 300 --crop attention; done
vips arrayjoin "m1.v m2.v m3.v m4.v m5.v m6.v m7.v m8.v m9.v" stykowka.jpg --across 3 --shim 10 --background "255 255 255"
```

Płótno, obrót o dowolny kąt i skala szarości (płótno obróconego obrazu rośnie, puste rogi dostają
kolor tła):

```bash
vips gravity we.jpg ramka.jpg centre 1000 1000 --extend background --background "255 255 255"
vips rotate we.jpg obr15.jpg 15 --background "255 255 255"
vips colourspace we.jpg szary.jpg b-w
```

Potoki bez plików pośrednich — przydatne w usługach, które dostają obraz w strumieniu:

```bash
cat zdjecie.jpg | vips thumbnail_source [descriptor=0] '.webp[Q=75]' 300 > mini.webp
vips copy zdjecie.jpg .png > zdjecie.png
```

Animowany GIF do animowanego WebP: `vips copy 'anim.gif[n=-1]' 'anim.webp[Q=75]'`; bez `[n=-1]`
powstaje obraz statyczny z pierwszej klatki. Klatki po wczytaniu leżą jedna pod drugą, a ich wysokość
zapisuje pole `page-height`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `.` · danaco-id-0997 · plik `references/operacje-i-opcje.md`
