---
name: cwebp
description: "Koduje PNG, JPEG, TIFF i PNM do WebP koderem cwebp z libwebp 1.5.0: stratnie (-q, -m 6, presety photo, drawing, icon, text, docelowy rozmiar -size, docelowa jakość -psnr), bezstratnie i prawie bezstratnie dla grafiki i zrzutów ekranu, z przezroczystością, przycinaniem i skalowaniem; domyślnie usuwa EXIF z GPS. Obok dwebp, webpinfo, webpmux, gif2webp i img2webp do dekodowania i animacji. Używaj zawsze, gdy pada „skonwertuj do WebP”, „zoptymalizuj obraz na stronę”, „grafika z przezroczystością do CMS”, „GIF na animowany WebP”, „obraz nie większy niż N KB”, także gdy użytkownik nie wymienia WebP. Najmniejsze pliki zdjęć daje avifenc, miniatury ze skalowaniem vips, zgodny JPEG cjpegli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0955
  program: cwebp
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.5.0"
---

# cwebp

Koder pojedynczego obrazu do WebP: stratnie (VP8, próbkowanie 4:2:0) albo bezstratnie (WebP
Lossless, osobny algorytm). WebP otwierają wszystkie współczesne przeglądarki, więc to bezpieczny
zapas obok AVIF; dla płaskiej grafiki tryb bezstratny bywa mniejszy niż stratny.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `cwebp`, `dwebp`, `webpinfo`, `webpmux`, `gif2webp`, `img2webp` w `/usr/bin` (pakiet `webp`) |
| wersja | `cwebp -version` → `1.5.0`, `libsharpyuv: 0.4.1` |
| wejście | PNG, JPEG, TIFF, PNM, WebP; **nie** GIF, AVIF, HEIC |
| pomoc | `cwebp -h` krótka, `cwebp -longhelp` pełna |

Kiedy co innego: najmniejsze pliki zdjęć — `avifenc`; miniatury ze skalowaniem i wsady — `vips`
(`'x.webp[Q=80]'`); zgodny JPEG — `cjpegli`; PNG bez zmiany formatu — `oxipng`, `pngquant`;
animowany GIF wysokiej jakości — `gifski`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-o PLIK` | plik wynikowy — **bez niego nic nie jest zapisywane** |
| `-q 0–100` | jakość stratna (domyślnie 75); w `-lossless` wysiłek |
| `-m 0–6` | metoda: 6 daje około 7% mniej za dwukrotny czas |
| `-preset photo\|picture\|drawing\|icon\|text` | musi być **pierwszą** opcją |
| `-size BAJTY`, `-psnr dB`, `-pass N` | cel rozmiaru albo jakości (kilka przebiegów) |
| `-sharp_yuv` | ostrzejsze kolorowe krawędzie, 1–2% większy plik |
| `-lossless`, `-z 0–9`, `-near_lossless 0–100`, `-exact` | bezstratnie; poziom; prawie bezstratnie; zachowaj RGB pod alfą 0 |
| `-alpha_q`, `-noalpha`, `-blend_alpha 0xRRGGBB` | jakość alfy; usuń alfę (czarne tło); spłaszcz na kolor |
| `-crop X Y W H`, `-resize W H` | przycięcie, potem skalowanie (`0` = proporcjonalnie) |
| `-metadata all\|none\|exif\|icc\|xmp` | domyślnie `none` |
| `-print_ssim`, `-print_psnr` | miary po kodowaniu (nie działają z `-quiet`) |
| `-quiet`, `-mt` | bez komunikatów; dwa wątki |

## Przepisy

### Zdjęcie na stronę i limit rozmiaru

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
cwebp -quiet -q 80 -m 6 -sharp_yuv z.jpg -o z.webp
webpinfo -summary z.webp | grep -E 'Width|Height'
cwebp -size 20000 -pass 6 z.jpg -o maly.webp 2>&1 | grep -o 'Output: *[0-9]* bytes'
# oczekiwane: Width: 640
# oczekiwane: Output:
```

`-size 20000` trafił w 19 636 B. Do serii o równej jakości niezależnie od treści użyj `-psnr 42`.
Tabele rozmiarów i czasów: `references/measurements-and-animations.md`.

### Bezstratna grafika z przezroczystością

```bash przepis
magick -size 300x200 radial-gradient:'#e0662a'-none -depth 8 logo.png
cwebp -quiet -lossless logo.png -o logo.webp
dwebp -quiet logo.webp -o powrot.png
magick compare -metric AE logo.png powrot.png null: 2>&1; echo
cwebp -quiet -q 80 -blend_alpha 0xffffff logo.png -o biale.webp
webpinfo biale.webp | grep -m1 Alpha
# oczekiwane: 0 (0)
# oczekiwane: Alpha: 0
```

WebP ma 8 bitów na kanał: 16-bitowy PNG po `-lossless` różni się w setkach pikseli, dlatego przed
kodowaniem zrób `magick … -depth 8`. `-noalpha` bez znanego tła zamienia przezroczystość w czerń;
przy jednolitym tle docelowym `-blend_alpha` w jego kolorze daje mniejszy plik.

### Metadane i prywatność

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
exiftool -q -overwrite_original -GPSLatitude=52.2297 -GPSLatitudeRef=N z.jpg
cwebp -quiet -q 80 z.jpg -o domyslnie.webp
cwebp -quiet -q 80 -metadata exif z.jpg -o z-exif.webp
echo "domyslnie: [$(exiftool -s3 -GPSLatitude domyslnie.webp)]"
echo "z exif: $(exiftool -s3 -GPSLatitude z-exif.webp)"
# oczekiwane: domyslnie: []
# oczekiwane: z exif: 52 deg 13'
```

Domyślnie cwebp usuwa EXIF, ICC i XMP. Profil kolorów zachowasz `-metadata icc`, bez EXIF.

### Animacja z GIF-a i pułapka wejścia GIF

```bash przepis
magick -size 100x100 xc:red xc:blue -loop 0 -delay 50 anim.gif
cwebp anim.gif -o x.webp 2>&1 | tail -1 || true
gif2webp -quiet anim.gif -o anim.webp
webpmux -info anim.webp | grep -E 'Number of frames'
# oczekiwane: Cannot read input picture file
# oczekiwane: Number of frames: 2
```

### Pułapka: brak `-o`

```bash przepis
magick -size 64x64 xc:gray szary.png
cwebp -q 80 szary.png 2>&1 | grep -o 'No output file specified'
find . -name '*.webp' | wc -l
# oczekiwane: No output file specified
# oczekiwane: 0
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot read input picture file 'x.gif'`, kod 1 | cwebp nie czyta GIF | `gif2webp`; pojedyncza klatka: `magick 'x.gif[0]' x.png` |
| `BAD_DIMENSION` | obraz powyżej 16 383 px | przeskaluj albo potnij |
| nie powstał żaden plik | brak `-o` | `-o wynik.webp` |
| „bezstratny” WebP różni się od PNG | źródło 16-bitowe | `magick … -depth 8` przed kodowaniem |
| czarne tło zamiast przezroczystości | `-noalpha` | `-blend_alpha 0xRRGGBB` albo zostaw alfę |
| animacja `-lossy` większa od GIF | stratny tryb na płaskiej grafice | domyślny bezstratny `gif2webp` |
| `-preset` bez efektu | nie był pierwszą opcją | `cwebp -preset photo -q 80 …` |
| brak wyników `-print_ssim` | razem z `-quiet` | usuń `-quiet` przy pomiarach |

## Pliki paczki

- `references/measurements-and-animations.md` — czytaj przy doborze `-q` i `-m` dla serii, kodowaniu dużych
  obrazów, animacjach z GIF-a lub klatek PNG oraz przygotowaniu wariantów do `srcset`.

## Powiązane programy

`avifenc`, `cjpegli`, `vips`, `magick`, `exiftool`, `gifski`, `oxipng`, `pngquant`, `ssimulacra2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cwebp` · danaco-id-0955 · plik `SKILL.md`
