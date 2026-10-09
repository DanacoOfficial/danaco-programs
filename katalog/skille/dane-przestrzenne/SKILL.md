---
name: dane-przestrzenne
description: "Dane przestrzenne (GIS) na serwerze: rastry (`gdalwarp`, `gdal_translate`, `gdaldem`, `gdalinfo`), wektory (`ogr2ogr`, `ogrinfo` z SQL) i Python `python-geo` (geopandas, rasterio, pyproj, shapely, folium, osmnx, contextily). Uczy dobierać układ współrzędnych do zadania (EPSG:2180 i strefy układu 2000 dla Polski, nigdy obliczeń w 4326 ani 3857), pilnować kolejności osi, wybierać resampling (najbliższy sąsiad dla klas, dwuliniowy dla wartości ciągłych), naprawiać geometrie, łączyć przestrzennie bez cichych zer, zapisywać COG i GeoPackage zamiast Shapefile; z pomiarami. Sięgaj, gdy pada: współrzędne, reprojekcja, układ 1992, układ 2000, GeoTIFF, Shapefile, GeoJSON, KML, odległość, powierzchnia działki, punkty w poligonach, mapa, NMT, ortofotomapa."
license: "GDAL/OGR — MIT; geopandas, rasterio, pyproj, shapely, folium, contextily — BSD-3-Clause; osmnx — MIT. Dane OpenStreetMap — ODbL: przy publikacji wymagana atrybucja „© OpenStreetMap contributors”."
---

# dane-przestrzenne — rastry, wektory, układy współrzędnych

## 1. Do czego służy i kiedy sięgać

| Zadanie | Narzędzie |
|---|---|
| reprojekcja, przycięcie, mozaika rastrów (NMT, ortofoto) | `gdalwarp` |
| konwersja formatu rastra, kompresja, COG | `gdal_translate`, `gdalwarp -of COG` |
| cieniowanie, spadki, ekspozycja z NMT | `gdaldem hillshade/slope/aspect` |
| konwersja i reprojekcja wektorów, filtr SQL, naprawa geometrii | `ogr2ogr` |
| szybka kontrola pliku | `gdalinfo -stats`, `ogrinfo -so -al` |
| analiza (złączenia przestrzenne, bufory, statystyki strefowe), mapy | `python-geo` |
| dane OSM, kafelki wektorowe, QGIS bez okna | `geoprzestrzenne-dane-i-kafelki`, `geografia-osm` |
| zapytania przestrzenne w bazie | `postgresql-rozszerzenia` (PostGIS) |

## 2. Na serwerze (sprawdzone 02.10.2026)

- GDAL **3.12.2** (`/usr/bin/gdalwarp`, `ogr2ogr`, `gdalinfo`, `gdal_translate`, `gdaldem`,
  `gdal_rasterize`, `gdal_polygonize.py`); sterownik COG dostępny.
- `python-geo` → `/danaco-nexus/danaco-programs/kod/python-geo/srodowisko/bin/python`: geopandas 1.1.4,
  rasterio 1.5.1, pyproj 3.8.0, shapely 2.1.2, folium, osmnx, contextily.
- Wszystko działa lokalnie; sieci wymagają tylko `contextily` (kafelki) i `osmnx` (Overpass,
  odpowiedź bywa dziesiątki sekund — planuj minuty).

## 3. Układ współrzędnych — decyzja przed każdą operacją

| EPSG | Co to | Kiedy |
|---|---|---|
| 4326 | WGS84, stopnie | wymiana danych (GPS, GeoJSON, API); **nigdy do liczenia odległości i powierzchni** |
| 2180 | PL-1992 (ETRF2000-PL/CS92), metry | analizy dla całej Polski, mapy urzędowe małej skali |
| 2176–2179 | PL-2000 strefy 5–8 (południki 15°, 18°, 21°, 24°), metry | geodezja, mapy zasadnicze, działki — dane od geodetów zwykle w strefie 2000 |
| 3857 | Web Mercator | **tylko wyświetlanie** kafelków; odległości i powierzchnie zawyżone |

Zmierzone dla Warszawa–Kraków (21,0122 52,2297 → 19,9450 50,0647):

| Metoda | Wynik |
|---|---|
| geodezyjna (`pyproj.Geod(ellps='GRS80')`) — wzorzec | **252,16 km** |
| euklidesowa w EPSG:2180 | 252,02 km (−0,06%) |
| euklidesowa w EPSG:2178 (strefa 7) | 252,15 km |
| euklidesowa w EPSG:3857 | **402,22 km (+60%)** |
| „odległość” w stopniach | 2,41 — liczba bez jednostki |

Kwadrat 1 km × 1 km zdefiniowany w 2180: w 3857 ma **2,663 km²**, w 4326 — `0.000132` „stopnia
kwadratowego”. Wniosek: przed `.area`, `.length`, `.distance()`, `buffer()` zawsze `to_crs(2180)`
(albo strefa 2000 dla danych lokalnych); dla odległości między miastami — `Geod.inv`.

**Kolejność osi** (sprawdzone na punkcie 21,0122 E 52,2297 N):

```python
Transformer.from_crs('EPSG:4326', 'EPSG:2180').transform(21.0122, 52.2297)   # [-2570153.5, 4102686.0] — śmieci
Transformer.from_crs('EPSG:4326', 'EPSG:2180').transform(52.2297, 21.0122)   # [486757.2, 637382.2] — (N, E)!
Transformer.from_crs('EPSG:4326', 'EPSG:2180', always_xy=True).transform(21.0122, 52.2297)  # [637382.2, 486757.2] (E, N)
```

Bez `always_xy=True` pyproj stosuje kolejność osi z definicji układu: 4326 to (szer., dł.), a
2180 zwraca (północ, wschód). Zawsze `always_xy=True`; w danych od geodetów sprawdź, czy kolumna
„X” to północ (konwencja polska), zanim zbudujesz punkty.

Brak `.prj` / układu w pliku: `ogr2ogr -s_srs EPSG:2178 -t_srs EPSG:2180 …` (ustal układ ze
źródła danych albo z zakresu współrzędnych: wartości ~ 5 5xx xxx / 7 5xx xxx to strefa 2000,
~ 400 000–800 000 to 1992). Nie zgaduj — złe `-s_srs` przesuwa dane o setki kilometrów bez błędu.

## 4. Rastry

### 4.1 Resampling: kategorie vs wartości ciągłe

Raster klas pokrycia (wartości 1, 5, 9) przeliczony do 2180 z pikselem 10 m:

```bash
gdalwarp -t_srs EPSG:2180 -r bilinear -tr 10 10 klasy.tif klasy_bilinear.tif
gdalwarp -t_srs EPSG:2180 -r near     -tr 10 10 klasy.tif klasy_near.tif
```

| Metoda | Wartości w wyniku |
|---|---|
| `bilinear` | 1, **2, 3, 4**, 5, **6, 7, 8**, 9 — ok. 95 tys. pikseli (5%) w klasach, które nie istnieją |
| `near` | 1, 5, 9 (+ nodata 0 w narożnikach po obrocie) |

Zasada: klasy, maski, identyfikatory → `near` (lub `mode` przy zmniejszaniu); wysokości,
temperatury, odbicia → `bilinear`/`cubic`; zmniejszanie rozdzielczości wartości ciągłych →
`average`. Zawsze ustaw `-dstnodata` / zachowaj nodata źródła — puste narożniki po reprojekcji
nie mogą stać się zerem branym do średniej.

### 4.2 Zapis: COG z kompresją

```bash
gdalwarp -t_srs EPSG:2180 -r bilinear -tr 10 10 -of COG -co COMPRESS=DEFLATE -co PREDICTOR=YES dem.tif dem_cog.tif   # 0,57 s
gdalinfo dem_cog.tif | grep -E 'LAYOUT|COMPRESSION|Overviews'   # LAYOUT=COG, DEFLATE, Overviews: 706x852, 353x426
gdalinfo -stats dem_cog.tif                                       # min/max/średnia, NoData Value=-9999
```

NMT float32 1412×1705: COG 7,6 MB vs zwykły GeoTIFF 9,6 MB (dane z szumem kompresują się słabo;
gładkie NMT i klasy — wielokrotnie). COG ma wbudowane podglądy i kafelkowanie — szybki odczyt
fragmentów i przez HTTP. Klasy: `-co COMPRESS=DEFLATE` lub `LZW`, typ `Byte`.

### 4.3 Analiza terenu i statystyki w strefach

```bash
gdaldem hillshade dem_2180.tif cien.tif     # cieniowanie do podkładu mapy
gdaldem slope dem_2180.tif spadek.tif       # stopnie; NMT w metrach i układ metryczny
```

```python
from rasterio.mask import mask
with rasterio.open('dem_2180.tif') as src:            # raster i poligony w TYM SAMYM układzie
    for _, r in gminy.to_crs(src.crs).iterrows():
        a, _ = mask(src, [r.geometry], crop=True, filled=False)   # maska + nodata pominięte
        print(r['nazwa'], round(float(a.mean()), 2), int(a.count()))
# Śródmieście 70.67 160000 | Żoliborz 118.25 200000
```

`filled=False` zwraca tablicę maskowaną — piksele poza poligonem i nodata nie wchodzą do średniej.
Dla `gdaldem slope` na rastrze w stopniach (4326) jednostki poziome i pionowe się nie zgadzają —
najpierw `gdalwarp -t_srs EPSG:2180`.

### 4.4 Wartości rastra w punktach

```python
with rasterio.open('dem_2180.tif') as src:
    pts = punkty.to_crs(src.crs)
    pts['wys'] = [v[0] for v in src.sample(zip(pts.geometry.x, pts.geometry.y))]
```

## 5. Wektory

### 5.1 Formaty: GeoPackage zamiast Shapefile

```bash
ogr2ogr -f GPKG -t_srs EPSG:2180 -nln punkty wynik.gpkg wejscie.geojson
ogrinfo -so -al wynik.gpkg            # liczba obiektów, zasięg, układ, pola
ogr2ogr -f "ESRI Shapefile" -lco ENCODING=CP1250 dla_starego_gis.shp wynik.gpkg   # gdy klient wymaga SHP
```

Sprawdzone ograniczenia Shapefile: pole `nazwa_gminy_pelna` zapisane jako `nazwa_gmin`
(`Warning 6: Normalized/laundered field name`), plik to zestaw `.shp .shx .dbf .prj .cpg`
(przesyłaj wszystkie), kodowanie w `.cpg` (`UTF-8` domyślnie; `CP1250` na życzenie starego
oprogramowania), limit 2 GB, jeden typ geometrii na plik. GeoPackage: jeden plik, wiele warstw,
pełne nazwy pól, indeks przestrzenny (`-lco SPATIAL_INDEX=YES`). KML (`-f KML`) — do podglądu
w Google Earth; GeoJSON — do stron WWW (zawsze 4326).

### 5.2 Złączenie przestrzenne: ciche zero przy różnych układach

```python
p = gpd.read_file('punkty.geojson')          # EPSG:4326
gm = gpd.read_file('gminy.gpkg')             # EPSG:2180
gpd.sjoin(p, gm, predicate='within')         # tylko ostrzeżenie "CRS mismatch" … wynik: 0 wierszy
j = gpd.sjoin(p.to_crs(gm.crs), gm, predicate='within', how='left')
j.groupby('nazwa', dropna=False).size()      # Śródmieście 193, Żoliborz 191, poza gminami (NaN) 616
```

Zawsze `assert a.crs == b.crs` przed `sjoin`, `overlay`, `clip`. `how='left'` + liczba `NaN`
pokazuje, ile obiektów nie trafiło do żadnego poligonu — w raporcie podaj tę liczbę. Predykaty:
`within`/`contains` (punkt na granicy nie należy do żadnego), `intersects` (należy do obu
sąsiednich — możliwe dublowanie), `sjoin_nearest(max_distance=…)` dla najbliższego obiektu.

### 5.3 Geometrie niepoprawne

```python
bow = Polygon([(0,0),(10,10),(10,0),(0,10)])     # „kokardka”
bow.is_valid, bow.area                            # False, 0.0  ← powierzchnia po cichu zero
make_valid(bow).geom_type, make_valid(bow).area   # MultiPolygon, 50.0
```

```bash
ogrinfo -dialect sqlite -sql "SELECT ST_IsValid(geometry) ok, ST_Area(geometry) pole FROM zle" zle.geojson   # ok=0, pole=0
ogr2ogr -makevalid naprawione.geojson zle.geojson                                                            # ok=1, pole=50, MULTIPOLYGON
```

Kontrola przed analizą: `gdf.is_valid.all()`, `gdf.geometry.is_empty.sum()`; po naprawie typ może
zmienić się na `MultiPolygon`/`GeometryCollection` — format docelowy musi to przyjąć.

### 5.4 Filtr i agregacja SQL w ogr2ogr

```bash
ogr2ogr -f GPKG duze_dzialki.gpkg dzialki.gpkg -nln duze_dzialki -dialect sqlite \
  -sql "SELECT *, ST_Area(geom) AS pow_m2 FROM dzialki WHERE ST_Area(geom) > 5000"
ogrinfo -dialect sqlite -sql "SELECT count(*) FROM punkty" punkty.gpkg      # count(*) = 1000
```

Nazwa kolumny geometrii zależy od formatu (`geom` w GPKG, `geometry` w GeoJSON/SQLite) —
sprawdź w `ogrinfo -so -al` (`Geometry Column = geom`). Bez `-nln` warstwa wynikowa nazywa się
`SELECT` (sprawdzone) — potem trudno ją odpytać.

## 6. Mapy

```python
m = folium.Map(location=[52.2297, 21.0122], zoom_start=12, tiles='OpenStreetMap')
folium.GeoJson(gminy.to_crs(4326), tooltip=folium.GeoJsonTooltip(['nazwa'])).add_to(m)
m.save('mapa.html')      # plik HTML; kafelki pobiera przeglądarka odbiorcy
```

folium wymaga danych w 4326. Mapa statyczna do raportu: `gdf.to_crs(3857).plot()` +
`contextily.add_basemap(ax)` (wymaga sieci). Na każdej mapie z podkładem OSM atrybucja
„© OpenStreetMap contributors”; mapa tematyczna: legenda z jednostką, skala, źródło danych.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| współrzędne ~ −2 570 000 / 4 100 000 albo punkty w oceanie | zamieniona kolejność osi | `always_xy=True`; sprawdź, która kolumna to północ |
| dane przesunięte o setki km | zły `-s_srs` (np. 2180 zamiast strefy 2000) | ustal układ ze źródła i zakresu współrzędnych |
| odległości/powierzchnie za duże o ~60–170% | liczone w 3857 | `to_crs(2180)` lub `Geod` |
| `sjoin` zwraca 0 wierszy | różne CRS (tylko ostrzeżenie) | `to_crs` przed złączeniem (§5.2) |
| powierzchnia 0 lub dziwnie mała | geometria niepoprawna | `make_valid` / `-makevalid` (§5.3) |
| w rastrze klas pojawiły się nowe wartości | `-r bilinear` na kategoriach | `-r near`/`mode` (§4.1) |
| średnia z rastra zaniżona | nodata liczone jako 0 | `-dstnodata`, `mask(filled=False)` |
| obcięte nazwy pól, krzaki w polskich znakach | Shapefile (10 znaków, kodowanie) | GPKG; ewentualnie `-lco ENCODING=…` |
| `osmnx` nie odpowiada | Overpass przeciążony | dłuższy limit czasu, mniejszy obszar, dane z `geofabrik` (skill `geoprzestrzenne-dane-i-kafelki`) |

## 8. Weryfikacja przed oddaniem

- [ ] `gdalinfo`/`ogrinfo -so -al`: układ, zasięg, liczba obiektów, nodata zgodne z oczekiwaniem.
- [ ] Obliczenia metryczne w 2180 lub strefie 2000; jedna wartość sprawdzona niezależnie
      (`Geod`, pomiar na mapie).
- [ ] Geometrie poprawne, liczba obiektów bez dopasowania w złączeniu podana.
- [ ] Rastry kategorii przeliczone `near`; statystyki bez nodata.
- [ ] Format wyjściowy uzgodniony (GPKG/GeoJSON/COG), atrybucja danych OSM na mapach.

## 9. Łączenie z innymi programami

- `geoprzestrzenne-dane-i-kafelki` — osmium, tippecanoe, PMTiles, `qgis_process`.
- `geografia-osm` — trasowanie (graphhopper) i geokodowanie adresów (photon) przed analizą.
- `postgresql-rozszerzenia` — PostGIS: `ogr2ogr -f PostgreSQL PG:"…" plik.gpkg`.
- `duckdb` — tabele atrybutów (CSV z lon/lat) przed zbudowaniem geometrii.
- `magick`/`vips` — obróbka obrazów map po eksporcie (bez georeferencji).
