---
name: maketx
description: "Zamienia obraz na kafelkową teksturę z piramidą mipmap (.tx w TIFF albo EXR) narzędziem maketx z OpenImageIO 2.5.19: filtr skalowania mipmap, konwersja przestrzeni barw przez OCIO (sRGB do ACEScg), wykrywanie i naprawa NaN, mapy otoczenia lat-long z HDRI, wykrywanie tekstur jednobarwnych, skalowanie do potęgi dwójki. Używaj zawsze, gdy tekstury idą do renderera czytającego mipmapy (Arnold, RenderMan, Cycles z OSL, Mitsuba), gdy pada „przygotuj tekstury .tx”, „mipmapy dla dużej tekstury”, „HDRI jako mapa otoczenia”, „sprawdź NaN w teksturach”, także gdy użytkownik nie wymienia maketx. Zwykłe konwersje i podglądy robi oiiotool, zdjęcia na stronę vips."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0977
  program: maketx
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "2.5.19.1"
---

# maketx

Tekstura `.tx` to TIFF (albo EXR) podzielony na kafle 64×64 z gotową piramidą mipmap. Renderer czyta
tylko kafle i poziom szczegółów, których potrzebuje dla danego piksela, więc scena z setkami
tekstur 4K mieści się w pamięci, a odległe obiekty nie migoczą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `maketx` → `/usr/bin/maketx` (OpenImageIO 2.5.19.1) |
| konfiguracja kolorów | wbudowana OCIO `ocio://default` (ACES 2.0); `--colorconfig PLIK` dla studyjnej |
| wątki | domyślnie wszystkie rdzenie — dawaj `--threads 4` |
| kontrola wyniku | `iinfo -v plik.tx` albo `oiiotool -info -v plik.tx` |

Kiedy co innego: konwersja, podgląd, statystyki — `oiiotool`; zdjęcia na stronę — `vips`; tekstury
dla przeglądarek i glTF (KTX2, WebP) — `gltf-transform`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-o PLIK` | wynik; rozszerzenie `.tx` daje TIFF, `.exr` — OpenEXR |
| `--filter NAZWA` | filtr mipmap (domyślnie `box`; ostrzejsze `lanczos3`, `mitchell`) |
| `-d uint8\|uint16\|half\|float` | typ danych wyniku (domyślnie typ wejścia) |
| `--colorconvert WE WY` | konwersja OCIO, np. `"sRGB Encoded Rec.709 (sRGB)" ACEScg` |
| `--resize` | skaluj każdy wymiar do potęgi dwójki (1000×600 → 1024×1024) |
| `--checknan`, `--fixnan black\|box3` | przerwij przy NaN i Inf (kod 1) albo je napraw |
| `--envlatl` | mapa otoczenia lat-long z HDRI |
| `--monochrome-detect`, `--constant-color-detect`, `--opaque-detect` | odchudzenie: jeden kanał, jeden kafel, bez stałej alfy |
| `-u` | tryb aktualizacji (`no update required`); w próbach 10.10.2026 pomijał plik niestabilnie — w skryptach porównuj czasy plików sam (`[ we -nt wy ]`) |
| `--wrap black\|clamp\|periodic\|mirror` | tryb zawijania zapisany w pliku |
| `--threads N`, `-v`, `--runstats` | wątki, komunikaty, statystyki czasu i pamięci |

## Przepisy

### Tekstura kolorowa z mipmapami

```bash przepis
magick -size 1000x600 gradient:navy-orange -depth 8 kolor.png
maketx --threads 4 --filter lanczos3 kolor.png -o kolor.tx
oiiotool -info kolor.tx
iinfo -v kolor.tx | grep -E 'MIP-map levels|tile size'
# oczekiwane: 1000 x  600, 3 channel, uint8 tiff (+mipmap)
# oczekiwane: MIP-map levels: 1000x600 500x300 250x150
# oczekiwane: tile size: 64 x 64
```

### Tekstura do potoku ACES i potęga dwójki

```bash przepis
magick -size 1000x600 gradient:navy-orange -depth 8 kolor.png
maketx --threads 4 --colorconvert "sRGB Encoded Rec.709 (sRGB)" ACEScg -d half kolor.png -o kolor-acescg.exr
maketx --threads 4 --resize kolor.png -o kolor-pot.tx
iinfo kolor-acescg.exr kolor-pot.tx
# oczekiwane: 3 channel, half openexr (+mipmap)
# oczekiwane: 1024 x 1024
```

Przy konwersji do przestrzeni liniowej podaj `-d half` (8 bitów zniszczyłoby cienie). Mapy
niekolorowe — normalne, chropowatość, metaliczność, wysokość — konwertuj **bez** `--colorconvert`,
bo to dane, nie barwy.

### Kontrola NaN i odchudzanie

```bash przepis
oiiotool --pattern constant:color=-1,-1,-1 32x32 3 -d float --powc 0.5 -o nan.exr
maketx --threads 4 --checknan nan.exr -o nan.tx >/dev/null 2>&1 || echo "kod=$? NaN wykryte"
maketx --threads 4 --fixnan black nan.exr -o naprawiona.tx
oiiotool naprawiona.tx --printstats | grep NanCount
oiiotool --pattern constant:color=0.5,0.5,0.5 256x256 3 -d float -o szary.exr
maketx --threads 4 --monochrome-detect --constant-color-detect szary.exr -o szary.tx
iinfo szary.tx
# oczekiwane: kod=1 NaN wykryte
# oczekiwane: Stats NanCount: 0 0 0
# oczekiwane: 64 x   64, 1 channel
```

`--checknan` nie zostawia pliku wynikowego. Tekstura stałego koloru 256×256 zmieniła się w jeden
kafel 64×64 z jednym kanałem.

### HDRI jako mapa otoczenia

```bash przepis
oiiotool --pattern fill:top=4,4,4:bottom=0.1,0.1,0.1 640x320 3 -d half -o niebo.exr
maketx --threads 4 --envlatl niebo.exr -o niebo.tx
iinfo -v niebo.tx | grep -E 'textureformat|MIP-map'
# oczekiwane: LatLong Environment
# oczekiwane: 640x320 320x160
```

Mapy otoczenia equirectangular mają proporcje 2:1; inne proporcje zniekształcają odbicia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekstura 16-bitowa dwa razy większa | `-d` dziedziczy typ wejścia (16-bit PNG → uint16) | `-d uint8` dla tekstur kolorowych 8-bit |
| zbyt ciemne cienie po konwersji do ACEScg | wynik 8-bitowy w przestrzeni liniowej | `-d half` |
| złe oświetlenie z map normalnych | konwersja kolorów na danych | mapy niekolorowe bez `--colorconvert` |
| czarne lub kolorowe „świetliki” w renderze | NaN i Inf w teksturze | `--checknan` w skrypcie, `--fixnan box3` |
| serwer obciążony przy wsadzie | domyślnie wszystkie rdzenie | `--threads 4`, `nice -n 10` |
| `--colorconvert` nie zna nazwy | nazwa spoza konfiguracji OCIO | lista w `maketx --help` (sekcja Color Management) |

## Powiązane programy

`oiiotool`, `blender`, `python-mitsuba`, `gltf-transform`, `vips`, `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maketx` · danaco-id-0977 · plik `SKILL.md`
