---
name: cwebp
description: "cwebp z libwebp 1.5.0 (pakiet Ubuntu `webp`) — koduje PNG, JPEG, TIFF, PNM i WebP do WebP stratnie (`-q`, `-m`, presety photo/drawing/icon/text, cel rozmiaru `-size`, cel jakości `-psnr`) albo bezstratnie (`-lossless`, `-z`, `-near_lossless`), z przezroczystością (`-alpha_q`, `-exact`, `-blend_alpha`, `-noalpha`), przycinaniem i skalowaniem, kontrolą metadanych (domyślnie usuwa EXIF z GPS). Obok: dwebp (dekodowanie), webpinfo, webpmux, gif2webp i img2webp (animacje). Sięgaj po ten skill przy „skonwertuj do WebP”, „zoptymalizuj obraz na stronę”, „zmniejsz zdjęcie zachowując jakość”, „grafika z przezroczystością do CMS”, „GIF na animowany WebP”, „obraz nie większy niż N KB”. Najmniejsze pliki zdjęć daje AVIF (avifenc), WebP — szybsze kodowanie i szersza obsługa."
license: "WebP (libwebp, Google): BSD-3-Clause — bez ograniczeń użycia komercyjnego."
---

# cwebp (libwebp 1.5.0) — obrazy WebP na strony i do CMS

`cwebp` koduje pojedynczy obraz do WebP: stratnie (VP8, jak klatka wideo) albo bezstratnie (WebP
Lossless, osobny algorytm). Na serwerze Danaco narzędzia pochodzą z pakietu systemowego `webp`
(libwebp 1.5.0, libsharpyuv 0.4.1) i działają bez okna.

## 1. Do czego służy i kiedy go używać

- **Zdjęcia na stronę**: `-q 75–85 -m 6` — zdjęcie 1200×1198 z JPEG 215 KB zeszło do 96 KB przy
  SSIM 0,977 (przepisy 1, 13).
- **Budżet rozmiaru**: `-size BAJTY` (np. miniatury do 60 KB) albo `-psnr dB` — cwebp sam dobiera jakość.
- **Grafika, zrzuty ekranu, logo**: `-lossless` — zrzut interfejsu z PNG 6,7 KB do 1 KB, logo z cieniem
  z 46,6 KB do 7,3 KB (przepis 5).
- **Przezroczystość**: kanał alfa w trybie stratnym i bezstratnym, osobna jakość alfy, spłaszczenie na tło.
- **Animacje**: `gif2webp` (GIF → WebP), `img2webp` (klatki PNG → animowany WebP); `webpmux` do podglądu
  i edycji kontenera.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Najmniejszy plik zdjęcia (nowoczesne przeglądarki) | `avifenc` (libavif 1.3.0) — w próbie 68 KB wobec 96 KB WebP |
| Odbiorca wymaga JPEG (poczta, stare systemy) | `jpegoptim`, `magick -quality` |
| Kompresja PNG bez zmiany formatu | `oxipng` (bezstratnie), `pngquant` (paleta) |
| Animowany GIF wysokiej jakości | `gifski` |
| Wideo zamiast animacji | `ffmpeg` (MP4/WebM) |
| Skalowanie, kadrowanie, znak wodny przed kodowaniem | `magick`, `vips` (cwebp ma tylko proste `-crop`/`-resize`) |
| Wejście GIF/AVIF/HEIC do cwebp | nie obsługuje — `gif2webp` albo najpierw `magick … png:-` |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenia | `/usr/bin/cwebp`, `dwebp`, `webpinfo`, `webpmux`, `gif2webp`, `img2webp`, `vwebp` (przeglądarka okienkowa — bez ekranu bezużyteczna) |
| Pakiet | `webp` (Ubuntu), `cwebp -version` → `1.5.0`, `libsharpyuv: 0.4.1` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, wpis `cwebp` (sciezka `/usr/bin/cwebp`); wywołanie: `cwebp -q 80 -m 6 -sharp_yuv zdjecie.jpg -o zdjecie.webp` |
| Konfiguracja | brak — tylko opcje |
| Pomoc | `cwebp -h` (krótka), `cwebp -longhelp` (pełna); `dwebp -h`, `webpmux -h` |
| Towarzyszące | `magick` 7.1.2 (przygotowanie wejścia, porównania), `exiftool` 13.50 (metadane), `avifenc`, `jpegoptim`, `oxipng`, `pngquant` |

## 3. Pliki tymczasowe i pamięć podręczna

- Narzędzia WebP nie mają konfiguracji ani pamięci podręcznej; piszą tylko plik z `-o`.
- **Bez `-o` cwebp nic nie zapisuje**: `No output file specified (no -o flag). Encoding will be performed,
  but its results discarded.` — przydatne do samej statystyki, pułapka w skryptach.
- Pośrednie PNG (np. z `magick` przy wejściu GIF/HEIC) twórz w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`)
  albo przekazuj potokiem do pliku tymczasowego; wynikowe `.webp` zapisuj obok źródeł w katalogu projektu
  (np. `public/img`). Oryginałów nie nadpisuj.

## 4. Przegląd opcji i podkomend

| Opcja cwebp | Działanie (z `-longhelp` 1.5.0) |
|---|---|
| `-q 0–100` | jakość stratna, domyślnie 75; w trybie `-lossless` — wysiłek kompresji |
| `-m 0–6` | metoda: wolniej = mniejszy plik (domyślnie 4) |
| `-preset default\|photo\|picture\|drawing\|icon\|text` | zestaw ustawień — musi być **pierwszą** opcją |
| `-size BAJTY`, `-psnr dB`, `-pass 1–10`, `-qrange MIN MAX` | cel rozmiaru lub jakości (wielokrotne przebiegi) |
| `-sharp_yuv` | dokładniejsza konwersja RGB→YUV (ostrzejsze kolorowe krawędzie, wolniej) |
| `-sns`, `-f`, `-sharpness`, `-strong`, `-segments`, `-af` | kształtowanie szumu i filtr deblokujący |
| `-lossless`, `-z 0–9`, `-near_lossless 0–100`, `-exact` | bezstratnie; poziom `-z` (preset bezstratny); prawie bezstratnie; zachowaj RGB w przezroczystych pikselach |
| `-alpha_q 0–100`, `-alpha_method 0–1`, `-alpha_filter none\|fast\|best` | jakość i kompresja kanału alfa |
| `-noalpha`, `-blend_alpha 0xRRGGBB` | usuń alfę / zmieszaj z tłem |
| `-crop X Y W H`, `-resize W H` | przycięcie, potem skalowanie (`0` = proporcjonalnie) |
| `-metadata all\|none\|exif\|icc\|xmp` | kopiowanie metadanych (domyślnie `none`) |
| `-mt`, `-low_memory` | wątki; mniej pamięci kosztem czasu |
| `-print_psnr`, `-print_ssim`, `-print_lsim` | miary jakości po kodowaniu (SSIM w dB) |
| `-quiet`, `-short`, `-v`, `-progress` | ilość komunikatów |
| `-hint photo\|picture\|graph`, `-jpeg_like`, `-pre` | podpowiedzi i opcje eksperymentalne |

Pozostałe narzędzia: `dwebp PLIK.webp -o PLIK.png` (też `-pam`, `-ppm`, `-tiff`); `webpinfo [-summary]`;
`webpmux -info | -get frame N | -set exif/icc/xmp PLIK | -strip …`; `gif2webp [-lossy -q N] [-mixed]`;
`img2webp [-loop N] [-lossy|-lossless] [-q N] [-d MS] klatki… -o anim.webp`.

Kody wyjścia: `0` — sukces; `1` — błąd (np. `Error! Could not process file ui.gif` przy wejściu GIF,
`BAD_DIMENSION` przy obrazie szerszym niż 16 383 px).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/cwebp` (load average 8–12) na zdjęciu `foto.jpg` (1200×1198, JPEG 215 264 B),
logo z cieniem i przezroczystością (`logo.png`, 632×332) i zrzucie interfejsu (`ekran.png`, 640×360).

### Przepis 1. Zdjęcie: jakość, metoda, sharp_yuv

```bash
for o in "-q 50" "-q 75" "-q 80" "-q 90" "-q 80 -m 6" "-q 80 -m 6 -sharp_yuv" "-preset photo -q 80"; do
  cwebp -quiet $o foto.jpg -o f.webp; printf "%-26s %s B\n" "$o" $(stat -c %s f.webp)
done
```

| Opcje | Rozmiar | Czas |
|---|---|---|
| `-q 50` | 53 912 B | 0,08 s |
| `-q 75` (domyślna jakość) | 78 700 B | 0,08 s |
| `-q 80` | 102 486 B | 0,09 s |
| `-q 90` | 177 744 B | 0,09 s |
| `-q 80 -m 6` | 95 534 B | 0,16 s |
| `-q 80 -m 6 -sharp_yuv` (wywołanie z rejestru) | 97 092 B | 0,22 s |
| `-preset photo -q 80` | 98 664 B | 0,10 s |

`-m 6` daje ok. 7% mniejszy plik za dwukrotny czas — przy stronach budowanych raz zawsze się opłaca.
`-sharp_yuv` dodaje 1–2% rozmiaru, poprawia ostrość kolorowych krawędzi (napisy, logotypy na zdjęciu).

### Przepis 2. Miary jakości z samego cwebp

```bash
cwebp -q 80 -print_ssim foto.jpg -o f.webp 2>&1 | tail -1     # SSIM: … Total:14.54
cwebp -q 80 -print_psnr foto.jpg -o f.webp 2>&1 | tail -1     # PSNR: … Total:40.28
```

| `-q` | SSIM Total (dB) | PSNR Total (dB) |
|---|---|---|
| 50 | 11,93 | 36,84 |
| 75 | 13,36 | 38,82 |
| 80 | 14,54 | 40,28 |
| 90 | 17,64 | 44,09 |

cwebp podaje SSIM w decybelach: `−10·log10(1 − SSIM)`, więc 14,54 dB to SSIM ≈ 0,965. Do porównań między
formatami używaj jednej miary spoza kodera (przepis 13). Opcje `-print_*` nie działają razem z `-quiet`.

### Przepis 3. Budżet rozmiaru albo jakości

```bash
cwebp -size 60000 -pass 6 foto.jpg -o s.webp     # Output: 59854 bytes … All-PSNR 40.16 dB
cwebp -psnr 42 foto.jpg -o p.webp                # Output: 82906 bytes … All-PSNR 41.94 dB
```

`-size` trafił w 59 854 B (limit 60 000), `-psnr 42` dobrał jakość do 41,94 dB przy 82,9 KB. Przydatne
do miniatur o sztywnym limicie i do serii zdjęć o równej jakości niezależnie od treści.

### Przepis 4. Przycięcie i skalowanie w jednym kroku

```bash
cwebp -quiet -q 80 -resize 600 0 foto.jpg -o r.webp && webpinfo r.webp | grep -m1 Width    # Width: 600
cwebp -quiet -q 80 -crop 300 300 600 600 foto.jpg -o c.webp && magick identify c.webp      # 600x600
```

`-resize W 0` zachowuje proporcje; przycięcie wykonuje się przed skalowaniem. Do trudniejszych kadrów
(inteligentny wybór fragmentu, wyostrzenie po skalowaniu) użyj `magick`/`vips` i dopiero potem cwebp.

### Przepis 5. Grafika i zrzuty ekranu bezstratnie

```bash
for f in ekran.png logo.png; do for o in "-lossless" "-lossless -z 9" "-near_lossless 60" "-q 80"; do
  cwebp -quiet $o $f -o o.webp; printf "%s %-18s %s B\n" $f "$o" $(stat -c %s o.webp); done; done
```

| Plik (PNG) | `-lossless` | `-lossless -z 9` | `-near_lossless 60` | `-q 80` (stratnie) |
|---|---|---|---|---|
| `ekran.png` (6 734 B) | 986 B | 988 B | 986 B | 2 066 B |
| `logo.png` (46 594 B) | 7 664 B | 7 340 B | 7 114 B | 7 196 B |

Dla płaskiej grafiki bezstratny WebP jest mniejszy od stratnego i od PNG. `-near_lossless` lekko
modyfikuje piksele, ale często daje najmniejszy plik bez widocznych zmian.

### Przepis 6. Czy „bezstratnie” znaczy identycznie

```bash
cwebp -quiet -lossless ekran.png -o l.webp && dwebp -quiet l.webp -o l.png
magick compare -metric AE ekran.png l.png null:              # 709 różnych pikseli!
magick identify -format '%z bit\n' ekran.png                 # 16 bit
magick ekran.png -depth 8 ekran8.png && cwebp -quiet -lossless ekran8.png -o e8.webp && dwebp -quiet e8.webp -o e8.png
magick compare -metric AE ekran8.png e8.png null:            # 0
```

WebP ma 8 bitów na kanał: 16-bitowy PNG (np. z `magick` bez `-depth 8`) traci precyzję, więc wynik różni się
w kilkuset pikselach. Z 8-bitowego źródła `-lossless` daje obraz identyczny (0 różnic), także z kanałem alfa.
`-exact` zachowuje wartości RGB pod w pełni przezroczystymi pikselami — ważne tylko, gdy ktoś potem używa
tych kolorów (np. maski, dalsza obróbka).

### Przepis 7. Przezroczystość w trybie stratnym

```bash
for o in "-q 80" "-q 80 -alpha_q 50" "-q 80 -noalpha" "-q 80 -blend_alpha 0xffffff"; do
  cwebp -quiet $o logo8.png -o a.webp; printf "%-28s %s B  %s\n" "$o" $(stat -c %s a.webp) "$(webpinfo a.webp | grep -m1 Alpha)"
done
```

Wynik: `-q 80` 7 214 B z alfą; `-alpha_q 50` 5 378 B (mniej dokładna krawędź cienia); `-noalpha` 4 448 B,
narożnik `srgb(0,0,0)` — przezroczystość zamieniła się w czerń; `-blend_alpha 0xffffff` 4 966 B, narożnik
`srgb(255,255,255)`. Gdy tło docelowe jest znane i jednolite, `-blend_alpha` w jego kolorze daje mniejszy
plik bez kanału alfa; `-noalpha` bez tła psuje wygląd.

### Przepis 8. Metadane i prywatność (GPS)

```bash
cp foto.jpg exif.jpg && exiftool -q -overwrite_original -Artist='Fotograf Danaco' -GPSLatitude=52.2297 \
  -GPSLatitudeRef=N -GPSLongitude=21.0122 -GPSLongitudeRef=E exif.jpg
cwebp -quiet -q 80 exif.jpg -o m.webp;                 exiftool -s3 -GPSPosition m.webp   # (puste)
cwebp -quiet -q 80 -metadata exif exif.jpg -o m.webp;  exiftool -s3 -GPSPosition m.webp   # 52 deg 13' 46.92" N, 21 deg 0' 43.92" E
```

Domyślnie cwebp **usuwa** EXIF, ICC i XMP — współrzędne GPS z telefonu nie trafią na stronę. `-metadata exif`
albo `all` przenosi je razem z autorem; profil kolorów zachowasz `-metadata icc` (bez EXIF).

### Przepis 9. Animacje: GIF → WebP

```bash
gif2webp -quiet ui.gif -o ui-bezstr.webp                 # 37 844 B GIF → 19 212 B
gif2webp -quiet -lossy -q 75 ui.gif -o ui-stratny.webp   # 42 566 B (!)
webpmux -info ui-bezstr.webp | head -6
```

Animacja interfejsu (40 klatek 640×360, GIF z gifski) po bezstratnym przepakowaniu ma połowę rozmiaru,
a wersja `-lossy` jest **większa** od GIF-a — dla płaskiej grafiki zostaw tryb domyślny (bezstratny),
`-lossy` tylko dla animacji fotograficznych. `webpmux -info`: `Canvas size: 640 x 360`, `Features present:
animation transparency`, `Loop Count : 0`, `Number of frames: 40`, dla każdej klatki czas (`duration 100`).

### Przepis 10. Animacja z klatek PNG

```bash
img2webp -loop 0 -lossy -q 80 -d 100 $(cat klatki.txt) -o ui-anim.webp
webpmux -info ui-anim.webp | grep -E 'frames|Loop'
```

Wynik: `output file: ui-anim.webp [40 frames, 25312 bytes]`, `Loop Count : 0`, `Number of frames: 40`.
`-d` to czas klatki w milisekundach (tu 100 ms = 10 kl/s); opcje `-lossy`/`-lossless` i `-q` można zmieniać
między klatkami, podając je przed nazwą pliku.

### Przepis 11. Dekodowanie i podgląd parametrów

```bash
webpinfo -summary f.webp          # File size: 177744, Chunk VP8 …, Width: 1200, Height: 1198
dwebp f.webp -o f.png             # Saved file f.png
```

`webpinfo` rozpoznaje stratny (`VP8`) i bezstratny (`VP8L`) strumień, alfę i animację; `dwebp` dekoduje
do PNG (albo `-pam`, `-ppm`, `-tiff`) — potrzebne do porównań i do narzędzi, które nie czytają WebP.

### Przepis 12. Partia zdjęć równolegle, bez nadpisywania aktualnych wyników

```bash
mkdir -p wyj
find partia -name '*.jpg' -print0 | xargs -0 -P4 -I{} sh -c \
  'o=wyj/$(basename "{}" .jpg).webp; if [ ! -e "$o" ] || [ "{}" -nt "$o" ]; then cwebp -quiet -q 80 -m 6 "{}" -o "$o"; fi'
```

Wynik: 6 zdjęć w 0,34 s (4 procesy). Plik jest kodowany tylko, gdy wynik nie istnieje albo źródło jest nowsze —
powtórne uruchomienie po dodaniu kilku zdjęć przerabia tylko je.

### Przepis 13. WebP, AVIF czy JPEG — ta sama miara

```bash
avifenc -q 60 -s 6 -j 4 foto.jpg f.avif
cp foto.jpg j.jpg && jpegoptim -q --max=80 --strip-all j.jpg
cwebp -quiet -q 80 -m 6 foto.jpg -o w.webp
for f in f.avif j.jpg w.webp; do magick $f t.png; echo "$f $(magick compare -metric SSIM foto.jpg t.png null: 2>&1)"; done
```

| Wariant | Rozmiar | SSIM (1 − wartość w nawiasie `magick compare`) |
|---|---|---|
| AVIF `-q 60 -s 6` | 68 413 B | 0,979 |
| WebP `-q 80 -m 6` | 95 534 B | 0,977 |
| JPEG `jpegoptim --max=80` | 190 366 B | 0,991 |

ImageMagick 7.1.2 z `-metric SSIM` wypisuje w nawiasie **1 − SSIM** (np. `(0.0227)`). Przy zbliżonej jakości
AVIF był o 28% mniejszy od WebP, a WebP o połowę mniejszy od JPEG — do `<picture>` warto przygotować AVIF
i WebP z JPEG-iem jako zapasem.

### Przepis 14. Duże obrazy: wątki i pamięć

```bash
for o in "-q 80" "-q 80 -mt" "-q 80 -m 6 -mt" "-q 80 -low_memory" "-lossless -mt"; do
  /usr/bin/time -f "%e s %M KB" cwebp -quiet $o duze.jpg -o d.webp; stat -c '%s B' d.webp; done
```

| Opcje (zdjęcie 4800×4792) | Rozmiar | Czas, pamięć |
|---|---|---|
| `-q 80` | 480 262 B | 1,13 s, 108 MB |
| `-q 80 -mt` | 480 262 B | 1,05 s |
| `-q 80 -m 6 -mt` | 474 148 B | 1,45 s |
| `-q 80 -low_memory` | 481 894 B | 2,05 s, 108 MB |
| `-lossless -mt` | 6 295 422 B | 7,05 s, 438 MB |

`-mt` przyspiesza niewiele (kodowanie stratne dzieli się na 2 wątki); `-low_memory` na tym obrazie nie
zmniejszył pamięci, a wydłużył czas. Zdjęć nie koduj bezstratnie — 6,3 MB zamiast 0,48 MB.

### Przepis 15. Warianty szerokości do `srcset` i `<picture>`

```bash
for w in 480 960 1200; do cwebp -quiet -q 80 -m 6 -resize $w 0 foto.jpg -o foto-$w.webp; done
ls -la foto-*.webp          # 20 184 B, 57 730 B, 95 534 B
```

```html
<picture>
  <source type="image/avif" srcset="foto-480.avif 480w, foto-960.avif 960w, foto-1200.avif 1200w">
  <source type="image/webp" srcset="foto-480.webp 480w, foto-960.webp 960w, foto-1200.webp 1200w">
  <img src="foto-960.jpg" width="1200" height="1198" alt="Opis zdjęcia" loading="lazy"
       sizes="(max-width: 600px) 100vw, 960px">
</picture>
```

Wersja 480 px waży 21% pełnej — telefon pobiera ją zamiast 95 KB. Warianty AVIF buduje `avifenc`
(przepis 13), zapasowy JPEG `jpegoptim`; `width`/`height` w `<img>` zapobiegają przesunięciom układu.

### Przepis 16. Klatka z animowanego WebP — tylko zmieniony fragment

```bash
webpmux -get frame 5 ui-bezstr.webp -o klatka5.webp     # Saved file klatka5.webp (396 bytes)
webpinfo klatka5.webp | grep -E 'Width|Height'           # Width: 58, Height: 70
```

Klatki animacji z `gif2webp`/`img2webp` przechowują tylko prostokąt, który się zmienił (z przesunięciem
w kanwie 640×360), więc wyjęta klatka ma 58×70 px, a nie pełny kadr. Pełne klatki daje dekodowanie całej
animacji: `magick ui-bezstr.webp -coalesce kl5/k-%02d.png` zapisało 40 plików 640×360.

## 6. Integracja z innymi programami serwera

- **`magick`/`vips`**: przygotowanie wejścia (skalowanie z wyostrzeniem, konwersja GIF/HEIC/AVIF/16-bit PNG
  do 8-bitowego PNG), porównania (`compare -metric AE/SSIM`).
- **`exiftool`**: kontrola metadanych po konwersji (GPS, autor, profil ICC).
- **`avifenc`**: druga wersja zdjęć do `<picture>`; **`jpegoptim`**: zapasowy JPEG.
- **`gifski`**: GIF wysokiej jakości; `gif2webp` przepakuje go do WebP (przepis 9).
- **`oxipng`/`pngquant`**: gdy odbiorca wymaga PNG.
- **Budowanie stron** (Astro, Next, WordPress przez `wp-cli`): cwebp w skrypcie budowania albo haku
  generującym warianty obrazów; wyniki do katalogu zasobów projektu.
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026) | Wynik |
|---|---|
| zdjęcie 1,4 Mpx, `-q 80` | 0,09 s; z `-m 6` 0,16 s |
| zdjęcie 23 Mpx, `-q 80` / `-m 6 -mt` | 1,1 s / 1,45 s, ok. 108 MB RAM |
| zdjęcie 23 Mpx, `-lossless -mt` | 7,05 s, 438 MB |
| 6 zdjęć 1,4 Mpx, `xargs -P4` | 0,34 s |

- Najwięcej daje równoległość na poziomie plików (`xargs -P`), nie `-mt`.
- `-m 6` i `-sharp_yuv` podwajają czas przy małym zysku rozmiaru — w budowaniu stron opłaca się, w podglądach
  na żywo nie.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error! Could not process file ui.gif` / `Cannot read input picture file`, kod 1 | wejście GIF (albo animowany WebP/PNG) | `gif2webp`; dla pojedynczej klatki `magick 'x.gif[0]' png:-` do pliku |
| `BAD_DIMENSION … Maximum width and height allowed is 16383 pixels` | obraz większy niż 16 383 px | przeskaluj albo potnij (`magick -crop`) |
| Nie powstał żaden plik | brak `-o` | dodaj `-o wynik.webp` |
| Przezroczyste tło zrobiło się czarne | `-noalpha` | `-blend_alpha 0xRRGGBB` z kolorem tła albo zostaw alfę |
| „Bezstratny” WebP różni się od PNG | 16-bitowe źródło (WebP ma 8 bitów) | `magick … -depth 8` przed kodowaniem |
| Na stronie pojawia się GPS/autor zdjęcia | `-metadata exif/all` | domyślne `-metadata none` albo `-metadata icc` |
| Animacja `-lossy` większa od GIF | stratny tryb na płaskiej grafice | domyślny (bezstratny) `gif2webp` |
| `-preset` nie działa zgodnie z oczekiwaniem | `-preset` nie był pierwszą opcją | `-preset` na początku, potem pozostałe |
| Brak wyników `-print_ssim` | użyto `-quiet` | usuń `-quiet` przy pomiarach |

## 9. Checklista

- [ ] Źródło 8-bitowe (PNG z `-depth 8`), w obsługiwanym formacie; animacje przez `gif2webp`/`img2webp`.
- [ ] Zdjęcia stratnie (`-q 75–85 -m 6`), grafika i zrzuty `-lossless` albo `-near_lossless`.
- [ ] Rozmiar docelowy sprawdzony (`stat`), jakość zmierzona (`-print_ssim` albo `magick compare`).
- [ ] Przezroczystość: alfa zachowana albo `-blend_alpha` w kolorze tła.
- [ ] Metadane: domyślnie usunięte; ICC tylko świadomie (`-metadata icc`).
- [ ] Partie przez `xargs -P`, bez nadpisywania aktualnych wyników, oryginały nietknięte.
- [ ] Dla `<picture>`: AVIF + WebP + zapasowy JPEG/PNG.

## 10. Ścieżka nauki

1. **Pierwsze konwersje.** Przepisy 1–2: seria `-q` na własnym zdjęciu, rozmiary i SSIM w dB; przelicz SSIM
   na skalę 0–1.
2. **Budżety.** Przepis 3: miniatury do 30 KB (`-size`) i seria o równej jakości (`-psnr`).
3. **Grafika i alfa.** Przepisy 5–7: bezstratnie kontra stratnie na logo i zrzucie, pułapka 16 bitów,
   opcje alfy.
4. **Prywatność i kolor.** Przepis 8: EXIF z GPS, `-metadata icc` dla zdjęć z profilem.
5. **Animacje.** Przepisy 9–10: GIF → WebP, klatki → WebP, kontrola `webpmux -info`.
6. **Produkcja.** Przepisy 12–14: skrypt partii dla katalogu strony, porównanie z AVIF i JPEG, dobór opcji
   pod czas budowania; wynik jako trzy warianty do `<picture>`.

## 11. Licencja

libwebp i narzędzia (cwebp, dwebp, webpmux, gif2webp, img2webp, webpinfo) — licencja BSD-3-Clause według
`/usr/share/doc/webp/copyright` (pakiet systemowy `webp`; część plików pomocniczych w tym pliku ma licencję
Apache-2.0). Format WebP bez opłat licencyjnych.
