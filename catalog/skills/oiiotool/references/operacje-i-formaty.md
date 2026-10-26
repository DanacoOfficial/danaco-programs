---
skill: oiiotool
danaco-id: danaco-id-0981
program: oiiotool
plik: references/operacje-i-formaty.md
temat: "oiiotool: operacje, kanały, sekwencje i formaty"
---

# oiiotool: operacje, kanały, sekwencje i formaty

Kiedy czytać ten plik: potrzebujesz operacji spoza przepisów (kanały, warstwy EXR, kompozycja,
napisy, arkusz podglądów, sekwencje klatek, klatki z wideo, kompresja EXR, mapy HDRI) albo listy
formatów i filtrów skalowania.

## Stos obrazów

Argumenty czytane są od lewej: nazwa pliku kładzie obraz na stos, operacja działa na szczycie (albo
dwóch szczytowych obrazach: `--diff`, `--over`, `--add`, `--sub`), `-o` zapisuje szczyt. Modyfikatory
po dwukropku: `--resize:filter=lanczos3 960x540`, `--text:x=40:y=80:size=48`. Opcje zapisu: `-d`
(uint8, uint16, half, float), `--compression`, `--tile 64 64`. Opcje sterujące porównaniem (`--fail`,
`--warn`, `--failpercent`) muszą stać **przed** `--diff`.

## Kanały i kompozycja

```bash
oiiotool render.exr --ch R,G,B,A=1.0 -d half -o rgba.exr      # dodaj alfę = 1
oiiotool render.exr --ch R,G,B -o bez-alfy.exr                 # wybór kanałów
oiiotool wielowarstwowy.exr --subimage diffuse -o diffuse.exr  # jedna warstwa (pass)
oiiotool render.exr --ch A -o maska.png                        # sama alfa
oiiotool nakladka-rgba.png tlo.png --ch R,G,B,A=1.0 --over -d uint8 -o wynik.png
```

`--over` wymaga alfy w obu obrazach (`-over : images must have alpha channels`).

## Kadr, napis, arkusz podglądów

```bash
oiiotool podglad.png --crop 800x400+100+100 -o kadr.png
oiiotool podglad.png --text:x=40:y=80:size=48:color=1,1,1:font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf "Wersja 3 — oświetlenie B" -o z-napisem.png
oiiotool v1.png v2.png v3.png v4.png --mosaic:pad=8 2x2 -o arkusz.png
```

Krój podaj ścieżką do pliku `.ttf` — nazwa rodziny (`"DejaVu Sans"`) nie działa. Z plikiem polskie
znaki są poprawne. Cztery obrazy 640×360 z `pad=8` dały arkusz 1288×728.

## Sekwencje klatek

```bash
oiiotool --frames 1-240 render.#.exr --iscolorspace lin_rec709 \
  --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o png/klatka.#.png
ffmpeg -framerate 24 -i png/klatka.%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p animacja.mp4
```

`#` to numer dopełniony do 4 cyfr (`0001`), `@` bez dopełnienia. Pliki `klatka.1.png` nie pasują do
`klatka.#.png` — program kończy z ostrzeżeniem `produced no output`. Jeden proces z `--frames` jest
szybszy niż pętla powłoki.

## Klatki z wideo i formaty specjalne

`oiiotool film.mp4 --subimage 12 -o klatka.png` — każda klatka wideo jest podobrazem (`-info -v`
podaje ich liczbę i `FramesPerSecond`). Warstwy PSD i części DPX też są podobrazami.

Formaty odczytu: bmp, cineon, dds, dicom, dpx, ffmpeg, fits, gif, hdr, heif, ico, iff, jpeg,
jpeg2000, openexr, openvdb, png, pnm, psd, raw (LibRaw), rla, sgi, softimage, targa, tiff, webp,
zfile. Zapis: bmp, dpx, fits, gif, hdr, heif, ico, iff, jpeg, jpeg2000, openexr, png, pnm, rla, sgi,
targa, tiff, webp, zfile. Filtry skalowania: box, triangle, gaussian, catmull-rom, blackman-harris,
lanczos3, mitchell, bspline, cubic.

## Kompresja EXR

| Opcja | Charakter |
|---|---|
| `--compression zip` | bezstratna, dobra na gładkich obrazach |
| `--compression piz` | bezstratna, zwykle najlepsza na zaszumionych renderach |
| `--compression dwaa:45` | stratna, bardzo mała, do podglądów i archiwum |
| `-d half` | 16-bit float zamiast 32 — połowa rozmiaru, zwykle wystarcza |

Na gładkim gradiencie `zip` dał 408 KB, `piz` 2,3 MB, `dwaa:45` 287 KB — mierz na własnych plikach.

## Mapy otoczenia HDRI

```bash
oiiotool studio.exr -o studio.hdr
oiiotool studio.hdr --resize 512x256 -d half -o studio-512.exr
```

Mapy equirectangular mają zawsze proporcje 2:1 — skalowanie do innych proporcji zniekształca odbicia.
Do szybkich renderów podglądowych używaj 1–2K, pełnej rozdzielczości tylko do ujęć z widocznym tłem.
Lanczos3 na bardzo jasnych krawędziach HDR daje ujemne „dzwonienie” — użyj `filter=gaussian` albo
`--clamp:min=0`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oiiotool` · danaco-id-0981 · plik `references/operacje-i-formaty.md`
