---
name: vips
description: "Obrabia obrazy strumieniowo i oszczędnie (libvips 8.18: vips, vipsthumbnail, vipsheader): miniatury z obrotem EXIF i inteligentnym kadrem, skalowanie, kadrowanie, konwersja JPEG, PNG, WebP, AVIF, JPEG XL, TIFF, GIF, render stron PDF i SVG, CMYK z ICC, usuwanie metadanych, znak wodny, stykówki, kafelki DeepZoom i piramidalny TIFF. Używaj zawsze, gdy pada „zrób miniatury”, „przekonwertuj zdjęcia do webp albo avif”, „zmniejsz duży skan”, „usuń EXIF przed publikacją”, „strona PDF do PNG”, „przetwórz tysiące zdjęć szybko”, także gdy użytkownik nie wymienia vips. RAW z aparatu obsługują darktable-cli i rawtherapee-cli, efekty artystyczne gmic i magick, powiększanie AI realesrgan."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0997
  program: vips
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "8.18.0"
---

# vips

libvips przetwarza obraz jako potok operacji na kafelkach: nie wczytuje całego pliku do pamięci
i liczy równolegle. Dlatego wybieraj go przy dużych plikach i wsadach — miniatura 800 px z JPEG
78 Mpx zajmuje 0,5 s i 130 MB RAM, a `magick -thumbnail` 1,6 s i 550 MB.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `vips` → `/danaco-nexus/danaco-programs/bin/vips` → `/usr/bin/vips`; obok `vipsthumbnail`, `vipsheader`, `vipsedit` (pakiet `libvips-tools`) |
| wersja | `vips --version` → `vips-8.18.0` |
| formaty | JPEG, PNG (kwantyzacja imagequant), WebP, HEIC i AVIF, JPEG XL, JPEG 2000, TIFF, GIF, PDF i SVG (odczyt), EXR, FITS, openslide; **brak RAW** (zbudowany bez libraw) |
| zdjęcia do prób | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (około 25 tys. zdjęć 1920 px) |
| pliki tymczasowe | duże obrazy bez kafelków dekompresuje do `$TMPDIR` (plik anonimowy, znika sam) |

Kiedy co innego: surowe pliki z aparatu — `darktable-cli`, `rawtherapee-cli`; filtry artystyczne
i złożone kompozycje tekstu — `magick`, `gmic`; powiększanie z odtwarzaniem detali — `realesrgan`;
usuwanie tła — `rembg`; edycja pól EXIF i IPTC — `exiftool` (vips tylko zachowuje albo usuwa
bloki); maksymalna kompresja PNG — `oxipng`, `pngquant`; obróbka w kodzie Node — `sharp`
(ta sama biblioteka).

## Składnia w pigułce

`vips OPERACJA WEJŚCIE WYJŚCIE [argumenty] [--opcja wartość]`; opis operacji: `vips OPERACJA` bez
argumentów, lista: `vips -l`. Opcje zapisu i odczytu podaje się w nawiasach przy nazwie pliku i
**zawsze w apostrofach**, bo powłoka traktuje nawiasy jak wzorzec: `'wynik.webp[Q=80,effort=6]'`,
`'dokument.pdf[page=2,dpi=150]'`. Do rozmiaru w pikselach używaj `thumbnail`/`vipsthumbnail`
(zmniejsza już podczas dekodowania), `resize` przyjmuje mnożnik.

## Przepisy

Zdjęcie do przepisów: `Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg`
(1920×3417, z profilem ICC).

### Nagłówek bez dekodowania pikseli

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg
vipsheader "$Z"
vipsheader -f width "$Z"
vipsheader -f n-pages /usr/share/doc/fonts-texgyre/qcr-info.pdf
# oczekiwane: 1920x3417 uchar, 3 bands, srgb, jpegload
# oczekiwane: 34
```

`uchar` to 8 bitów na kanał, `ushort` 16; `bands` to liczba kanałów (3 RGB, 4 RGBA, 1 szarość).

### Miniatury: ramka, kadr i zakaz powiększania

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg
vipsthumbnail "$Z" -s 300x300 --path 'kw_%s.jpg[Q=80]'
vipsthumbnail "$Z" -s 300x300 -m attention --path 'kadr_%s.jpg'
vips black male.png 400 300 --bands 3
vipsthumbnail male.png -s '800x800>' --path 'n_%s.png'
vipsheader kw_PdQz_pivZ44.jpg kadr_PdQz_pivZ44.jpg n_male.png
# oczekiwane: kw_PdQz_pivZ44.jpg: 169x300
# oczekiwane: kadr_PdQz_pivZ44.jpg: 300x300
# oczekiwane: n_male.png: 400x300
```

`-s 300x300` mieści obraz w ramce, `-m attention` wypełnia ją i przycina do najciekawszego obszaru,
a `>` zabrania powiększania — bez niego miniatura małego źródła byłaby większa od oryginału.
`%s` w `--path` to nazwa wejścia bez rozszerzenia. `vipsthumbnail` sam obraca według EXIF
`Orientation`; `vips copy` i `resize` nie, więc przed nimi użyj `vips autorot`.

### Formaty WWW i usuwanie metadanych

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg
vips thumbnail "$Z" maly.v 800
vips copy maly.v 'w.webp[Q=80]'
vips copy maly.v 'w.avif[Q=50,effort=2]'
vips copy maly.v 'w.jxl[Q=80]'
vips copy "$Z" 'bez.jpg[Q=80,keep=none]'
vipsheader -a bez.jpg | grep -c -E 'exif-data|icc-profile' || true
vipsheader w.avif
# oczekiwane: 0
# oczekiwane: heifload
```

`keep=none` usuwa EXIF (GPS, model aparatu), XMP, IPTC i ICC; przy zdjęciu w profilu innym niż sRGB
zostaw profil (`keep=icc`), bo bez niego kolory się przesuną. Dawne `[strip]` działa jak `keep=none`.
Rozmiary dla zdjęcia 1920×3417: JPEG Q80 2,0 MB, WebP Q80 1,7 MB, AVIF Q50 0,97 MB, JXL Q80 1,2 MB.

### Znak wodny z tekstem

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg
vips thumbnail "$Z" baza.jpg 800
bash "$SKILL_DIR/scripts/znak-wodny.sh" baza.jpg znak.jpg "© Danaco 2026" "Sans Bold 14" 0.6 24
vipsheader znak.jpg
# oczekiwane: znak wodny
# oczekiwane: 450x800
```

`vips text --rgba` renderuje **czarny** napis na przezroczystym tle; skrypt zmienia go operacją
`linear` na biały z zadanym kryciem i nakłada `composite2 … over` w prawym dolnym rogu.

### Strona PDF do rastra i statystyka w skrypcie

```bash przepis
PDF=/usr/share/doc/fonts-texgyre/qcr-info.pdf
vips copy "$PDF[page=0,dpi=150]" strona1.png
vipsheader strona1.png
vips black czarny.png 50 50
LC_NUMERIC=C vips avg czarny.png
# oczekiwane: 1240x1754
# oczekiwane: 0.000000
```

Strony liczone od 0; `n=-1` wczytuje wszystkie (jedna pod drugą). Bez `dpi` PDF ma 72 dpi.
W locale `pl_PL` `vips avg` wypisuje przecinek dziesiętny — do skryptów ustaw `LC_NUMERIC=C`.

### CMYK do druku i kafelki DeepZoom

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg
# opcja-spoza-pomocy: --output-profile — pomoc operacji `vips icc_export`
vips icc_export "$Z" cmyk.jpg --output-profile cmyk
vipsheader cmyk.jpg
# opcja-spoza-pomocy: --tile-size, --overlap — pomoc operacji `vips dzsave`
vips dzsave "$Z" kafle --tile-size 256 --overlap 0
ls kafle.dzi && ls kafle_files | wc -l
# oczekiwane: 4 bands, cmyk
# oczekiwane: kafle.dzi
# oczekiwane: 14
```

`cmyk` i `srgb` to profile wbudowane; pod konkretną drukarnię podaj jej plik `.icc`. `.dzi` z
katalogiem `_files` czyta OpenSeadragon, `--layout iiif` daje układ dla serwerów IIIF, a
`'piramida.tif[tile,pyramid,compression=jpeg,Q=85]'` tworzy piramidalny TIFF.

### Wsad miniatur równolegle

```bash przepis
mkdir we && for i in 1 2 3 4 5 6; do cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/PdQz_pivZ44.jpg we/z$i.jpg; done
nice -n 10 bash "$SKILL_DIR/scripts/miniatury-wsad.sh" we wy '400x400>' '%s.webp[Q=80]' 4
# oczekiwane: miniatury: 6 plików
```

Przy wielu małych plikach kilka procesów z jednym wątkiem libvips każdy (`VIPS_CONCURRENCY=1`) jest
szybsze niż jeden proces wielowątkowy: 100 zdjęć 1920 px w pętli 16,8 s, w 8 procesach 2 s. Na
współdzielonym serwerze nie przekraczaj 8 procesów i dodaj `nice -n 10`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no matches found` albo dziwne nazwy plików | nawiasy opcji bez apostrofów | `'wynik.webp[Q=80]'` |
| miniatura większa od oryginału | `-s 400` powiększa małe źródła | `-s '400x400>'` albo `--size down` |
| zdjęcie z telefonu leży na boku | `copy`/`resize` ignorują EXIF `Orientation` | `vipsthumbnail` albo `vips autorot` przed obróbką |
| animacja zamieniła się w jedną klatkę | odczyt bez `[n=-1]` | `vips copy 'anim.gif[n=-1]' 'anim.webp[Q=75]'` |
| `VipsForeignLoad: … is not a known file format` dla CR3, NEF | vips bez libraw | `darktable-cli` albo `rawtherapee-cli`, potem vips |
| kolory wyblakłe po publikacji | `keep=none` usunął profil z obrazu nie-sRGB | `keep=icc` albo najpierw `vips icc_transform … srgb` |
| `extract_area` wycina nie ten fragment | argumenty to `LEWO GÓRA SZEROKOŚĆ WYSOKOŚĆ` | podaj szerokość i wysokość, nie prawy dolny róg |
| `vipsedit: could not read VIPS header` | `vipsedit` zmienia tylko pliki `.v` | DPI zmieniaj `vips copy WE WY --xres 11.811 --yres 11.811` (piksele na mm, 300 dpi) |
| brak miejsca przy dużym PNG albo TIFF | dekompresja do `$TMPDIR` | `df -h "$TMPDIR"`; obraz pośredni zapisz jako `.v` albo kafelkowy TIFF |

## Pliki paczki

- `references/operacje-i-opcje.md` — czytaj, gdy potrzebujesz operacji spoza przepisów (płótno,
  obrót o kąt, ICC, stykówka, potoki stdin i stdout) albo pełnej listy opcji zapisu formatów.
- `references/wydajnosc-i-pamiec.md` — czytaj przed wsadem tysięcy zdjęć, obróbką obrazu powyżej
  50 Mpx albo wyborem formatu i wysiłku kodera pod czas.
- `scripts/miniatury-wsad.sh` — uruchamiaj do miniatur całego katalogu (rozmiar, wzorzec wyjścia,
  liczba procesów jako argumenty).
- `scripts/znak-wodny.sh` — uruchamiaj, gdy na zdjęcie trzeba nanieść półprzezroczysty napis
  w prawym dolnym rogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vips` · danaco-id-0997 · plik `SKILL.md`
