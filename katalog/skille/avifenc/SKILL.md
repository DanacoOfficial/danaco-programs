---
name: avifenc
description: "avifenc/avifdec (libavif 1.3.0, koder aom 3.13.1) — kodowanie PNG, JPEG i Y4M do AVIF: najmniejsze zdjęcia na strony przy tej samej jakości (tu 36% mniej niż WebP), przezroczystość z osobną jakością alfy, 10/12 bit, animacje zamiast GIF (tu 4× mniejsze), siatki, docelowy rozmiar pliku (--target-size), metadane (EXIF z GPS przechodzi domyślnie!). Użyj, gdy pada „przekonwertuj zdjęcia do AVIF”, „najmniejszy plik obrazu na stronę”, „AVIF z przezroczystością zamiast PNG”, „animacja lżejsza niż GIF”, „obraz nie większy niż 20 KB”, „usuń GPS przed publikacją”. Masowe miniatury z EXIF-owym obrotem → vips/vipsthumbnail; najszersza zgodność → WebP (cwebp) lub JPEG; archiwum bezstratne zdjęć → PNG/JPEG XL (bezstratny AVIF bywa większy od PNG)."
license: AVIF (biblioteka libavif) — BSD-2-Clause. Koder AV1 aom — BSD + grant patentowy Alliance for Open Media — bez opłat licencyjnych, użycie komercyjne dozwolone.
---

# avifenc — kodowanie obrazów do AVIF

## 1. Do czego służy, kiedy sięgać, a kiedy nie

AVIF to obraz zakodowany kodekiem wideo AV1 w kontenerze HEIF. `avifenc` (libavif) koduje PNG, JPEG
i surowe klatki Y4M; `avifdec` dekoduje do PNG/JPEG i pokazuje budowę pliku (`--info`);
`avifgainmaputil` to eksperymentalne narzędzie do map wzmocnienia HDR. Na tym serwerze jedynym koderem
jest `aom` (dekodery: dav1d, libgav1, aom).

Zmierzone na zdjęciu 1920×1368 (JPEG 179 KB): AVIF `-q 60` — **27,6 KB** przy PSNR 45,46 dB,
WebP `-q 80` — 43,4 KB przy PSNR 45,28 dB, czyli AVIF ok. 36% mniejszy przy podobnej jakości.

Kiedy sięgać:
- zdjęcia i grafiki na strony, sklepy, aplikacje (`<picture>` z AVIF i zapasowym WebP/JPEG);
- obrazy z przezroczystością zamiast ciężkich PNG (PNG 195 KB → AVIF 11–14 KB w próbie);
- krótkie animacje zamiast GIF (3 klatki 400×300: GIF 193 KB, AVIF 50 KB);
- limit rozmiaru narzucony przez CMS lub specyfikację (`--target-size`).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| masowe miniatury ze skalowaniem, kadrowaniem, obrotem EXIF | `vipsthumbnail`/`vips` (skill `vips`) | vips koduje AVIF tym samym aom (`'x.avif[Q=60]'`: 26 KB, 0,20 s) i od razu skaluje; `avifenc` nie skaluje |
| najszersza zgodność (stare przeglądarki, e-mail, programy biurowe) | `cwebp`, JPEG (`vips … [Q=85]`), PNG | AVIF nie wszędzie się otworzy |
| archiwum bezstratne zdjęć | PNG, JPEG XL (`vips … .jxl[lossless]`) | bezstratny AVIF zdjęcia: 1,82 MB wobec PNG 1,48 MB |
| obróbka w kolejnych krokach | PNG/TIFF | AVIF tylko jako format dostawy |
| druk (CMYK, prepress) | TIFF/PDF | AVIF to format ekranowy |
| wejście w innym formacie (TIFF, WebP, RAW, HEIC) | najpierw `vips copy … .png` lub `darktable-cli` | `avifenc` czyta tylko PNG, JPEG, Y4M |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenia | `/usr/bin/avifenc`, `/usr/bin/avifdec`, `/usr/bin/avifgainmaputil` (pakiet `libavif-bin`) |
| Wersja | `avifenc --version` → `Version: 1.3.0 (dav1d [dec]:1.5.3, libgav1 [dec]:0.20.0, aom [enc/dec]:v3.13.1)`, `libyuv : available (1922)` |
| Wątki | domyślnie `-j all` → w logu `32 worker thread(s)` (serwer ma 32 rdzenie) |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, `"polecenie": "avifenc"`, dział `obraz` |
| Wywołanie z rejestru | `avifenc -q 60 -s 6 -j all zdjecie.jpg zdjecie.avif` |
| Materiały skilla | `references/dodatki.md` — parametry zaawansowane aom (`-a tune=ssim`, `sharpness`, `end-usage=q`…) i kodowanie klatki wideo przez Y4M |
| Odczyt AVIF na serwerze | `vips`/`vipsheader` (`heifload`), `magick identify`, `ffprobe` (`codec_name=av1`), `avifdec` |
| Zdjęcia do prób | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` |

## 3. Pliki tymczasowe i cache

`avifenc` i `avifdec` nie mają cache ani plików tymczasowych — zapisują tylko plik wyjściowy (domyślnie
nadpisują; `--no-overwrite` chroni istniejące). Pośrednie PNG (np. z `vips copy` albo `avifdec` do
kontroli jakości) bywają 10–50× większe od AVIF — trzymaj je w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`,
a w projekcie tylko źródła i wyniki. Wsady (przepis 11) z `xargs -P` piszą wiele plików naraz — kieruj
je do katalogu docelowego lub w `$TMPDIR`, nie do `~`.

## 4. Przegląd opcji

`avifenc [opcje] wejście.[jpg|jpeg|png|y4m] [więcej wejść…] wyjście.avif`

| Opcja | Znaczenie |
|---|---|
| `-q, --qcolor Q` | jakość koloru 0–100 (100 = bezstratnie) — główny regulator |
| `--qalpha Q` | jakość kanału alfa (100 = bezstratnie) |
| `-s, --speed S` | 0 (najwolniej, najlepiej) … 10; domyślnie 6 |
| `-j, --jobs J` | wątki (domyślnie `all`) |
| `-l, --lossless` | tryb bezstratny |
| `-d 8\|10\|12` | głębia wyjścia (PNG/JPEG) |
| `-y auto\|444\|422\|420\|400` | próbkowanie chrominancji; dla JPEG `auto` zachowuje format JPEG-a, `400` = szarość |
| `--sharpyuv` | ostrzejsza konwersja RGB→YUV420 |
| `-r full\|limited`, `--cicp P/T/M` | zakres i parametry koloru (CICP) |
| `--target-size B` | docelowy rozmiar w bajtach (kilka przebiegów, do 7× wolniej) |
| `-g MxN` | siatka z M×N obrazów (albo podział jednego) |
| `--fps V` (`--timescale`), `--duration D`, `-k N`, `--repetition-count N\|infinite` | animacje |
| `--exif`, `--xmp`, `--icc PLIK`; `--ignore-exif`, `--ignore-xmp`, `--ignore-icc` | metadane: dołącz / pomiń osadzone |
| `--irot 0..3`, `--imir 0\|1`, `--crop X,Y,W,H`, `--pasp H,V`, `--clli` | właściwości kontenera (obrót, lustro, kadr, proporcje, HDR) |
| `-p, --premultiply` | alfa zwielokrotniona |
| `--autotiling`, `--tilerowslog2`, `--tilecolslog2` | kafelkowanie (równoległe dekodowanie dużych obrazów) |
| `-a KLUCZ=WARTOŚĆ` (`c:`/`a:` dla koloru/alfy) | opcje aom, np. `tune=ssim` (zob. `references/dodatki.md`) |
| `--progressive`, `--layered` | eksperymentalne obrazy warstwowe |
| `--stdin` | klatki Y4M ze stdin |
| `--no-overwrite`, `-o PLIK` | nie nadpisuj; plik wyjściowy wprost |

`avifdec [opcje] wejście.avif wyjście.png|jpg`: `-i/--info` (budowa bez zapisu), `-d 8|16`, `-q` (dla
JPEG), `--png-compress 0..9`, `--index N` (klatka animacji), `-j`, `--ignore-icc`, `--size-limit`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/avif-proba"; mkdir -p "$P"; cd "$P"`; zdjęcia z
`/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (`z2.jpg` — 1920×1368, 179 KB; `zdjecie.jpg` —
zdjęcie lotnicze pól ryżowych 1920×3417, 2,1 MB, bardzo dużo drobnych detali).

### Przepis 1. Pierwsza konwersja i kontrola

```bash
avifenc -q 60 z2.jpg z2.avif          # Wrote AVIF: z2.avif → 27 328 B (z 178 883 B)
avifdec --info z2.avif | grep -E 'Resolution|Bit Depth|Format|Range'
vipsheader z2.avif                    # z2.avif: 1920x1368 uchar, 3 bands, srgb, heifload
```

Log `avifenc` pokazuje użyte ustawienia (`codec 'aom' speed [6], color quality [60 (Medium)] …,
32 worker thread(s)`) — czytaj go przy wątpliwościach.

### Przepis 2. Dobór jakości pomiarem, nie „na oko”

```bash
vips copy zdjecie.jpg zrodlo.png
for q in 40 50 60 70 80 90; do
  avifenc -q $q -s 6 zdjecie.jpg q$q.avif >/dev/null && avifdec q$q.avif q$q.png >/dev/null
  echo "q=$q $(stat -c %s q$q.avif) B PSNR=$(magick compare -metric PSNR zrodlo.png q$q.png null: 2>&1 | cut -d' ' -f1)"
done
```

| `-q` | Zdjęcie lotnicze (JPEG 2,15 MB) | PSNR |
|---|---|---|
| 40 | 644 290 B | 30,2 dB |
| 50 | 1 006 014 B | 33,3 dB |
| 60 | 1 404 099 B | 37,7 dB |
| 70 | 1 625 838 B | 39,7 dB |
| 80 | 1 853 414 B | 42,9 dB |
| 90 | 2 279 899 B | 46,6 dB — **większy niż źródłowy JPEG** |

Ten sam `-q 60` dał 27 KB dla zwykłego zdjęcia i 1,4 MB dla zdjęcia pełnego drobnej faktury — rozmiar
zależy od treści. Dobieraj `-q` na kilku reprezentatywnych zdjęciach serii; dla stron zwykle 55–70,
dla zdjęć wizerunkowych 75+. Ponowne kodowanie JPEG-a o wysokiej jakości do AVIF `-q 90` nie ma sensu.

### Przepis 3. Szybkość kodera: kiedy warto czekać

| `-s` (przy `-q 60`) | zdjęcie lotnicze | czas | `z2.jpg` | czas |
|---|---|---|---|---|
| 2 | 1 404 702 B | 4,96 s | 25 782 B | 1,21 s |
| 4 | 1 407 741 B | 1,30 s | 25 848 B | 0,56 s |
| 6 (domyślnie) | 1 404 099 B | 0,28 s | 27 328 B | 0,08 s |
| 8 / 10 | 1 395 304 / 1 385 374 B | 0,20 / 0,13 s | — / 28 863 B | — / 0,03 s |

Na zdjęciach `-s 4` daje co najwyżej ok. 6% mniejszy plik niż `-s 6`, kosztem 4–7× dłuższego kodowania;
na zdjęciu z bardzo drobną fakturą szybkość prawie nie zmienia rozmiaru. `-s 2`–`4` rezerwuj dla
pojedynczych, kluczowych obrazów; wsady — `-s 6`.

### Przepis 4. Wątki i równoległość na współdzielonym serwerze

```bash
for j in 1 4 8 all; do /usr/bin/time -f "j=$j %e s" avifenc -q 60 -s 6 -j $j zdjecie.jpg j.avif >/dev/null; done
# j=1 2,12 s   j=4 0,64 s   j=8 0,41 s   j=all 0,28 s (32 wątki)
```

Jedno duże zdjęcie: `-j all` najszybciej. Wiele zdjęć: kilka procesów z `-j 4` (przepis 11) — lepiej
wykorzystuje rdzenie i nie zajmuje całego serwera jednym zadaniem.

### Przepis 5. Przezroczystość

```bash
vips thumbnail z2.jpg m.v 600 && vips black maska.v 600 428 && vips draw_circle maska.v 255 300 214 200 --fill
vips bandjoin "m.v maska.v" alfa.png            # PNG RGBA 195 509 B
avifenc -q 60 --qalpha 60 alfa.png alfa-60.avif   # 11 384 B
avifenc -q 60 --qalpha 100 alfa.png alfa-100.avif # 14 448 B — bezstratna alfa, ostre krawędzie maski
```

Dla logotypów i wycięć z ostrymi krawędziami trzymaj `--qalpha 100` (lub wysoki); dla miękkich cieni
wystarczy ta sama jakość co kolor. Log pokazuje `Alpha : Not premultiplied` — `-p` włącza zwielokrotnienie.

### Przepis 6. Docelowy rozmiar pliku

```bash
avifenc --target-size 20000 z2.jpg t.avif
#  * Color total size: 19643 bytes … Wrote AVIF: t.avif → 19 918 B, 0,42 s (zamiast 0,08 s)
```

Koder próbuje kilku jakości i wybiera najwyższą, która mieści się w limicie. Używaj, gdy limit jest
twardy (CMS, marketplace, e-mail); w pozostałych przypadkach stała jakość (`-q`) daje przewidywalny wygląd.

### Przepis 7. Animacja zamiast GIF

```bash
i=0; for f in $(ls /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/*.jpg | head -3); do
  i=$((i+1)); vips thumbnail "$f" k$i.png 400 --height 300 --crop centre; done
avifenc --fps 2 --repetition-count infinite -q 60 k1.png k2.png k3.png anim.avif   # 50 276 B
avifdec --info anim.avif | grep -E 'timescales|frame \['
# 2 timescales per second, 1.50 seconds (3 timescales), 3 frames
magick k1.png k2.png k3.png -delay 50 -loop 0 anim.gif                              # 193 393 B
ffprobe -v error -show_entries stream=codec_name,nb_frames -of compact=p=0 anim.avif   # codec_name=av1|nb_frames=3|
```

Wszystkie klatki muszą mieć te same wymiary — inaczej `ERROR: Image sequence dimensions mismatch,
[400x300] vs [200x150]: inny.png` i kod 1. Animacje z wideo: klatki przez `ffmpeg … -pix_fmt yuv420p
klatki.y4m` i `avifenc --stdin` albo bezpośrednio plik Y4M (`references/dodatki.md`).

### Przepis 8. Metadane i prywatność

```bash
exiftool -q -overwrite_original -Artist="Danaco" -GPSLatitude=52.23 -GPSLatitudeRef=N z2.jpg   # (tylko do próby)
avifenc -q 60 z2.jpg meta.avif
avifdec --info meta.avif | grep -E 'ICC|Exif|XMP'   # ICC Profile: Present (3144 bytes), Exif Metadata: Present (176 bytes)
exiftool -GPSLatitude -Artist meta.avif             # GPS Latitude: 52 deg 13' 48.00" N / Artist: Danaco
avifenc -q 60 --ignore-exif z2.jpg nometa.avif      # Exif Metadata: Absent
```

**EXIF (z położeniem GPS) przechodzi do AVIF domyślnie.** Przed publikacją zdjęć z telefonów dodawaj
`--ignore-exif --ignore-xmp`; profil ICC zostaw (kolory), chyba że obraz jest już w sRGB i liczy się
każdy bajt.

### Przepis 9. Chrominancja, głębia, szarość

```bash
avifenc -q 60 -y 420 z2.jpg a.avif    # 27 328 B (dla JPEG to samo co auto)
avifenc -q 60 -y 444 z2.jpg b.avif    # 27 268 B
avifenc -q 60 -d 10 z2.jpg c.avif     # 26 708 B — 10 bit bywa nawet mniejszy (mniej pasm w gradientach)
avifenc -q 60 -y 420 --sharpyuv grafika.png d.avif   # ostrzejsze kolorowe krawędzie przy 420
```

Dla zdjęć z JPEG zostaw `auto` (pomoc: „For JPEG, auto honors the JPEG's internal format… For grayscale
PNG, auto defaults to 400. For all other cases, auto defaults to 444”). Dla grafik z tekstem i ostrymi
kolorowymi krawędziami zostaw 444 albo przy 420 dodaj `--sharpyuv`. `-d 10` pomaga przy
gładkich gradientach (niebo, tła).

### Przepis 10. Bezstratnie — kiedy to się nie opłaca

```bash
avifenc -l z2.png z2-l.avif      # 1 818 982 B (0,5 s)
ls -l z2.png                     # 1 482 452 B — PNG MNIEJSZY
```

Na zdjęciach bezstratny AVIF przegrywa z PNG; opłaca się raczej na grafikach z kanałem alfa i gładkimi
przejściami. Przed wyborem zmierz oba.

### Przepis 11. Wsad: katalog zdjęć na stronę

```bash
ls /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/*.jpg | head -24 > lista.txt     # 15 MB JPEG
mkdir -p avif
while read f; do avifenc -q 60 -s 6 "$f" "avif/$(basename "$f" .jpg).avif" >/dev/null; done < lista.txt   # 3,2 s
xargs -a lista.txt -P 8 -I{} sh -c 'avifenc -q 60 -s 6 -j 4 --ignore-exif "$1" "avif/$(basename "$1" .jpg).avif" >/dev/null' _ {}  # 1,1 s
du -sh avif      # 7,5 MB
```

`-P 8 × -j 4` = 32 wątki — przy obciążonym serwerze zmniejsz `-P` i dodaj `nice -n 10`. Gdy zdjęcia
trzeba też przeskalować, prościej `vipsthumbnail` (przepis 12).

### Przepis 12. Skalowanie i AVIF w jednym kroku — vips

```bash
vips copy z2.jpg 'v.avif[Q=60]'                                        # 26 430 B, 0,20 s
vipsthumbnail z2.jpg -s '1200x1200>' --path '%s-1200.avif[Q=60,keep=icc]'
```

vips używa tego samego kodera aom; `avifenc` wybierz, gdy potrzebujesz opcji, których vips nie ma
(`--target-size`, animacje, `--qalpha`, `-a` dla aom, właściwości kontenera).

### Przepis 13. Dekodowanie i obejrzenie w innych programach

```bash
avifdec z2.avif podglad.png                 # PNG do obejrzenia lub porównania
avifdec -q 90 z2.avif podglad.jpg           # JPEG (144 686 B)
avifdec --index 2 anim.avif klatka3.png     # trzecia klatka animacji: 400x300
magick identify z2.avif                     # z2.avif AVIF 1920x1368 … 8-bit sRGB
```

### Przepis 14. Obraz na stronę: `<picture>` z zapasem

```bash
avifenc -q 60 --ignore-exif hero.jpg hero.avif
cwebp -q 80 -metadata icc hero.jpg -o hero.webp
```

```html
<picture>
  <source srcset="hero.avif" type="image/avif">
  <source srcset="hero.webp" type="image/webp">
  <img src="hero.jpg" alt="Opis zdjęcia" width="1920" height="1368">
</picture>
```

Przeglądarka wybiera pierwszy obsługiwany format. Wymiary w `<img>` zapobiegają przesunięciom układu.

### Przepis 15. Siatka (grid) — duże obrazy w kafelkach

```bash
avifenc -g 2x2 -q 60 z2.jpg siatka.avif
# Preparing to encode a 2x2 grid (4 cells)... Single image input for a grid image. Attempting to split into 4 cells...
ls -l siatka.avif            # 24 802 B (zwykłe kodowanie: 27 328 B)
vipsheader siatka.avif       # 1920x1368 — dla odbiorcy to jeden obraz
```

Pojedynczy obraz dzielony jest na M×N równych kafli (wymiary muszą się dzielić równo), albo podajesz
M×N obrazów o identycznych wymiarach. Przydaje się przy panoramach i planach przekraczających limity
jednego kafla AV1.

### Przepis 16. Klatki z wideo przez Y4M i `--stdin`

```bash
ffmpeg -v error -f lavfi -i testsrc=size=640x360:rate=5 -t 2 -pix_fmt yuv420p -f yuv4mpegpipe - \
  | avifenc --stdin -q 50 --fps 5 wideo.avif                   # Wrote AVIF: wideo.avif → 8013 B
avifdec --info wideo.avif | grep frames    # 5 timescales per second, 2.00 seconds (10 timescales), 10 frames
```

Zamiast plików pośrednich PNG: `ffmpeg` przesyła klatki strumieniem, a głębia i próbkowanie przechodzą
z Y4M (`-d`/`-y` są wtedy ignorowane). Źródłem może być dowolny film: `ffmpeg -ss 5 -t 3 -i film.mp4
-vf fps=10,scale=480:-2 -pix_fmt yuv420p -f yuv4mpegpipe -`.

### Przepis 17. Obrót jako właściwość kontenera — różnie interpretowany

```bash
avifenc --irot 1 -q 60 z2.jpg obr.avif
vipsheader obr.avif              # obr.avif: 1368x1920 — vips stosuje obrót
avifdec obr.avif obr.png && vipsheader obr.png    # obr.png: 1920x1368 — avifdec zapisuje piksele bez obrotu
```

`--irot`/`--imir`/`--crop` nie zmieniają pikseli, tylko opis w kontenerze — każdy program może je
potraktować inaczej (sprawdzone: vips obraca, `avifdec` nie). Do publikacji obracaj piksele przed
kodowaniem (`vips rot`, `vips autorot`).

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `vips`, `vipsthumbnail` | skalowanie/kadr przed AVIF albo AVIF bezpośrednio (przepis 12); odczyt AVIF (`heifload`) |
| `cwebp` | zapasowy WebP do `<picture>` (przepis 14) |
| `exiftool` | kontrola metadanych po kodowaniu (przepis 8) |
| `magick` | porównanie jakości (`compare -metric PSNR`), GIF → klatki PNG |
| `ffmpeg`, `ffprobe` | klatki Y4M z wideo, kontrola strumienia `av1` |
| `fd`, `xargs -P` | wsady (przepis 11) |
| `lighthouse`, `sitespeed.io` | wpływ lżejszych obrazów na wydajność strony |
| `bramka` | nie dotyczy (to nie narzędzie do kodu) |

## 7. Wydajność

- Zdjęcie 1920×1368, `-s 6`, 32 wątki: 0,08 s; 1920×3417 z drobną fakturą: 0,28 s. `-s 2`: 1,2–5 s.
- `--target-size`: ok. 5× dłużej (kilka przebiegów).
- Wsad 24 zdjęć: szeregowo z `-j all` 3,2 s, `xargs -P 8` z `-j 4` 1,1 s.
- Pamięć: 137 MB przy zdjęciu 1920×3417 (`/usr/bin/time`); przy bardzo dużych obrazach (panoramy)
  `--autotiling` (domyślnie włączone, kafle kodowane i dekodowane równolegle) pomaga też przeglądarce.
- Najwięcej oszczędności daje dobór `-q` na reprezentatywnej próbce i `--ignore-exif`, nie najwolniejszy
  preset.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERROR: Image sequence dimensions mismatch, [400x300] vs [200x150]` (kod 1) | klatki animacji różnej wielkości | ujednolić (`vips thumbnail … --crop centre`) |
| AVIF większy niż źródłowy JPEG | zbyt wysokie `-q` na już skompresowanym JPEG-u, bardzo drobna faktura | niższe `-q` (60–70), pomiar PSNR (przepis 2) |
| bezstratny AVIF większy od PNG | zdjęcie w trybie `-l` | PNG/JPEG XL do archiwum, AVIF stratny do publikacji |
| opublikowane zdjęcie zawiera współrzędne GPS | EXIF przenoszony domyślnie | `--ignore-exif --ignore-xmp` |
| serwer przyciąga 100% CPU przy wsadzie | `-j all` w każdym z wielu procesów | `-j 4` na proces, ograniczone `-P`, `nice` |
| obraz obrócony w jednym programie, prosty w innym | `--irot`/`--imir` to metadane kontenera (vips je stosuje, `avifdec` nie — przepis 17) | obróć piksele wcześniej (`vips rot`/`autorot`) |
| `avifenc` nie czyta pliku TIFF/WebP/HEIC | obsługiwane tylko PNG, JPEG, Y4M | `vips copy wejście.tif pośredni.png` |
| ostre kolorowe krawędzie grafiki rozmyte | 4:2:0 | `-y 444` lub `--sharpyuv` |
| pasma w gładkich gradientach | 8 bit | `-d 10` |
| nadpisany plik docelowy | domyślne nadpisywanie | `--no-overwrite` |

## 9. Checklista

- [ ] Wejście PNG/JPEG/Y4M; skalowanie i kadr zrobione wcześniej (vips).
- [ ] `-q` dobrane pomiarem na próbce serii; `-s 6` do wsadów, `-s 4` dla kluczowych obrazów.
- [ ] Metadane: `--ignore-exif --ignore-xmp` dla zdjęć publicznych; ICC zostawione.
- [ ] Alfa: `--qalpha` dopasowana do krawędzi; animacje: równe wymiary klatek.
- [ ] Kontrola: `avifdec --info`, podgląd `avifdec … .png`, PSNR przy zmianie ustawień.
- [ ] Zapas WebP/JPEG w `<picture>` dla starszych odbiorców.
- [ ] Wsady z ograniczoną równoległością; pliki pośrednie w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Podstawy (15 min).** Przepisy 1, 13: kodowanie, odczyt, `--info`.
2. **Jakość i rozmiar.** Przepisy 2–3, 6: pomiar PSNR, szybkość, limit rozmiaru.
3. **Specjalne treści.** Przepisy 5, 7, 9–10: alfa, animacje, chrominancja i głębia, bezstratnie.
4. **Publikacja.** Przepisy 8, 14: prywatność metadanych, `<picture>` z zapasowymi formatami.
5. **Skala.** Przepisy 4, 11–12: wątki, wsady, vips jako szybsza droga dla miniatur.
6. **Zaawansowane.** `references/dodatki.md`: `-a tune=ssim`, `sharpness`, `end-usage=q`,
   `film-grain-table`, klatki Y4M z wideo; `--cicp`/`--clli` i `avifgainmaputil` dla HDR.

## 11. Licencja

libavif — BSD-2-Clause; aom — BSD-2-Clause z grantem patentowym Alliance for Open Media. Format AVIF
jest wolny od opłat licencyjnych, także w użyciu komercyjnym.
