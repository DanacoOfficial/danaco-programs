---
name: magick
description: "Obrabia obrazy rastrowe ImageMagick 7: konwersja formatów, skalowanie, kadrowanie, tekst i znaki wodne, kompozycje warstw, mogrify do wsadów, montage, compare, CMYK przez profile ICC, a z delegatem z paczki także JPEG XL; gotowe skrypty do responsywnych obrazów na stronę z jakością dobieraną metryką SSIMULACRA2, grafik social media z kontrolą kontrastu, mockupu w perspektywie i audytu plików przed publikacją. Używaj zawsze, gdy pada skonwertuj, zmniejsz, przytnij, dodaj napis lub logo, znak wodny, miniatury, arkusz podglądów, porównaj dwa obrazy, CMYK do druku, usuń GPS i metadane, grafika na Facebook lub Instagram, mockup logo na ścianie, a także gdy łańcuch potrzebuje kompozycji przed koderem (cwebp, avifenc, cjxl, oxipng). Bardzo duże obrazy i szybkie wsady miniatur oddaj vips."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0976"
  program: "magick"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "7.1.2-18 Q16"
---

# magick

ImageMagick to kombajn do rastrów: każda operacja z wiersza poleceń, łańcuchowo, od lewej do prawej.
Najmocniejszy tam, gdzie trzeba coś złożyć: tekst, logo, gradient, maska, cień, arkusz miniatur,
porównanie wersji. Do samego skalowania tysięcy zdjęć i do obrazów powyżej 256 MP jest wolniejszy
i bardziej pamięciożerny niż libvips.

## Kiedy `magick`, a kiedy inny program

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| napis, znak wodny, logo, gradient, cień, maska, arkusz miniatur | `magick` | pełny język operacji i kompozycji |
| porównanie dwóch obrazów (RMSE, PSNR, AE, mapa różnic) | `magick compare` | jedno polecenie, mapa różnic |
| konwersja przez profile ICC (CMYK do druku) | `magick -profile` | model farby i papieru z profilu |
| wsad tysięcy miniatur, obrazy 50–1000 Mpx | `vips` | 2× szybciej na zdjęcie, kilka razy mniej RAM |
| obróbka obrazów w skrypcie Node, `srcset` w kodzie | `sharp` | jeden proces, ten sam silnik co vips |
| render EXR/HDR z mapowaniem tonów ACES | `oiiotool` | OpenColorIO, dane liniowe |
| najmniejszy plik WebP, AVIF, JPEG, JPEG XL | `cwebp`, `avifenc`, `cjpegli`, `cjxl` | więcej opcji kodera; `magick` przygotowuje piksele |
| bezstratne odchudzenie PNG | `oxipng` po `magick` | lepsza kompresja DEFLATE |
| wektory, SVG jako wynik | `inkscape`, `resvg` | `magick` rasteryzuje |
| usuwanie tła, powiększanie AI | `rembg`, `realesrgan` | sieci neuronowe |

## Instalacja i wersja

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `magick` → `/usr/bin/magick` → `/usr/bin/magick-im7.q16` (pakiet `imagemagick-7.q16`) |
| wersja | ImageMagick 7.1.2-18 Q16, OpenMP |
| delegaty wbudowane | heic, jp2, jpeg, png, webp, tiff, openexr, raw, lcms, pangocairo, fftw, lqr, djvu, wmf |
| brak | **JPEG XL** (`magick -list format` nie zna JXL) — patrz sekcja „JPEG XL” |
| limity (`/etc/ImageMagick-7/policy.xml`) | 32 000 px na bok, obszar 256 MP, pamięć 1 GiB, dysk 2 GiB; odczyt z URL i składnia `@plik` zablokowane |
| konfiguracja | `/etc/ImageMagick-7/` (delegaty, krój, polityka); dodatkowy katalog przez `MAGICK_CONFIGURE_PATH` |

Podpolecenia: `magick identify`, `magick mogrify`, `magick montage`, `magick compare`,
`magick composite`. Stare nazwy (`convert`, `identify`) nie są w `bin/` — pisz zawsze `magick …`.

## Najważniejsze operacje

| Zapis | Działanie |
|---|---|
| `-resize 800x600` / `'800x600>'` / `800x600^` / `800x600!` | zmieść / tylko zmniejszaj / wypełnij (do `-extent`) / wymuś proporcje |
| `-thumbnail 400x` | skalowanie z usunięciem metadanych, szybsze dla miniatur |
| `-gravity center -extent 800x800` | płótno do zadanego rozmiaru (kadr albo dopełnienie) |
| `-crop 800x800+0+0 +repage` | wycinek; `+repage` usuwa stare płótno |
| `-auto-orient` | obrót pikseli według EXIF `Orientation` |
| `-strip` | usuwa EXIF, GPS, komentarze i profil ICC |
| `-quality N` | jakość JPEG, WebP, AVIF, JXL (przez delegat) |
| `-colorspace RGB … -colorspace sRGB` | skalowanie w świetle liniowym (jasne detale nie ciemnieją) |
| `-profile plik.icc` | przypisanie lub konwersja profilu ICC |
| `-font NAZWA -pointsize N -annotate +X+Y 'tekst'` | napis; nazwy krojów: `magick -list font` |
| `caption:'tekst'` z `-size WxH` | tekst łamany w polu |
| `\( plik opcje \) -composite` | nakładanie warstwy w jednym poleceniu |
| `-define webp:lossless=true`, `-define heic:speed=6` | opcje koderów |
| `magick mogrify -path WY -format webp …` | wsad z zapisem obok; **bez `-path` i `-format` nadpisuje oryginały** |
| `magick montage … -tile 3x -geometry 300x300+6+6` | arkusz miniatur |
| `magick compare -metric RMSE\|PSNR\|AE a b roznica.png` | porównanie i mapa różnic |
| `-format '%w %h %[colorspace] %Q' info:` | odczyt pól do skryptu |

Pełne warianty geometrii, tryby `-compose`, `-fx` i generatory teł: `references/operatory-zaawansowane.md`.

## Zasady i pułapki

1. **Najpierw `-auto-orient`, potem `-strip`.** `-strip` usuwa znacznik orientacji; bez wcześniejszego
   obrotu zdjęcie z telefonu wyjdzie leżące na boku.
2. **`'800x600>'` w apostrofach przy zmniejszaniu.** Bez `>` małe obrazy zostaną powiększone, a bez
   apostrofów powłoka potraktuje `>` jako przekierowanie i utworzy plik `600`.
3. **`+repage` po każdym `-crop` i `-trim`.** Stare płótno zostaje w nagłówku PNG i psuje kolejne
   operacje pozycjonowania.
4. **`mogrify` pisze w miejscu.** Zawsze `-path katalog` (i `-format`, gdy zmieniasz format).
5. **Kolor do druku przez profile, nie `-colorspace CMYK`.** Sama matematyka nie zna farby ani
   papieru, barwy na wydruku będą inne niż na ekranie (`references/kolor-i-druk.md`).
6. **Jakość mierz metryką, nie liczbą `-quality`.** „q80” znaczy co innego w każdym koderze;
   `scripts/obrazy-www.sh` szuka najmniejszej jakości spełniającej próg SSIMULACRA2.
7. **PNG bywa 16-bitowy.** Po niektórych operacjach `magick` zapisuje 16 bitów na kanał i plik rośnie
   dwukrotnie; dodaj `-depth 8`.
8. **Polski przecinek w skryptach.** `printf` i `awk` w locale `pl_PL` psują liczby z `%[fx:…]`;
   skrypty paczki ustawiają `LC_ALL=C`.
9. **Duże pliki trafiają w limity.** Powyżej 256 MP albo przy wielu procesach naraz polityka zatrzyma
   operację (`cache resources exhausted`) — wtedy `vips`.
10. **SVG rasteryzuj z `-density`** (np. `-density 300`), a lepiej od razu `resvg -w`.

## JPEG XL przez delegat z paczki

ImageMagick z Ubuntu jest zbudowany bez libjxl. `magick x.png x.jxl` kończy się kodem 0, ale zapisuje
**PNG z rozszerzeniem `.jxl`**, a odczyt `.jxl` kończy się „no decode delegate”. Plik `assets/delegates.xml` dodaje delegaty:
odczyt przez `djxl` (do PNG z profilem ICC), zapis przez `cjxl` (obraz przekazywany jako PAM,
z alfą i 16 bitami). Włącz go zmienną, bez instalowania pakietów:

```bash
export MAGICK_CONFIGURE_PATH="$SKILL_DIR/assets"
magick foto.jpg -resize 1600x -quality 80 foto.jxl
magick foto.jxl -resize 50% podglad.webp
```

Zapis przez `magick` zostawia profil ICC poza plikiem (PAM go nie przenosi) — obraz w P3 albo
Adobe RGB najpierw zamień na sRGB (`-profile sRGB.icc`). Bezstratne przepakowanie istniejącego JPEG
(−13% na próbie) robi tylko `cjxl --lossless_jpeg=1` bezpośrednio. Szczegóły i pomiary:
`references/jpeg-xl.md`.

## Przepisy

Przepisy kopiują zdjęcie testowe z zasobów (krople deszczu na szybie, 640×427) albo tworzą dane same.

### 1. Zdjęcie na stronę: orientacja, rozmiar, metadane, jakość

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick foto.jpg -auto-orient -resize '400x400>' -strip -quality 82 web.jpg
magick identify -format '%wx%h %m Q=%Q\n' web.jpg
magick web.jpg -resize '1600x1600>' bez-powiekszenia.jpg
magick identify -format 'nadal %wx%h\n' bez-powiekszenia.jpg
# oczekiwane: 400x267 JPEG Q=82
# oczekiwane: nadal 400x267
```

### 2. Kwadratowa miniatura, napis z polskimi znakami i znak wodny

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick -size 360x90 xc:none -font DejaVu-Sans-Bold -pointsize 40 -fill 'rgba(255,255,255,0.65)' \
  -gravity center -annotate 0 'Zażółć gęślą' znak.png
magick foto.jpg -resize 400x400^ -gravity center -extent 400x400 \
  znak.png -gravity southeast -geometry +12+12 -composite kwadrat.jpg
magick identify -format '%wx%h\n' kwadrat.jpg
# oczekiwane: 400x400
```

### 3. Wsad `mogrify` do osobnego katalogu i arkusz podglądów

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad
mkdir -p we wy
for f in 00lywQVV1S8 0-B75Xgap10 0-9HeeTVUpU PdQz_pivZ44; do cp "$Z/$f.jpg" we/; done
magick mogrify -path wy -format webp -resize '300x300>' -quality 78 we/*.jpg
ls wy | wc -l
magick montage wy/*.webp -tile 2x -geometry 200x200+6+6 -background '#222' arkusz.jpg
magick identify -format 'arkusz %wx%h\n' arkusz.jpg
ls we | wc -l
# oczekiwane: 4
# oczekiwane: arkusz 424x424
```

Oryginały w `we/` zostają nietknięte, bo `-path` kieruje wynik do `wy/`.

### 4. Porównanie dwóch wersji: PSNR, liczba różnych pikseli, mapa różnic

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick foto.jpg wzor.png
magick wzor.png -quality 30 slaby.jpg
magick wzor.png kopia.png
magick compare -metric AE wzor.png kopia.png null: 2>&1 | sed 's/^/identyczne AE=/'; echo
magick compare -metric PSNR wzor.png slaby.jpg roznica.png 2>&1 | awk '{printf "PSNR %.0f dB\n", $1}' || true
test -s roznica.png && echo mapa-roznic
# oczekiwane: identyczne AE=0
# oczekiwane: PSNR
# oczekiwane: mapa-roznic
```

`compare` kończy się kodem 1, gdy obrazy się różnią — w skryptach z `set -e` dopisz `|| true`.
Do oceny jakości percepcyjnej używaj `ssimulacra2` (próg 80 dla zdjęć na stronie).

### 5. CMYK do druku przez profil ICC i pomiar sumy farb (TAC)

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
ICC=/usr/share/color/icc
magick foto.jpg -profile $ICC/sRGB.icc -profile $ICC/ISOcoated_v2_300_bas.ICC druk.tif
magick identify -format '%[colorspace]\n' druk.tif
magick druk.tif -separate -evaluate-sequence mean -format 'TAC %[fx:round(maxima*400)]%%\n' info:
# oczekiwane: CMYK
# oczekiwane: TAC 300%
```

Profil `ISOcoated_v2_300` ogranicza sumę farb do 300% i ciemne zdjęcie dochodzi do tej granicy.
Średnia z czterech kanałów razy 400 to suma farb w procentach; `-evaluate-sequence sum` obcina wynik do 100%.

### 6. JPEG XL przez delegat z paczki

```bash przepis
export MAGICK_CONFIGURE_PATH="$SKILL_DIR/assets"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick foto.jpg -quality 80 foto.jxl
head -c 2 foto.jxl | od -An -tx1
magick foto.jxl -resize 50% -format 'odczyt %wx%h\n' info:
magick -size 120x60 xc:none -fill red -draw 'circle 60,30 60,5' alfa.png
magick alfa.png alfa.jxl
magick alfa.jxl -format 'nieprzezroczysty=%[opaque]\n' info:
# oczekiwane: ff 0a
# oczekiwane: odczyt 320x214
# oczekiwane: nieprzezroczysty=False
```

`ff 0a` to sygnatura strumienia JPEG XL; kanał alfa przechodzi przez delegat.

### 7. Responsywny obraz na stronę z progiem jakości (skrypt paczki)

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg deszcz.jpg
FORMATY="webp jpg" bash "$SKILL_DIR/scripts/obrazy-www.sh" deszcz.jpg www "320" 80
grep -c 'image/webp' www/deszcz.html
# oczekiwane: znacznik
# oczekiwane: 1
```

### 8. Audyt pliku przed publikacją: GPS, orientacja, profil

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
exiftool -q -overwrite_original -GPSLatitude=52.23 -GPSLatitudeRef=N -GPSLongitude=21.01 -GPSLongitudeRef=E -Orientation=6 -n foto.jpg
bash "$SKILL_DIR/scripts/kontrola-obrazu.sh" foto.jpg
magick foto.jpg -auto-orient -strip czyste.jpg
bash "$SKILL_DIR/scripts/kontrola-obrazu.sh" czyste.jpg | grep -c PRYWATNO || true
# oczekiwane: PRYWATNOŚĆ
# oczekiwane: Orientation=6
# oczekiwane: 0
```

## Wydajność

Pomiary 10.10.2026 na danaco-nexus (32 rdzenie, obciążenie serwera 70–120 przez innych agentów, więc
czasy są zawyżone). Zadanie: 20 zdjęć 1920 px (9,9 MB) → WebP 800 px, jakość 80.

| Program | Sposób | Czas | Wynik |
|---|---|---|---|
| `magick` | pętla, proces na zdjęcie | 14,3 s (0,72 s/zdjęcie) | 1016 KB, PSNR 37,4 dB |
| `vipsthumbnail` | pętla, proces na zdjęcie | 7,0 s | 1020 KB, PSNR 36,9 dB |
| `vipsthumbnail` | 8 procesów równolegle | 0,8 s | jak wyżej |
| `sharp` | jeden proces, wzorzec `-i` | 2,8 s | 964 KB, PSNR 36,8 dB |

Jakość wyników jest praktycznie równa (różnica 0,6 dB), więc do wsadów wybieraj `vips` albo `sharp`,
a `magick` tam, gdzie potrzebna jest kompozycja. Skrypt `obrazy-www.sh` na zdjęciu 1920×3417 z bogatą
fakturą (2 szerokości × 3 formaty z wyszukiwaniem jakości) trwał 97 s; na zdjęciu 640 px z jednym
formatem — 1,2 s. Zapis JPEG XL przez delegat: 2,1 s dla 1200×1800 (sam `cjxl` 2,6 s, `vips` 3,9 s
pod tym samym obciążeniem). Na współdzielonym serwerze uruchamiaj wsady z `nice -n 10`.

## Pliki paczki

- `scripts/obrazy-www.sh` — uruchamiaj, gdy zdjęcie ma trafić na stronę w kilku szerokościach
  i formatach z jakością dobraną metryką; wypisuje tabelę i znacznik `<picture>`.
- `scripts/social-grafiki.sh` — uruchamiaj przy komplecie grafik OG, Instagram i story z jednego
  zdjęcia, z nagłówkiem, logo i kontrolą kontrastu tekstu.
- `scripts/wstaw-w-perspektywe.sh` — uruchamiaj przy mockupie: logo albo plakat wstawiony
  w czworokąt na zdjęciu (ściana, szyld, ekran).
- `scripts/kontrola-obrazu.sh` — uruchamiaj przed publikacją albo oddaniem plików: profil, CMYK,
  orientacja, GPS, autor, przepalenia.
- `assets/delegates.xml` — wskazuj zmienną `MAGICK_CONFIGURE_PATH`, gdy trzeba czytać lub zapisać
  JPEG XL.
- `references/obrazy-www.md` — czytaj przy doborze formatów, progów jakości i `sizes` do strony.
- `references/kompozycja-i-social.md` — czytaj przy grafikach z tekstem na zdjęciu i formatach mediów
  społecznościowych.
- `references/kolor-i-druk.md` — czytaj przy CMYK, profilach ICC, TAC i podglądzie wydruku.
- `references/operatory-zaawansowane.md` — czytaj, gdy potrzebujesz geometrii `-resize`, podwyrażeń,
  trybów `-compose`, `-fx` albo generatorów teł.
- `references/przepisy-podstawowe.md` — czytaj przy codziennych operacjach: skalowanie jakościowe,
  cień, winieta, przezroczystość, PDF i SVG.
- `references/jpeg-xl.md` — czytaj, gdy delegat JPEG XL zachowuje się inaczej niż oczekujesz albo
  wybierasz między `magick`, `cjxl` i `vips`.
- `references/bledy.md` — czytaj, gdy wynik jest obrócony, wyblakły, za duży albo polecenie kończy
  się błędem.

## Powiązane programy

`vips` i `sharp` (wsady, duże obrazy), `oiiotool` (HDR, EXR, ACES), `cwebp`, `avifenc`, `cjpegli`,
`cjxl` (kodery), `oxipng`, `pngquant` (PNG), `ssimulacra2`, `dssim`, `butteraugli` (metryki jakości),
`exiftool` (selektywne metadane), `resvg`, `inkscape` (wektory), `gmic` (filtry artystyczne).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `SKILL.md`
