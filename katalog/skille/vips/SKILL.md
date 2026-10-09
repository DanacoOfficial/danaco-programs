---
name: vips
description: "libvips 8.18.0 (vips, vipsthumbnail, vipsheader, vipsedit) — bardzo szybka, oszczędna pamięciowo obróbka obrazów strumieniowo: miniatury (także z EXIF-owym obrotem i inteligentnym kadrem), skalowanie, kadrowanie, obrót, znak wodny z tekstem, stykówki, konwersja JPEG/PNG/WebP/AVIF/HEIF/ JPEG XL/TIFF/GIF, render stron PDF i SVG, CMYK↔sRGB z ICC, usuwanie metadanych (keep=none), kafelki DeepZoom (dzsave), piramidalny TIFF, potoki stdin/stdout. Użyj, gdy pada „zrób miniatury”, „przekonwertuj zdjęcia do webp/avif”, „zmniejsz duże zdjęcie/skan”, „usuń EXIF przed publikacją”, „wyrenderuj stronę PDF do PNG”, „znak wodny na zdjęciach”, „kafelki do podglądu dużego obrazu”, „stykówka z miniatur”, „przetwórz tysiące zdjęć szybko”. RAW z aparatu → darktable-cli/rawtherapee-cli; efekty artystyczne → gmic/magick; powiększanie AI → realesrgan; usuwanie tła → rembg."
---

# vips (libvips 8.18) — szybka obróbka obrazów przy małym zużyciu pamięci

## 1. Do czego służy, kiedy sięgać, a kiedy nie

libvips przetwarza obraz jako potok operacji na kafelkach — nie wczytuje całego pliku do pamięci
i liczy równolegle. Polecenie `vips` udostępnia ok. 390 operacji i klas biblioteki (`vips -l`),
`vipsthumbnail` to wyspecjalizowane miniatury, `vipsheader` czyta nagłówek bez dekodowania pikseli,
`vipsedit` zmienia nagłówek plików natywnego formatu `.v`.

Zmierzone na tym serwerze (JPEG 7680×10251, 78 Mpx, 36,5 MB): miniatura 800 px — `vipsthumbnail`
0,46 s / 141 MB RAM, `magick -thumbnail` 0,82 s / 548 MB; obrót o 90° — `vips rot` 0,95 s / 432 MB,
`magick -rotate 90` 2,66 s / 932 MB. Na zdjęciach 1920 px różnica czasu jest mała (vips 0,17 s na
zdjęcie, magick 0,16 s), ale pamięć i równoległość wsadu nadal przemawiają za vips.

Kiedy sięgać:
- miniatury i zestawy rozmiarów dla WWW, sklepów, galerii — także z tysięcy zdjęć naraz;
- duże pliki: skany, panoramy, zdjęcia z matryc 50–100 Mpx, obrazy medyczne i mapy;
- konwersja do WebP/AVIF/JPEG XL z kontrolą jakości, usuwanie metadanych przed publikacją;
- render stron PDF i plików SVG do rastra, kafelki DeepZoom i piramidalne TIFF do przeglądarek.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Uwagi |
|---|---|---|
| surowe pliki z aparatu (CR3, NEF, ARW, DNG) | `darktable-cli`, `rawtherapee-cli` (skille `darktable`, `rawtherapee`) | vips zbudowany **bez** libraw (`RAW load with libraw: false`) |
| efekty artystyczne, filtry, złożone kompozycje tekstowe | `gmic`, `magick` (skille `gmic`, `magick`) | vips ma operacje podstawowe |
| wektoryzacja bitmapy | `potrace` | — |
| powiększanie z odtwarzaniem detali (AI) | `realesrgan` | vips tylko interpoluje |
| usunięcie tła ze zdjęcia | `rembg` | — |
| edycja pól EXIF/IPTC/XMP (autor, prawa, GPS) | `exiftool` | vips umie tylko zachować albo usunąć bloki metadanych |
| maksymalna kompresja PNG | `oxipng`, `pngquant` | po zapisie z vips |
| potok VFX/EXR z pełnym zarządzaniem kolorem | `oiiotool` | — |
| obróbka obrazów w kodzie Node | `sharp` (CLI 6.1.0, oparty na libvips) | `pyvips` nie jest zainstalowany w żadnym środowisku Pythona |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenia | `/usr/bin/vips`, `/usr/bin/vipsthumbnail`, `/usr/bin/vipsheader`, `/usr/bin/vipsedit` — pakiet `libvips-tools`; w `/danaco-nexus/danaco-programs/bin` brak nakładek (nie są potrzebne) |
| Wersja | `vips --version` → `vips-8.18.0` |
| Moduły dynamiczne | `/usr/lib/x86_64-linux-gnu/vips-modules-8.18/` (`vips-heif.so`, `vips-jxl.so`, `vips-magick.so`, `vips-openslide.so`, `vips-poppler.so`) |
| Obsługa formatów (`vips --vips-config`) | JPEG, PNG (+kwantyzacja imagequant), WebP, HEIC/AVIF (libheif), JPEG XL, JPEG 2000, TIFF, GIF (zapis cgif), PDF (poppler), SVG (librsvg), EXR, FITS, Matlab, PPM, RAD, CSV, openslide, pyramidy (libarchive), odczyt/zapis przez ImageMagick; **brak**: RAW (libraw), NIfTI, UltraHDR |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, `"polecenie": "vips"`, dział `obraz` |
| Wywołanie z rejestru | `vips thumbnail zdjecie.jpg 'zdjecie-web.webp[Q=80]' 1600` |
| Zdjęcia do prób | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (24 997 zdjęć 1920 px) |

## 3. Pliki tymczasowe i cache

- Operacje wymagające swobodnego dostępu do obrazu, którego format tego nie umożliwia (np. `vips rot`
  na dużym PNG), dekompresują obraz na dysk, gdy jest większy niż próg (`VIPS_DISC_THRESHOLD`,
  `--vips-disc-threshold`). Sprawdzone przez `strace`: `vips rot duzy.png …` (78 Mpx, ok. 236 MB po
  dekompresji) otworzył plik anonimowy `openat("/danaco-nexus/danaco-cache/konta/admin/tmp", O_RDWR|O_TMPFILE)` —
  czyli w `$TMPDIR`. Plik znika sam po zakończeniu. `vipsthumbnail` na tym samym PNG nie tworzył pliku
  tymczasowego (czyta sekwencyjnie).
- Dlatego `$TMPDIR` musi wskazywać `/danaco-nexus/danaco-cache/konta/$USER/tmp` (ustawia `/etc/profile.d/51-danaco-cache.sh`);
  przy bardzo dużych obrazach sprawdź wolne miejsce (`df -h "$TMPDIR"`).
- vips nie ma trwałego cache na dysku; cache operacji jest tylko w pamięci procesu
  (`--vips-cache-max`, `--vips-cache-max-memory`).
- Wyniki prób i pliki pośrednie `.v` (format natywny, nieskompresowany: 4000×3000×3 = 36 MB) trzymaj
  w `$TMPDIR`, nie w repozytorium i nie w `~`.

## 4. Przegląd poleceń, składni i opcji

Składnia ogólna: `vips OPERACJA WEJŚCIE WYJŚCIE [argumenty] [--opcja wartość]`. Opis operacji:
`vips OPERACJA` bez argumentów (np. `vips dzsave`). Lista: `vips -l` (klasy), `vips -l foreign`
(formaty). **Opcje zapisu i odczytu w nawiasach przy nazwie pliku**: `'wynik.webp[Q=80,effort=6]'`,
`'dokument.pdf[page=2,dpi=150]'` — nawiasy cytuj w powłoce.

| Narzędzie / operacja | Do czego |
|---|---|
| `vipsheader PLIK`, `-a`, `-f POLE` | wymiary, typ, pasma, przestrzeń, loader; wszystkie pola; jedno pole (np. `n-pages`, `orientation`) |
| `vipsthumbnail PLIK -s ROZMIAR --path WZÓR` | miniatury; `-s 800`, `-s 800x600`, `'800x600>'` (tylko zmniejszaj), `'800x600<'` (tylko powiększaj), `'800x600!'` (wymuś, zniekształca); `-m attention\|entropy\|centre` (wypełnij i przytnij); `--no-rotate`; `-a/--linear`; `--input-profile`, `--output-profile`, `-n/--intent` |
| `vips thumbnail WE WY SZER [--height H] [--crop …] [--size down\|up\|both\|force]` | to samo jako operacja (także `thumbnail_source` ze stdin) |
| `vips copy WE 'WY.ext[opcje]'` | konwersja formatu bez zmiany obrazu |
| `vips resize WE WY SKALA`, `vips reduce`, `vips shrink` | skalowanie mnożnikiem |
| `vips extract_area WE WY LEWO GÓRA SZER WYS`, `vips smartcrop WE WY SZER WYS --interesting attention` | kadrowanie ręczne i „inteligentne” |
| `vips rot WE WY d90\|d180\|d270`, `vips rotate WE WY KĄT --background`, `vips flip WE WY horizontal`, `vips autorot` | obroty i odbicia |
| `vips gravity WE WY centre SZER WYS --extend background --background "255 255 255"`, `vips embed` | płótno, ramki |
| `vips text WY "napis" --font "Sans Bold 48" --dpi 144 --rgba`, `vips composite2 TŁO NAKŁADKA WY over --x --y` | napisy, znaki wodne |
| `vips arrayjoin "a b c …" WY --across N --shim PX --background …` | stykówki, siatki |
| `vips colourspace WE WY srgb\|b-w\|cmyk\|lab…`, `vips icc_transform`, `vips icc_export --output-profile cmyk` | przestrzenie barw i ICC (wbudowane profile `srgb`, `cmyk`) |
| `vips sharpen --sigma`, `vips gaussblur`, `vips linear`, `vips cast` | korekty i arytmetyka |
| `vips avg`, `vips min`, `vips max`, `vips getpoint`, `vips stats` | statystyki (CSV z `stats`) |
| `vips dzsave WE NAZWA [--tile-size 256 --overlap 0 --layout dz\|zoomify\|google\|iiif]` | kafelki DeepZoom (katalog `_files` + `.dzi`, albo `.zip`) |
| `vips replicate WE WY W H` | powielenie kafla (np. testowe duże obrazy) |

Opcje zapisu (w nawiasach): JPEG `Q`, `optimize_coding`, `interlace`, `subsample_mode`; WebP `Q`,
`effort` (0–6), `lossless`, `near_lossless`; AVIF/HEIF `Q`, `effort` (0–9), `compression=av1|hevc`,
`lossless`; JXL `Q`, `distance`, `effort`, `lossless`; PNG `compression` (0–9), `palette`, `Q`
(przy palecie), `bitdepth`; TIFF `compression=jpeg|deflate|lzw|zstd|webp`, `tile`, `pyramid`, `bigtiff`;
wszystkie: `keep=none|exif|xmp|iptc|icc|other|all` (zastępuje dawne `strip`, które nadal działa).
Opcje odczytu: PDF/SVG `dpi`, `scale`, `page`, `n` (`n=-1` wszystkie strony); GIF/WebP/TIFF
`page`, `n`; JPEG `shrink` (zmniejszanie podczas dekodowania), `autorotate`.

Zmienne i opcje globalne: `VIPS_CONCURRENCY` / `--vips-concurrency=N` (wątki na obraz),
`VIPS_DISC_THRESHOLD` / `--vips-disc-threshold`, `--vips-progress`, `--vips-profile`, `--vips-leak`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `W="$TMPDIR/vips-proba"; mkdir -p "$W"; cd "$W"`;
`Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg` (1920×3417, 2,1 MB, z profilem ICC).

### Przepis 1. Co to za plik — bez dekodowania

```bash
vipsheader "$Z"                        # …: 1920x3417 uchar, 3 bands, srgb, jpegload
vipsheader -a "$Z" | grep -E 'icc-profile-data|resolution-unit'   # icc-profile-data: 3144 bytes …
vipsheader -f n-pages /usr/share/doc/fonts-texgyre/qcr-info.pdf   # 34
vipsheader -f orientation obrocone.jpg                            # 6 (EXIF: obróć o 90°)
```

`uchar` = 8 bitów na kanał, `ushort` = 16, `bands` = liczba kanałów (3 RGB, 4 RGBA, 1 szarość).

### Przepis 2. Miniatury: rozmiar, proporcje, kadr (sprawdzone wymiary)

```bash
vipsthumbnail zdjecie.jpg -s 200 --path 'mini_%s.jpg[Q=80]'     # 4000x3000 → 200x150 (%s = nazwa bez rozszerzenia)
vipsthumbnail zdjecie.jpg -s 300x300 --path 'kw_%s.jpg'          # 300x225 — mieści się w ramce
vipsthumbnail zdjecie.jpg -s 300x300 -m attention --path 'kw2_%s.jpg'   # 300x300 — wypełnia i przycina
vipsthumbnail mini_zdjecie.jpg -s '400x400>' --path 'a_%s.jpg'   # 200x150 — nie powiększa
vipsthumbnail mini_zdjecie.jpg -s 400x400 --path 'b_%s.jpg'      # 400x300 — domyślnie POWIĘKSZA
vipsthumbnail zdjecie.jpg -s '300x300!' --path 'c_%s.jpg'        # 300x300 — zniekształca proporcje
```

W 8.18 opcja wyjścia to `--path` (stare `-o` nadal działa, ale nie ma go w `--help`). Do miniatur
z małych źródeł zawsze dodawaj `>` — inaczej miniatura może być większa od oryginału.

### Przepis 3. Obrót według EXIF

```bash
exiftool -q -Orientation=6 -n -overwrite_original obrocone.jpg   # (tylko do próby)
vipsthumbnail obrocone.jpg -s 200 --path 'rot_%s.jpg'            # 150x200 — obrócone według EXIF
vipsthumbnail obrocone.jpg -s 200 --no-rotate --path 'norot_%s.jpg'   # 200x150 — bez obrotu
vips autorot obrocone.jpg prosto.jpg                             # obrót pikseli + usunięcie znacznika
```

Zdjęcia z telefonów często mają piksele „leżące” i znacznik `Orientation`. `vipsthumbnail` obraca je
automatycznie; `vips copy` i `vips resize` — nie (użyj `vips autorot` przed obróbką).

### Przepis 4. Konwersja do formatów WWW — rozmiar i czas (uruchomione na `$Z`)

```bash
vips copy "$Z" 'w.webp[Q=80]'       # 1 724 944 B, 0,83 s
vips copy "$Z" 'w.avif[Q=50]'       #   968 798 B, 0,81 s
vips copy "$Z" 'w.jxl[Q=80]'        # 1 220 721 B, 0,73 s
```

| Wyjście | Rozmiar | Czas | RAM |
|---|---|---|---|
| źródło JPEG | 2 147 975 B | — | — |
| `w.jpg[Q=80]` | 2 020 964 B | 0,11 s | 99 MB |
| `w.jpg[Q=80,optimize_coding,interlace,keep=none]` | 1 860 859 B | 0,33 s | 110 MB |
| `w.webp[Q=80]` | 1 724 944 B | 0,83 s | 146 MB |
| `w.webp[Q=80,effort=6]` | 1 659 804 B | 1,91 s | 144 MB |
| `w.webp[lossless]` | 8 788 160 B | 2,02 s | 349 MB |
| `w.avif[Q=50]` | 968 798 B | 0,81 s | 351 MB |
| `w.avif[Q=50,effort=2]` | 1 014 511 B | 0,26 s | 273 MB |
| `w.jxl[Q=80]` | 1 220 721 B | 0,73 s | 476 MB |
| `w.png` | 17 716 946 B | 0,51 s | 109 MB |
| `w.png[palette,Q=80]` | 5 174 154 B | 0,58 s | 272 MB |

Na zdjęciach AVIF daje najmniejszy plik; `effort=2` przyspiesza go 3× kosztem 5% rozmiaru. PNG nie
nadaje się do zdjęć. Jakość zawsze oceń wzrokowo na docelowym ekranie.

### Przepis 5. Metadane: co zostaje, co usunąć (uruchomione)

```bash
vips copy "$Z" 'k1.jpg[Q=80]'            # 30 pól: ICC + EXIF (vips dopisuje własny blok EXIF)
vips copy "$Z" 'k2.jpg[Q=80,keep=none]'  # 15 pól: bez ICC, bez EXIF
vips copy "$Z" 'k3.jpg[Q=80,keep=icc]'   # 16 pól: tylko profil ICC
vipsheader -a k2.jpg | grep -c exif-data # 0
```

Przed publikacją usuwaj EXIF (GPS, model aparatu, daty), ale przy profilach innych niż sRGB zostaw ICC
(`keep=icc`) — bez profilu kolory mogą się przesunąć. Dawne `[strip]` działa jak `keep=none`.
Wpisanie autora czy praw autorskich — `exiftool`.

### Przepis 6. Znak wodny z tekstem (uruchomione, wynik obejrzany)

```bash
vips text napis.v "© Danaco 2026" --font "Sans Bold 48" --dpi 144 --rgba   # 701x72, 4 pasma, CZARNY tekst
vips linear napis.v bialy.v "0 0 0 0.6" "255 255 255 0" --uchar            # biały, 60% krycia
vips composite2 "$Z" bialy.v znak.jpg over --x 40 --y 3300
```

`--rgba` renderuje tekst czarny na przezroczystym tle; `linear` ustawia kolor (R,G,B = 0·x + 255) i
skaluje kanał alfa (0,6·alfa). Logo PNG z przezroczystością nakładasz tak samo (`composite2 … over`).
Pozycję od prawego dolnego rogu licz z `vipsheader` (szerokość − szerokość napisu − margines).

### Przepis 7. Stykówka z 9 zdjęć (uruchomione)

```bash
i=0; for f in $(ls /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/*.jpg | head -9); do
  i=$((i+1)); vips thumbnail "$f" m$i.v 300 --height 300 --crop attention; done
vips arrayjoin "m1.v m2.v m3.v m4.v m5.v m6.v m7.v m8.v m9.v" stykowka.jpg --across 3 --shim 10 --background "255 255 255"
vipsheader stykowka.jpg          # 920x920 (3×300 + 2×10)
```

### Przepis 8. Strony PDF i pliki SVG do rastra (uruchomione)

```bash
PDF=/usr/share/doc/fonts-texgyre/qcr-info.pdf
vips copy "$PDF[page=0,dpi=150]" strona1.png           # 1240x1754 (A4 przy 150 dpi)
vips copy "$PDF[page=0,n=-1,dpi=50]" wszystkie.png     # 413x19890 — wszystkie 34 strony jedna pod drugą
vips thumbnail "$PDF" okladka.jpg 400                  # 283x400 — pierwsza strona jako miniatura
vips copy "logo.svg[dpi=300]" logo300.png              # 417x417 z SVG 100x100 (72 dpi)
vips thumbnail logo.svg logo512.png 512                # 512x512 — SVG renderowany od razu w docelowym rozmiarze
```

Strony PDF liczone od 0. SVG renderowany w docelowej rozdzielczości nie traci ostrości (w odróżnieniu
od skalowania gotowej bitmapy).

### Przepis 9. CMYK do druku i z powrotem (uruchomione)

```bash
vips icc_export "$Z" cmyk.jpg --output-profile cmyk   # 4 bands, cmyk
vips icc_transform cmyk.jpg srgb.jpg srgb              # 3 bands, srgb
vips colourspace cmyk.jpg srgb2.jpg srgb               # to samo prostszą operacją
```

`cmyk` i `srgb` to profile wbudowane w libvips. Do przygotowania pod konkretną drukarnię podaj jej
profil: `--output-profile /ścieżka/profil.icc` (profil dostarcza drukarnia).

### Przepis 10. Wsad: 100 zdjęć do WebP 800 px (uruchomione)

```bash
ls /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/*.jpg | head -100 > lista.txt   # 59 MB
mkdir -p "$W/web"
VIPS_CONCURRENCY=1 xargs -a lista.txt -P 8 -I{} vipsthumbnail {} -s '800x800>' --path "$W/web/%s.webp[Q=80]"
ls "$W/web" | wc -l      # 100 (6,4 MB)
```

Czasy: pętla szeregowa 16,8 s; `xargs -P 8` 2,44 s; `xargs -P 8` z `VIPS_CONCURRENCY=1` 1,97 s. Przy
wielu małych plikach lepiej równoległe procesy z jednym wątkiem każdy niż jeden proces z wieloma.
Dla porównania `magick -thumbnail 800x800` szeregowo: 20 zdjęć w 3,15 s (0,16 s na zdjęcie).

### Przepis 11. Duży obraz: miniatura i obrót (uruchomione)

```bash
vips replicate "$Z" duzy.v 4 3 && vips copy duzy.v 'duzy.jpg[Q=90]'   # 7680x10251, 36,5 MB
/usr/bin/time -f "%e s %M KB" vipsthumbnail duzy.jpg -s 800 --path duzy_mini.jpg   # 0,46 s 141 MB
/usr/bin/time -f "%e s %M KB" vips resize duzy.jpg duzy_resize.jpg 0.1             # 0,70 s 263 MB
/usr/bin/time -f "%e s %M KB" vips rot duzy.jpg duzy_rot.jpg d90                   # 0,95 s 432 MB
```

`vipsthumbnail` jest najtańszy, bo JPEG zmniejsza już podczas dekodowania. `resize` wymaga mnożnika
(0.1), a nie rozmiaru docelowego — do rozmiaru w pikselach używaj `thumbnail`.

### Przepis 12. Kafelki DeepZoom i piramidalny TIFF (uruchomione)

```bash
vips dzsave "$Z" kafle --tile-size 256 --overlap 0     # 0,27 s: kafle.dzi + kafle_files/0…12 (160 kafli)
vips dzsave "$Z" kafle.zip                             # to samo w jednym archiwum (2,4 MB)
vips copy duzy.jpg 'piramida.tif[tile,pyramid,compression=jpeg,Q=85]'   # 0,69 s, 8 poziomów
vipsheader 'piramida.tif[page=3]'                      # 960x1281 — poziom 3 piramidy
```

`.dzi` + katalog `_files` czyta OpenSeadragon; `--layout iiif` daje układ dla serwerów IIIF.
Piramidalny TIFF otwierają przeglądarki map i obrazów medycznych bez wczytywania całości.

### Przepis 13. Animacja: GIF do animowanego WebP (uruchomione)

```bash
vips copy 'anim.gif[n=-1]' 'anim.webp[Q=75]'   # 3 klatki; 144 951 B → 34 214 B
vipsheader 'anim.webp[n=-1]'                  # 300x900 — klatki ułożone pionowo (page-height=300)
```

Bez `[n=-1]` vips wczyta tylko pierwszą klatkę i zapisze obraz statyczny.

### Przepis 14. Potoki: stdin i stdout (uruchomione)

```bash
cat "$Z" | vips thumbnail_source [descriptor=0] '.webp[Q=75]' 300 > potok.webp   # 169x300
vips copy "$Z" .png > potok.png                                                   # zapis na stdout
cat "$Z" | vips copy stdin potok2.jpg                                              # odczyt ze stdin
```

Przydatne w skryptach i usługach, które dostają obraz w strumieniu (bez pliku tymczasowego).

### Przepis 15. Kadrowanie, płótno, obrót o dowolny kąt, skala szarości (uruchomione)

```bash
vips extract_area sc.jpg wyc.jpg 100 100 400 300          # 400x300 — LEWO GÓRA SZEROKOŚĆ WYSOKOŚĆ
vips gravity sc.jpg ramka.jpg centre 1000 1000 --extend background --background "255 255 255"   # biała ramka do 1000x1000
vips rotate sc.jpg obr15.jpg 15 --background "255 255 255"   # 800x800 → 980x980 (płótno rośnie)
vips colourspace sc.jpg szary.jpg b-w                      # 1 pasmo
vips sharpen sc.jpg ostre.jpg --sigma 1.5
```

### Przepis 16. Statystyki obrazu i pułapka przecinka (uruchomione)

```bash
vips avg sc.jpg                  # 120,161279   ← w locale pl_PL przecinek
LC_NUMERIC=C vips avg sc.jpg     # 120.161279   ← do skryptów i porównań liczbowych
vips getpoint sc.jpg 10 10       # 137 148 80
vips stats sc.jpg staty.csv      # min, max, suma, …, średnia, odchylenie dla całości i każdego pasma
```

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `exiftool` | edycja pól EXIF/XMP/IPTC przed lub po vips (vips tylko zachowuje/usuwa bloki) |
| `oxipng`, `pngquant` | domknięcie PNG po `vips copy …png` |
| `rsvg-convert` | alternatywa do SVG; vips ma własny `svgload` z `dpi`/`scale` (przepis 8) |
| `magick`, `gmic` | efekty i kompozycje, których vips nie ma; potem duży eksport w vips |
| `darktable-cli`, `rawtherapee-cli` | RAW → TIFF 16-bit → vips (miniatury, WWW) |
| `realesrgan` | powiększenie AI małych zdjęć przed publikacją |
| `rembg` | usunięcie tła → `vips composite2` na nowym tle |
| `sharp` (Node) | ta sama biblioteka w aplikacjach JS |
| `xargs -P`, `parallel`, `fd -x` | wsady (przepis 10) |
| `ffmpeg` | klatki wideo do obróbki (`ffmpeg -i film.mp4 -vf fps=1 klatka_%04d.png`) i z powrotem |
| `bramka` | nie dotyczy (to nie narzędzie do kodu); skrypty wsadowe w Pythonie sprawdzaj `ruff` |

## 7. Wydajność

- Duże pliki: vips jest 1,8–2,8× szybszy od ImageMagick i zużywa 2–4× mniej pamięci (przepis 11).
- Wsady małych plików: równoległe procesy (`xargs -P 8`) z `VIPS_CONCURRENCY=1` — 100 zdjęć w ok. 2 s
  (przepis 10). Na współdzielonym serwerze (obciążenie bywa 10–60) nie przekraczaj `-P 8`–`16`.
- `vipsthumbnail`/`thumbnail` zawsze zamiast `resize`, gdy celem jest rozmiar w pikselach
  (zmniejszanie podczas dekodowania JPEG, WebP, PDF, SVG).
- Koszt formatów: JPEG najtańszy (0,11 s), AVIF/JXL/WebP 0,7–0,8 s, WebP `effort=6` i `lossless` ok. 2 s
  na zdjęcie 6,5 Mpx; AVIF `effort=2` ok. 0,26 s (przepis 4).
- Operacje z dostępem losowym na formatach bez kafelków (obrót dużego PNG) mogą dekompresować obraz do
  `$TMPDIR`; dla obrazów wielokrotnie używanych zapisz raz do `.v` lub TIFF kafelkowego.
- `--vips-profile` i `--vips-progress` pokazują, gdzie ginie czas w długiej operacji.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| miniatura większa niż oryginał | `-s 400` powiększa małe obrazy | `-s '400x400>'` lub `--size down` |
| zdjęcie z telefonu leży na boku po `vips copy`/`resize` | znacznik EXIF `Orientation` | `vipsthumbnail` (obraca sam) albo `vips autorot` przed obróbką |
| wynik ma zniekształcone proporcje | `'300x300!'` | bez `!`; do kwadratu `-m attention` |
| animacja zamieniła się w jedną klatkę | brak `[n=-1]` przy odczycie | `vips copy 'anim.gif[n=-1]' …` |
| `vips copy plik.cr3 …` — brak loadera | vips bez libraw | `darktable-cli`/`rawtherapee-cli` |
| znak wodny niewidoczny na ciemnym zdjęciu | `vips text --rgba` daje czarny tekst | `vips linear … "0 0 0 A" "255 255 255 0" --uchar` (przepis 6) |
| kolory wyblakłe po publikacji | `keep=none` usunął profil ICC z obrazu nie-sRGB | `keep=icc` albo najpierw `vips icc_transform … srgb` |
| skrypt liczy źle wynik `vips avg` | przecinek dziesiętny w locale pl_PL | `LC_NUMERIC=C vips avg …` |
| `-o` nie ma w pomocy `vipsthumbnail` | nowa nazwa opcji | `--path 'wzor_%s.jpg[Q=80]'` (`-o` nadal działa) |
| `extract_area` wycina nie ten fragment | argumenty to szerokość/wysokość, nie prawy-dolny róg | `LEWO GÓRA SZER WYS` |
| powłoka zgłasza `no matches found`/dziwne nazwy | nawiasy `[…]` bez cudzysłowu | zawsze `'wynik.webp[Q=80]'` |
| mało miejsca w `$TMPDIR` przy dużych PNG/TIFF | dekompresja na dysk | `df -h "$TMPDIR"`; kafelkowy TIFF lub `.v` jako format pośredni |
| `vipsedit: could not read VIPS header for zdjecie.jpg` | `vipsedit` działa tylko na plikach `.v` | zmiana DPI: `vips copy WE WY.jpg --xres 11.811 --yres 11.811` (piksele/mm; 11,811 = 300 dpi, sprawdzone `exiftool`: 299.999) |

## 9. Checklista

- [ ] `vipsheader` na wejściu (wymiary, pasma, `uchar`/`ushort`, orientacja, strony).
- [ ] Miniatury przez `vipsthumbnail`/`thumbnail` z `>` przy małych źródłach.
- [ ] Jawna jakość (`Q`) i format dopasowany do celu (AVIF/WebP do WWW, TIFF do druku, PNG do grafiki).
- [ ] Metadane: `keep=none` przed publikacją, `keep=icc` gdy profil nie jest sRGB.
- [ ] Nawiasy opcji w cudzysłowach; strony PDF od 0; `[n=-1]` dla animacji i wielu stron.
- [ ] Wsady: `xargs -P 8` + `VIPS_CONCURRENCY=1`, wyniki w `$TMPDIR` lub katalogu docelowym.
- [ ] Duże obrazy: miejsce w `$TMPDIR`, `/usr/bin/time` na próbce.
- [ ] Kontrola wyniku: `vipsheader`, liczba plików, obejrzenie kilku losowych.

## 10. Ścieżka nauki

1. **Podstawy (20 min).** Przepisy 1–2: nagłówek, miniatury, `--path`, modyfikatory `> < !`, `-m attention`.
2. **Formaty i metadane.** Przepisy 4–5: nawiasy opcji, porównanie JPEG/WebP/AVIF/JXL, `keep`.
3. **Kompozycja.** Przepisy 6–7, 15: tekst, znak wodny, stykówka, kadrowanie, płótno, obrót.
4. **Źródła specjalne.** Przepisy 3, 8, 9, 13: EXIF, PDF, SVG, CMYK, animacje.
5. **Skala.** Przepisy 10–12, 14: wsady równoległe, duże obrazy, kafelki, potoki; mierz `/usr/bin/time`.
6. **Zaawansowane.** Operacje z `vips -l` (np. `hist_equal`, `fwfft`, `morph`, `mapim`), format `.v`
   jako bufor pośredni, `--vips-profile`, łączenie z `exiftool`, `darktable-cli` i `sharp` w potokach
   produkcyjnych. Opis każdej operacji: `vips NAZWA` bez argumentów.

## 11. Licencja

libvips — GNU LGPL 2.1 lub nowsza. Wywoływanie jako osobny program nie nakłada ograniczeń na
przetwarzane obrazy ani na własny kod.
