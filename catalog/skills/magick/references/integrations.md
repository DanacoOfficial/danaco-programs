---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/integrations.md
temat: "Współpraca magick z python-ocena, sd-cpp, ffmpeg, vips, ect i oxipng w jednym potoku"
---
# Integracje: gdzie kończy się `magick`, a zaczyna inny program

Kiedy czytać ten plik: zadanie wykracza poza kompozycję i konwersję. Ta paczka nie powtarza metod z paczek poniżej, tylko mówi, w którym miejscu potoku je wywołać.

| Potrzeba | Program | Moment w potoku | Gdzie szczegóły |
|---|---|---|---|
| ocena estetyki, ostrości, zgodności z opisem, miejsce na napis, mapa uwagi, test znaku w 16 px, daltonizm | `python-ocena` | po kadrze i nakładkach (oceniaj to, co zobaczy odbiorca), przed eksportem | skill `python-ocena` |
| obraz z modelu generatywnego (szkic, tło, ilustracja) | `sd-cpp` | **przed** `magick`: generowanie, potem kadr, skalowanie, nakładki | skill `sd-cpp` |
| miniatura, plansza tytułowa, klatki do wideo, arkusz klatek | `ffmpeg` | `magick` robi kompozycję klatki (PNG w docelowym rozmiarze), `ffmpeg` składa wideo; klatki z wideo `ffmpeg -ss … -frames:v 1` | skill `ffmpeg` |
| wsad tysięcy zdjęć, obrazy 50–1000 Mpx, mała pamięć | `vips`, `vipsthumbnail` | zamiast `magick` na etapie skalowania; kompozycje nadal `magick` | skill `vips` |
| bezstratne odchudzenie PNG | `oxipng`, `ect` | **ostatni krok** dla PNG, po wszystkich operacjach | skill `oxipng`, `ect` |
| najmniejszy plik WebP/AVIF/JXL/JPEG | `cwebp`, `avifenc`, `cjxl`, `cjpegli` | ostatni krok dla zdjęć; `dobierz-jakosc.sh` je wywołuje | `encoders-and-metrics.md` |
| metadane (selektywnie: zostaw prawa autorskie, usuń GPS) | `exiftool` | po `magick`, który robi `-strip`; do selektywnej pracy zamiast `-strip` | skill `exiftool` |
| wektor, logo, ikona | `inkscape`, `resvg` | logo jako SVG, rasteryzacja `resvg -w` przed nałożeniem | skill `inkscape` |
| usuwanie tła, powiększanie siecią | `rembg`, `realesrgan` | przed kadrem i nakładkami; wynik obejrzyj w 100% | skille programów |

## Potoki, które się powtarzają

**Zdjęcie na stronę:** `exiftool` (audyt) → `kadruj-trojpodzial.sh` → skalowanie liniowe (`scaling-and-sharpness.md`) → `dobierz-jakosc.sh` → `<picture>` (`obrazy-www.sh`) → `python-ocena` (opcjonalnie: estetyka, wyróżnik wad).

**Obraz z generatora do publikacji:** `sd-cpp` (seria wariantów) → `python-ocena` (odsiew, zgodność z opisem) → `arkusz-porownawczy.sh` (wybór okiem) → kadr → skalowanie → eksport. Oceny maszynowe obrazów z generatora służą do porównania wariantów serii, nie jako kontrola bezwzględna (powód: `python-ocena`, `ocena-obrazow.md`).

**Grafika social z napisem:** `social-grafiki.sh` (kadr, gradient, napis, logo, pomiar kontrastu) → `arkusz-porownawczy.sh` na komplet formatów → `Read` → eksport JPEG q 85–90 (po miarze).

**Druk:** `color-and-print.md` → TIFF CMYK z profilem papieru → symulacja → `kontrola-obrazu.sh`.

**Film z grafik:** kompozycje klatek `magick` w docelowych wymiarach (1920×1080, parzyste) → `ffmpeg` (`-framerate`, `-pix_fmt yuv420p`); kolor wideo to Rec.709, a obraz sRGB: różnice w odcieniu sprawdzaj w paczce `ffmpeg`.

## Gdy `magick` jest złym wyborem

| Objaw | Zmień na |
|---|---|
| `cache resources exhausted`, obraz ponad 256 MP | `vips` |
| wsad trwa dłużej niż kilka minut przy pojedynczych procesach | `vips` albo `xargs -P` (`batches-and-timing.md`) |
| plik wynikowy za duży mimo niskiego q | koder wprost (`cwebp`, `avifenc`) + miara |
| EXR, HDR, mapowanie tonów | `oiiotool` |
| potrzebny efekt artystyczny (akwarela, rysunek) | `gmic` |
| tło do usunięcia, obiekt do wycięcia | `rembg` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/integrations.md`
