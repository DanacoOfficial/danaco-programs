---
name: djxl
description: "Dekoduje pliki JPEG XL dekoderem djxl z libjxl 0.12.0: do PNG, APNG, PPM, PFM, PAM albo JPEG, w 8 lub 16 bitach, z tłem zamiast przezroczystości, z zapisem profilu ICC; plik przepakowany przez cjxl odtwarza jako oryginalny JPEG bit w bit. Używaj zawsze, gdy trzeba otworzyć, obejrzeć albo przekazać dalej plik .jxl, odzyskać oryginalne JPEG-i z archiwum JPEG XL, przygotować 16-bitowe wejście do retuszu albo zmierzyć szybkość dekodowania, także gdy zlecenie mówi tylko „otwórz ten plik jxl” albo „przywróć zdjęcia z archiwum”. Kodowanie robi cjxl, a podgląd parametrów bez dekodowania jxlinfo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0960
  program: djxl
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.12.0"
---

# djxl

Dekoder JPEG XL. Format wyniku wybiera **rozszerzenie** pliku wyjściowego. Najważniejsza różnica:
`.jpg` dla pliku z danymi rekonstrukcji (powstałego przez `cjxl zdjecie.jpg`) daje oryginalny JPEG
bit w bit, a dla każdego innego pliku — nowe, stratne kodowanie JPEG (domyślnie jakość 95).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `djxl` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/djxl` |
| wersja | `djxl --version` → `djxl v0.12.0 4128790` |
| wyjście | PNG, APNG, PPM, PNM, PFM, PAM, PGX, JPEG (po rozszerzeniu) |
| wątki | domyślnie wszystkie 32 — dawaj `--num_threads=4` |

Kiedy co innego: kodowanie — `cjxl`; same parametry pliku — `jxlinfo`; konwersja z jednoczesnym
skalowaniem albo do WebP i AVIF — `vips` (czyta `.jxl`); `magick` na tym serwerze nie czyta JPEG XL.

## Opcje (pełna lista: `djxl -h -v -v`)

| Opcja | Znaczenie |
|---|---|
| `-J`, `--reconstruct_jpeg` | wymuś odtworzenie JPEG-a; gdy pliku nie da się odtworzyć — błąd zamiast kodowania od nowa |
| `-j`, `--pixels_to_jpeg` | koduj JPEG z pikseli nawet przy dostępnych danych rekonstrukcji |
| `-q N`, `--jpeg_quality=N` | jakość JPEG kodowanego z pikseli |
| `--bits_per_sample=N` | głębia wyjścia całkowitego (np. 16) |
| `--background=#RRGGBB --alpha_blend` | spłaszcz przezroczystość na tło |
| `--icc_out=PLIK` | zapisz profil ICC obrazu |
| `--disable_output --num_reps=N` | pomiar szybkości bez zapisu (podaj sam plik wejściowy) |
| `--num_threads=N`, `--quiet` | wątki; bez komunikatów |

## Przepisy

### Odtworzenie oryginalnych JPEG-ów z archiwum

```bash przepis
# opcja-spoza-pomocy: --num_threads, -J — pełna pomoc `djxl -h -v -v`
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg oryginal.jpg
cjxl oryginal.jpg archiwum.jxl --quiet
djxl archiwum.jxl odtworzony.jpg -J --num_threads=4 --quiet
cmp oryginal.jpg odtworzony.jpg && echo "identyczny bit w bit"
# oczekiwane: identyczny bit w bit
```

`-J` w skrypcie archiwum chroni przed cichą zamianą: gdy plik nie ma danych rekonstrukcji, kończy
się błędem `Error: could not decode losslessly to JPEG.` zamiast tworzyć nowy, stratny JPEG.

### Plik stratny do JPEG: rekonstrukcja niemożliwa

```bash przepis
magick -size 320x240 gradient:navy-orange obraz.png
cjxl obraz.png stratny.jxl -d 1 --quiet
djxl stratny.jxl wymuszony.jpg -J 2>&1 | grep -o 'could not decode losslessly to JPEG' || true
djxl stratny.jxl nowy.jpg -q 90 --quiet
magick identify -format '%m %Q\n' nowy.jpg
# oczekiwane: could not decode losslessly to JPEG
# oczekiwane: JPEG 90
```

### 16 bitów, tło zamiast alfy i profil ICC

```bash przepis
# opcja-spoza-pomocy: --bits_per_sample, --background, --alpha_blend, --icc_out — pełna pomoc `djxl -h -v -v`
magick -size 320x240 gradient:navy-orange obraz.png
cjxl obraz.png g.jxl -d 1 --quiet
djxl g.jxl g16.png --bits_per_sample=16 --quiet
magick identify -format 'glebia %z\n' g16.png
magick -size 200x200 radial-gradient:'#e0662a'-none alfa.png
cjxl alfa.png alfa.jxl --quiet
djxl alfa.jxl na-bialym.png --background='#ffffff' --alpha_blend --quiet
magick identify -format '%[channels]\n' na-bialym.png
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
cjxl z.jpg z.jxl --quiet && djxl z.jxl z.png --icc_out=profil.icc --quiet 2>/dev/null
echo "ICC $(stat -c%s profil.icc) B"
# oczekiwane: glebia 16
# oczekiwane: srgb
# oczekiwane: ICC 3144 B
```

16-bitowy PNG z pliku stratnego daje płynniejsze gradienty do dalszej obróbki niż 8 bitów.

### Pomiar szybkości dekodowania

```bash przepis
# opcja-spoza-pomocy: --disable_output, --num_reps, --num_threads — pełna pomoc `djxl -h -v -v`
magick -size 640x480 plasma:fractal obraz.png
cjxl obraz.png p.jxl -d 1 --quiet
djxl p.jxl --disable_output --num_reps=3 --num_threads=4 2>&1 | tail -1
# oczekiwane: 3 reps, 4 threads
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odtworzony JPEG różni się od oryginału | plik `.jxl` powstał stratnie albo z `--lossless_jpeg=0` | sprawdź `jxlinfo` (wiersz `JPEG bitstream reconstruction data available`); w skryptach `-J` |
| `can't decode to the file extension '.icc'` | wyjście musi być obrazem | `djxl we.jxl wy.png --icc_out=profil.icc` |
| `libpng warning: known incorrect sRGB profile` | profil ICC zdjęcia źródłowego | ostrzeżenie nieszkodliwe, plik poprawny |
| ogromny plik PFM | 32 bity zmiennoprzecinkowe na kanał | PFM tylko do obróbki HDR; zwykle PNG 16 bit |
| proces zajmuje wszystkie rdzenie | domyślnie 32 wątki | `--num_threads=4` |

## Powiązane programy

`cjxl`, `jxlinfo`, `vips`, `benchmark_xl`, `ssimulacra2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `djxl` · danaco-id-0960 · plik `SKILL.md`
