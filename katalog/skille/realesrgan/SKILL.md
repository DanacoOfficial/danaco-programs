---
name: realesrgan
description: "Powiększa zdjęcia, grafiki i klatki wideo 2×, 3× lub 4× siecią Real-ESRGAN (ncnn na CPU przez programowy Vulkan), odtwarzając ostre krawędzie zamiast rozmycia: domyślnie realesrgan-x4plus do zdjęć, szybki realesr-animevideov3 do klatek i grafik, realesrgan-x4plus-anime do ilustracji; pliki i całe katalogi, wyjście PNG, JPEG, WebP, zachowana przezroczystość. Używaj zawsze, gdy pada „powiększ zdjęcie w za małej rozdzielczości”, „upscale grafiki bez rozmycia”, „miniatura od klienta do druku”, „powiększ klatki filmu”, także gdy użytkownik nie wymienia Real-ESRGAN. Twarze na starych zdjęciach naprawia python-twarze (GFPGAN), zwykłe skalowanie robi vips, logo z wektora renderuje się w docelowym rozmiarze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0990
  program: realesrgan
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Real-ESRGAN-ncnn-vulkan (wydanie z modelami x4plus i animevideov3)"
---

# realesrgan

Sieć super-rozdzielczości **dorysowuje** wiarygodny detal: krawędzie zostają ostre, płaskie
powierzchnie gładkie. To zaleta przy zdjęciach i wada przy dokumentach — drobny tekst, numery
i tablice zamienia w pewnie wyglądające, ale błędne znaki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `realesrgan` → nakładka `/danaco-nexus/danaco-programs/obraz/realesrgan/realesrgan.sh` |
| model domyślny | nakładka bez `-n` podstawia `realesrgan-x4plus` (zdjęcia); surowy program wybrałby `realesr-animevideov3`, który upraszcza faktury zdjęć |
| kontrola błędu | nakładka zwraca kod 1, gdy w dzienniku jest `failed` (surowy program przy braku modelu zapisuje czarny obraz z kodem 0) |
| alias | `realesrgan-ncnn-vulkan` — surowy program bez podstawiania modelu i bez kontroli |
| urządzenie | brak karty graficznej: Mesa llvmpipe na CPU; `-g` nie podawaj (`invalid gpu device`) |
| czas | `x4plus` przy obciążonym serwerze około 200 s nawet na małym obrazie (przygotowanie sieci), `animevideov3 -s 2` około 6 s |

Kiedy co innego: twarze na starych i rozmytych zdjęciach — `python-twarze` (GFPGAN); skalowanie do
1,5× i miniatury — `vips`; logo dostępne jako wektor — render SVG w docelowym rozmiarze; dokumenty
i materiał dowodowy — bez AI.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-i`, `-o` | plik albo katalog wejściowy i wyjściowy |
| `-n MODEL` | `realesrgan-x4plus`, `realesr-animevideov3`, `realesrgan-x4plus-anime` |
| `-s 2\|3\|4` | skala (domyślnie 4); `x4plus` liczy zawsze ×4 |
| `-f jpg\|png\|webp` | format (domyślnie z rozszerzenia `-o`, w katalogu png) |
| `-t ROZMIAR` | kafel; mniejszy = mniej pamięci |
| `-j load:proc:save` | wątki etapów |
| `-x` | TTA — kilka przebiegów z odbiciami, kilkukrotnie dłużej |
| `LP_NUM_THREADS=N` | wątki programowego Vulkana — ogranicza zużycie CPU |

## Przepisy

### Szybkie powiększenie grafiki i klatki

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg -resize 128x male.png
LP_NUM_THREADS=4 nice -n 10 realesrgan -i male.png -o x2.png -n realesr-animevideov3 -s 2 2>/dev/null
magick identify -format '%wx%h\n' male.png x2.png
# oczekiwane: 128x96
# oczekiwane: 256x192
```

### Zdjęcie modelem domyślnym (x4plus)

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg -resize 48x male.png
LP_NUM_THREADS=4 nice -n 10 realesrgan -i male.png -o x4.png 2>/dev/null
magick identify -format '%wx%h\n' x4.png
LC_NUMERIC=C vips avg x4.png | awk '{print ($1 > 1) ? "obraz niepusty" : "obraz czarny"}'
# oczekiwane: 192x144
# oczekiwane: obraz niepusty
```

Przy obciążonym serwerze nawet mały obraz zajmuje kilka minut — czas idzie głównie na
przygotowanie sieci, więc wiele zdjęć podawaj katalogiem (`-i we -o wy`).

### Katalog, format i przezroczystość

```bash przepis
# limit: 300
mkdir we wy
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg -resize 96x we/a.png
magick -size 64x64 radial-gradient:'#e0662a'-none we/logo.png
LP_NUM_THREADS=4 nice -n 10 realesrgan -i we -o wy -n realesr-animevideov3 -s 2 2>/dev/null
magick identify -format '%f %wx%h %[channels]\n' wy/a.png wy/logo.png
# oczekiwane: a.png 192x144 srgb
# oczekiwane: logo.png 128x128 srgba
```

Kanał alfa przechodzi przez powiększenie; krawędzie maski obejrzyj na kontrastowym tle.

### Kontrola błędnego modelu

```bash przepis
magick -size 16x16 xc:gray m.png
realesrgan -i m.png -o zle.png -n realesrnet-x4plus >/dev/null 2>&1 || echo "nakladka: kod $?"
realesrgan-ncnn-vulkan -i m.png -o zle2.png -n realesrnet-x4plus >/dev/null 2>&1; echo "surowy: kod $?"
# oczekiwane: nakladka: kod 1
# oczekiwane: surowy: kod 0
```

`realesrnet-x4plus` wymienia pomoc programu, ale plików modelu nie ma. Surowy program zapisuje wtedy
czarny obraz i kończy się sukcesem — w skryptach używaj nakładki `realesrgan`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zdjęcie wygląda jak rysunek, „plastikowe” skóry | model `animevideov3` albo anime na zdjęciu | domyślny `realesrgan-x4plus` |
| `x4plus -s 2` trwa tyle co ×4 | model tylko ×4 | ×4, potem `vips resize … 0.5` |
| dziwne litery i cyfry w powiększonym tekście | sieć dorysowuje kształty | dokumentów, tablic i numerów nie powiększaj AI |
| kilka GB RAM | `x4plus` na dużym obrazie | `-t 128`, mniejsze wejście |
| serwer obciążony przez wsad | domyślne wątki llvmpipe | `LP_NUM_THREADS=4`, `nice -n 10` |
| `invalid gpu device`, kod 255 | podane `-g` | nie podawaj `-g` |
| `.pth` z `modele/esrgan` nie działa z `-m` | to wagi PyTorch | tylko modele z `program/models` |

## Pliki paczki

- `references/modele-i-wydajnosc.md` — czytaj przy wyborze modelu do treści, planowaniu wsadu lub
  dużego obrazu, ograniczaniu CPU, powiększaniu klatek wideo i przygotowaniu do druku.

## Powiązane programy

`python-twarze`, `vips`, `magick`, `ffmpeg`, `avifenc`, `oxipng`, `koloryzuj`, `iopaint`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `realesrgan` · danaco-id-0990 · plik `SKILL.md`
