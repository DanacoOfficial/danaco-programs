---
name: gdalwarp
description: "Reprojektuje, przycina do granicy, zmienia rozdzielczość i łączy w mozaikę rastry (GeoTIFF, COG, ortofotomapy, NMT, rastry klas pokrycia) programem gdalwarp z GDAL 3.12.2, z wyborem metody próbkowania i zapisem do Cloud Optimized GeoTIFF. Używaj zawsze, gdy zadanie dotyczy rastra z georeferencją: przelicz ortofotomapę albo NMT do PL-1992 (EPSG:2180) lub strefy układu 2000, przytnij raster do działki lub gminy, połącz kafle GeoTIFF w jedną mozaikę, zmniejsz rozdzielczość, zapisz COG z kompresją. Dane wektorowe (SHP, GeoJSON, GPKG) konwertuje ogr2ogr, analizę rastra w kodzie robi python-geo (rasterio)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0136
  program: gdalwarp
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.12.2"
---

# gdalwarp

Skill programu `gdalwarp`: przeliczanie rastrów między układami współrzędnych, przycinanie, zmiana rozdzielczości
i mozaika. Ten plik jest kompletny; skrypt pomocniczy opisuje sekcja „Pliki paczki”.

## 1. Na serwerze

| Element | Wartość (sprawdzone 2026-10-10) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/gdalwarp` → `/usr/bin/gdalwarp` (pakiet `gdal-bin` 3.12.2) |
| wersja | `gdalwarp --version`: GDAL 3.12.2 „Chicoutimi” |
| pomoc | `gdalwarp --help`, pełna `gdalwarp --long-usage` |
| programy towarzyszące | `gdalinfo`, `gdal_translate`, `gdaldem` (w `/usr/bin`, ten sam pakiet) |
| sterowniki | GTiff, COG, AAIGrid i pozostałe z `gdalwarp --formats` |

## 2. Kiedy gdalwarp, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| reprojekcja rastra, przycięcie do wieloboku, mozaika, nowa rozdzielczość | `gdalwarp` |
| sama zmiana formatu lub kompresji, bez zmiany siatki | `gdal_translate` |
| cieniowanie, spadki, ekspozycja z NMT | `gdaldem` (po reprojekcji do metrów) |
| warstwy wektorowe, reprojekcja SHP, GeoJSON, GPKG | `ogr2ogr` |
| statystyki rastra w strefach, wartości w punktach | `python-geo` (rasterio) |
| algorytm rastrowy QGIS bez okna | `qgis_process` |

## 3. Składnia i opcje używane w praktyce

```bash
gdalwarp [-overwrite] -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 10 10 -r near \
  [-cutline granica.gpkg -crop_to_cutline] [-dstnodata 0] [-of COG -co COMPRESS=DEFLATE] WEJŚCIE... WYJŚCIE
```

| Opcja | Znaczenie |
|---|---|
| `-s_srs`, `-t_srs` | układ źródła (gdy plik go nie niesie) i układ docelowy |
| `-tr X Y` | rozdzielczość wyniku w jednostkach układu docelowego (w 2180 metry) |
| `-ts SZER WYS` | rozmiar wyniku w pikselach (zamiast `-tr`) |
| `-te XMIN YMIN XMAX YMAX` | zasięg wyniku; `-te_srs` mówi, w jakim układzie podano zasięg |
| `-r` | próbkowanie: `near`, `bilinear`, `cubic`, `average`, `mode` i inne z pomocy |
| `-cutline PLIK`, `-crop_to_cutline` | maska z wieloboku i przycięcie zasięgu do niej |
| `-srcnodata`, `-dstnodata` | wartość braku danych w źródle i wyniku |
| `-of COG`, `-co NAZWA=WARTOŚĆ` | format wyniku i opcje tworzenia (kompresja, kafelkowanie) |
| `-overwrite` | zastąp istniejący plik wynikowy |
| `-multi`, `-wo NUM_THREADS=4` | wielowątkowość przy dużych rastrach |

Kilka plików wejściowych przed plikiem wynikowym tworzy mozaikę; przy nakładaniu wygrywa plik podany później.

## 4. Decyzje przed każdym uruchomieniem

**Układ docelowy.** Liczysz odległości, powierzchnie albo spadki — wybierz układ metryczny: EPSG:2180 (PL-1992,
cała Polska) albo strefę układu 2000 (EPSG:2176–2179, południki 15°, 18°, 21°, 24°; mapy zasadnicze, dane od
geodetów). EPSG:4326 służy do wymiany danych, EPSG:3857 tylko do wyświetlania kafelków: odległość Warszawa–Kraków
liczona w 3857 wychodzi 402 km zamiast 252 km. Plik bez układu (ASCII Grid, TIFF bez georeferencji) wymaga
`-s_srs`; ustal go ze źródła danych, nie zgaduj — zły układ przesuwa raster o setki kilometrów bez błędu.

**Próbkowanie.** Raster klas (pokrycie terenu, maski, identyfikatory) przeliczaj `-r near`, a przy zmniejszaniu
`-r mode`: `bilinear` uśrednia sąsiednie klasy i tworzy wartości, które nie istnieją (przepis 3: z klas 1, 5, 9
powstały 2, 3, 4, 6, 7, 8). Wartości ciągłe (wysokość, temperatura, zdjęcie) — `bilinear` albo `cubic`;
zmniejszanie rozdzielczości wartości ciągłych — `average`. Domyślne `near` na ortofotomapie daje schodki.

**Brak danych.** Po obrocie siatki narożniki wyniku są puste. Ustaw `-dstnodata` (albo zachowaj nodata źródła),
inaczej puste piksele staną się zerem i zaniżą średnie.

**Format wyniku.** Zapisuj COG (`-of COG -co COMPRESS=DEFLATE`): ma kafelkowanie i podglądy, więc fragment
czyta się szybko także przez HTTP. NMT float32 1412×1705 zajął jako COG 7,6 MB wobec 9,6 MB zwykłego GeoTIFF;
gładkie dane i klasy kompresują się wielokrotnie lepiej. Klasy zapisuj jako `-ot Byte` z `COMPRESS=DEFLATE`
albo `LZW`.

**Istniejący plik wynikowy.** Z opcjami tworzenia (`-t_srs`, `-tr`, `-of`) `gdalwarp` odmawia zapisu (kod 1,
„Output dataset … exists”). Bez nich po cichu dopisuje nowe dane do starego rastra, zachowując jego zasięg —
to ciche psucie wyniku przy ponownym przebiegu skryptu. Dlatego przy powtarzanym uruchomieniu zawsze dodaj
`-overwrite`.

## 5. Przepisy

Każdy przepis tworzy raster próbny skryptem `scripts/raster-probny.sh` (klasy 1, 5, 9 w siatce 4×4, piksel 0,01°,
okolice Warszawy).

### Przepis 1: wersja

```bash przepis
gdalwarp --version
# opcja-spoza-pomocy: --version — gdalwarp --help-general
# oczekiwane: GDAL 3.12.2
```

### Przepis 2: reprojekcja do PL-1992 z zapisem COG

```bash przepis
sh "$SKILL_DIR/scripts/raster-probny.sh" klasy.asc
gdalwarp -q -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 100 100 -r near -of COG -co COMPRESS=DEFLATE klasy.asc klasy-2180.tif
gdalinfo klasy-2180.tif | grep -E 'Size is|LAYOUT|COMPRESSION|ID\["EPSG",2180\]'
# oczekiwane: Size is 28, 45
# oczekiwane: LAYOUT=COG
# oczekiwane: ID["EPSG",2180]
```

### Przepis 3: klasy przeliczone near i bilinear

```bash przepis
sh "$SKILL_DIR/scripts/raster-probny.sh" klasy.asc
for r in near bilinear; do
  gdalwarp -q -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 100 100 -r $r klasy.asc $r.tif
  gdal_translate -q -of AAIGrid $r.tif $r.asc
  echo "$r: $(tail -n +7 $r.asc | tr -s ' ' '\n' | sort -nu | tr '\n' ' ')"
done
# oczekiwane: near: 0 1 5 9
# oczekiwane: bilinear: 0 1 2 3 4 5 6 7 8 9
```

Zero to nodata w narożnikach po obrocie siatki; wartości 2–4 i 6–8 to klasy, których nie ma w danych.

### Przepis 4: istniejący plik wynikowy i -overwrite

```bash przepis
sh "$SKILL_DIR/scripts/raster-probny.sh" klasy.asc
gdalwarp -q -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 100 100 klasy.asc wynik.tif
gdalwarp -q -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 50 50 klasy.asc wynik.tif 2>/dev/null || echo "odmowa kod=$?"
gdalwarp -q -overwrite -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 50 50 klasy.asc wynik.tif
gdalinfo wynik.tif | grep 'Size is'
# oczekiwane: odmowa kod=1
# oczekiwane: Size is 55, 91
```

### Przepis 5: przycięcie do granicy działki

```bash przepis
sh "$SKILL_DIR/scripts/raster-probny.sh" klasy.asc
cat > granica.geojson <<'KONIEC'
{"type":"FeatureCollection","features":[{"type":"Feature","properties":{"nazwa":"dzialka"},"geometry":{"type":"Polygon","coordinates":[[[21.005,52.205],[21.025,52.205],[21.025,52.225],[21.005,52.225],[21.005,52.205]]]}}]}
KONIEC
gdalwarp -q -s_srs EPSG:4326 -t_srs EPSG:2180 -tr 100 100 -cutline granica.geojson -crop_to_cutline -dstnodata 0 klasy.asc dzialka.tif
gdalinfo dzialka.tif | grep -E 'Size is|NoData'
# oczekiwane: Size is 14, 23
# oczekiwane: NoData Value=0
```

Granica może być w innym układzie niż wynik — `gdalwarp` przelicza ją sam, jeśli plik granicy niesie układ.

### Przepis 6: mozaika dwóch kafli

```bash przepis
sh "$SKILL_DIR/scripts/raster-probny.sh" kafel1.asc 21.00
sh "$SKILL_DIR/scripts/raster-probny.sh" kafel2.asc 21.04
gdalwarp -q -s_srs EPSG:4326 kafel1.asc kafel2.asc mozaika.tif
gdalinfo mozaika.tif | grep -E 'Size is|Lower Right'
# oczekiwane: Size is 8, 4
# oczekiwane: Lower Right (  21.0800000,  52.2000000)
```

## 6. Typowe zadania

```bash
# ortofotomapa do PL-1992, piksel 0,25 m, COG
gdalwarp -t_srs EPSG:2180 -tr 0.25 0.25 -r bilinear -of COG -co COMPRESS=JPEG -co QUALITY=85 orto.tif orto-2180.tif
# NMT przycięty do gminy, nodata -9999, potem cieniowanie
gdalwarp -t_srs EPSG:2180 -r bilinear -cutline gmina.gpkg -crop_to_cutline -dstnodata -9999 nmt.tif nmt-gmina.tif
gdaldem hillshade nmt-gmina.tif cien.tif
# wiele kafli z katalogu jako jedna mozaika (lista plików przez VRT)
gdalbuildvrt kafle.vrt kafle/*.tif && gdalwarp -of COG -co COMPRESS=DEFLATE kafle.vrt mozaika.tif
```

`gdaldem slope` na rastrze w stopniach (4326) daje błędne spadki, bo jednostki poziome i pionowe się różnią;
najpierw przelicz NMT do 2180.

## 7. Kontrola wyniku

1. `gdalinfo wynik.tif`: układ (`ID["EPSG",…]`), rozmiar, rozdzielczość, `NoData Value`, `LAYOUT=COG`.
2. `gdalinfo -stats wynik.tif`: zakres wartości zgodny ze źródłem; dla klas tylko istniejące klasy.
3. Jeden punkt kontrolny: współrzędne znanego obiektu porównane ze źródłem lub mapą.

## 8. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Output dataset … exists” | plik wynikowy istnieje | `-overwrite` |
| ponowny przebieg nic nie zmienił albo pomieszał dane | dopisanie do istniejącego pliku bez opcji tworzenia | `-overwrite` |
| nowe wartości w rastrze klas | `-r bilinear` na kategoriach | `-r near` albo `mode` |
| zaniżona średnia | puste narożniki jako 0 | `-dstnodata` |
| raster setki kilometrów obok | zły `-s_srs` | układ ze źródła danych |
| wynik wielokrotnie większy od wejścia | brak kompresji | `-of COG -co COMPRESS=DEFLATE` |
| spadki w tysiącach stopni | NMT w 4326 | reprojekcja do 2180 przed `gdaldem` |

## 9. Pliki paczki

- `scripts/raster-probny.sh` — zapisuje mały raster klas w ASCII Grid; użyj go do prób i w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdalwarp` · danaco-id-0136 · plik `SKILL.md`
