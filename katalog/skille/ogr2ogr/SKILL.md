---
name: ogr2ogr
description: "Konwertuje dane wektorowe GIS między formatami (Shapefile, GeoJSON, GeoPackage, KML, DXF, CSV ze współrzędnymi, PostGIS) programem ogr2ogr z GDAL 3.12.2, z reprojekcją, filtrem SQL lub atrybutowym, wycinaniem zasięgu i naprawą geometrii. Używaj zawsze, gdy trzeba przeliczyć warstwę do PL-1992 (EPSG:2180), strefy układu 2000 albo do EPSG:4326 dla mapy WWW, zamienić SHP na GeoPackage lub odwrotnie, zapisać Shapefile z polskimi znakami, wybrać obiekty zapytaniem, zbudować punkty z CSV z kolumnami lon i lat, naprawić niepoprawne wieloboki, wgrać warstwę do PostGIS. Rastry przelicza gdalwarp, analizę w kodzie robi python-geo, algorytmy QGIS qgis_process."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0157
  program: ogr2ogr
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.12.2"
---

# ogr2ogr

Skill programu `ogr2ogr`: konwersja i przeliczanie warstw wektorowych. Ten plik jest kompletny; skrypt pomocniczy
opisuje sekcja „Pliki paczki”.

## 1. Na serwerze

| Element | Wartość (sprawdzone 2026-10-10) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ogr2ogr` → `/usr/bin/ogr2ogr` (pakiet `gdal-bin` 3.12.2) |
| wersja | `ogr2ogr --version`: GDAL 3.12.2 „Chicoutimi” |
| pomoc | `ogr2ogr --help`, pełna `ogr2ogr --long-usage` |
| kontrola wyniku | `ogrinfo` z tego samego pakietu (`ogrinfo -so -al plik`) |
| sterowniki | `ogr2ogr --formats` (m.in. GPKG, ESRI Shapefile, GeoJSON, KML, DXF, CSV, PostgreSQL) |

Kolejność argumentów jest odwrotna niż w większości programów: najpierw plik **wynikowy**, potem źródłowy.

## 2. Kiedy ogr2ogr, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zmiana formatu i układu warstwy, filtr, wycinek zasięgu, naprawa geometrii | `ogr2ogr` |
| raster (ortofotomapa, NMT) | `gdalwarp` |
| złączenia przestrzenne, bufory, statystyki w kodzie | `python-geo` |
| bufor, przecięcie, centroidy jako gotowy algorytm | `qgis_process` |
| dane OpenStreetMap `.osm.pbf` (filtr tagów, wycinek) | `osmium` |
| kafelki wektorowe na mapę WWW | `tippecanoe` (z GeoJSON w 4326) |

## 3. Opcje używane w praktyce

| Opcja | Znaczenie |
|---|---|
| `-f FORMAT` (`-of`) | format wyniku: `GPKG`, `"ESRI Shapefile"`, `GeoJSON`, `KML`, `CSV`, `PostgreSQL` |
| `-t_srs`, `-s_srs`, `-a_srs` | układ docelowy; układ źródła, gdy plik go nie ma; przypisanie układu bez przeliczania |
| `-nln NAZWA` | nazwa warstwy wynikowej |
| `-where "warunek"`, `-select pola` | filtr atrybutowy i wybór pól |
| `-sql "SELECT …" -dialect sqlite` | zapytanie z funkcjami przestrzennymi (`ST_Area`, `ST_IsValid`, `ST_Buffer`) |
| `-spat XMIN YMIN XMAX YMAX`, `-clipsrc` | wybór obiektów w prostokącie; przycięcie geometrii |
| `-makevalid` | naprawa niepoprawnych geometrii |
| `-nlt TYP` | wymuszenie typu geometrii (np. `PROMOTE_TO_MULTI`) |
| `-lco`, `-dsco` | opcje warstwy i zbioru danych (np. `-lco ENCODING=UTF-8`, `-lco SPATIAL_INDEX=YES`) |
| `-oo` | opcje otwarcia źródła (np. `X_POSSIBLE_NAMES=lon` dla CSV) |
| `-update`, `-append`, `-overwrite` | dopisanie warstwy do pliku, dopisanie obiektów, zastąpienie warstwy |

## 4. Zasady

**Format docelowy.** Wybieraj GeoPackage: jeden plik, wiele warstw, pełne nazwy pól, UTF-8, indeks przestrzenny.
Shapefile tylko na życzenie odbiorcy: skraca nazwy pól do 10 znaków (`nazwa_miejscowosci` → `nazwa_miej`),
domyślnie zapisuje tekst w ISO-8859-1 bez pliku `.cpg`, więc „Łódź” staje się „?ód?” (przepis 3), ma limit 2 GB
i jeden typ geometrii na plik. Do Shapefile dodawaj `-lco ENCODING=UTF-8` (albo `CP1250`, gdy wymaga tego stary
program) i przekazuj odbiorcy komplet `.shp .shx .dbf .prj .cpg`. GeoJSON dla stron WWW zapisuj w EPSG:4326 —
z warstwy w 2180 ogr2ogr zapisze współrzędne w metrach z polem `crs`, którego biblioteki mapowe nie czytają.

**Układ współrzędnych.** Długości i powierzchnie licz w EPSG:2180 albo strefie układu 2000 (EPSG:2176–2179), nie
w 4326 ani 3857. Plik bez `.prj` wymaga `-s_srs`; układ ustal ze źródła i z zakresu współrzędnych (strefa 2000:
X rzędu 5 500 000–8 500 000, PL-1992: 100 000–900 000) — zły `-s_srs` przesuwa dane o setki kilometrów bez błędu.
`-a_srs` tylko opisuje układ, nie przelicza współrzędnych.

**Istniejący plik wynikowy.** Dla GeoPackage `ogr2ogr` bez `-update` tworzy plik od nowa i usuwa wszystkie
istniejące w nim warstwy, bez ostrzeżenia i z kodem 0 (przepis 5). Nową warstwę do istniejącego pliku dopisuj
`-update -nln warstwa`, obiekty do istniejącej warstwy `-append -nln warstwa`, a zastąpienie jednej warstwy
`-update -overwrite -nln warstwa`. Po każdej zmianie sprawdź `ogrinfo -so plik`.

**Nazwa warstwy z SQL.** Bez `-nln` wynik `-sql` trafia do warstwy o nazwie `SELECT`. Zawsze podawaj `-nln`.
Nazwa kolumny geometrii zależy od formatu: `geom` w GPKG, `geometry` w GeoJSON i SQLite (`ogrinfo -so -al`
pokazuje `Geometry Column`).

**Geometrie niepoprawne.** Samoprzecinający się wielobok ma `ST_IsValid = 0` i powierzchnię 0, a analiza nie
zgłasza błędu. Napraw go `-makevalid`; typ może się zmienić na `MultiPolygon` (przepis 4), więc format i warstwa
docelowa muszą go przyjąć (`-nlt PROMOTE_TO_MULTI`).

## 5. Przepisy

Przepisy tworzą trzy punkty miast skryptem `scripts/miasta-probne.sh` (EPSG:4326, polskie znaki, długa nazwa pola).

### Przepis 1: wersja

```bash przepis
ogr2ogr --version
# opcja-spoza-pomocy: --version — ogr2ogr --help-general
# oczekiwane: GDAL 3.12.2
```

### Przepis 2: GeoJSON do GeoPackage w PL-1992

```bash przepis
sh "$SKILL_DIR/scripts/miasta-probne.sh" miasta.geojson
ogr2ogr -f GPKG -t_srs EPSG:2180 -nln miasta miasta.gpkg miasta.geojson
ogrinfo -so -al miasta.gpkg | grep -E 'Feature Count|Geometry Column|ID\["EPSG",2180\]'
ogrinfo -q -dialect sqlite -sql "SELECT ST_AsText(geom) AS wkt FROM miasta WHERE ludnosc = 127000" miasta.gpkg | grep wkt
# oczekiwane: Feature Count: 3
# oczekiwane: Geometry Column = geom
# oczekiwane: POINT(423953.46
```

### Przepis 3: Shapefile i polskie znaki

```bash przepis
sh "$SKILL_DIR/scripts/miasta-probne.sh" miasta.geojson
ogr2ogr -f "ESRI Shapefile" domyslny.shp miasta.geojson 2>/dev/null
ogr2ogr -f "ESRI Shapefile" -lco ENCODING=UTF-8 utf8.shp miasta.geojson 2>/dev/null
for f in domyslny utf8; do echo "$f: $(ogrinfo -q -al $f.shp | grep nazwa_miej | head -1)"; done
# oczekiwane: domyslny:   nazwa_miej (String) = ?ód?
# oczekiwane: utf8:   nazwa_miej (String) = Łódź
```

### Przepis 4: naprawa geometrii

```bash przepis
cat > zle.geojson <<'KONIEC'
{"type":"FeatureCollection","features":[{"type":"Feature","properties":{"id":1},"geometry":{"type":"Polygon","coordinates":[[[0,0],[10,10],[10,0],[0,10],[0,0]]]}}]}
KONIEC
ogr2ogr -makevalid naprawione.geojson zle.geojson
for f in zle naprawione; do
  ogrinfo -q -dialect sqlite -sql "SELECT ST_IsValid(geometry) AS ok, ST_Area(geometry) AS pole, ST_GeometryType(geometry) AS typ FROM zle" $f.geojson 2>/dev/null | grep -E 'ok|pole|typ' | tr -s ' \n' ' '; echo
done
# oczekiwane: ok (Integer) = 0 pole (Real) = 0 typ (String) = POLYGON
# oczekiwane: ok (Integer) = 1 pole (Real) = 50 typ (String) = MULTIPOLYGON
```

Warstwa w pliku GeoJSON nazywa się jak plik źródłowy (`zle`), stąd ta sama nazwa w obu zapytaniach.

### Przepis 5: istniejący GeoPackage — -update zamiast nadpisania

```bash przepis
sh "$SKILL_DIR/scripts/miasta-probne.sh" miasta.geojson
ogr2ogr -nln a projekt.gpkg miasta.geojson
ogr2ogr -update -nln b projekt.gpkg miasta.geojson
echo "z -update: $(ogrinfo -q projekt.gpkg | tr '\n' ' ')"
ogr2ogr -nln c projekt.gpkg miasta.geojson
echo "bez -update: $(ogrinfo -q projekt.gpkg | tr '\n' ' ')"
# oczekiwane: z -update: 1: a (Point) 2: b (Point)
# oczekiwane: bez -update: 1: c (Point)
```

### Przepis 6: filtr SQL z nazwą warstwy

```bash przepis
sh "$SKILL_DIR/scripts/miasta-probne.sh" miasta.geojson
ogr2ogr -f GPKG duze.gpkg miasta.geojson -nln duze_miasta -dialect sqlite -sql "SELECT * FROM miasta WHERE ludnosc > 500000"
ogrinfo -so -al duze.gpkg | grep -E 'Layer name|Feature Count'
# oczekiwane: Layer name: duze_miasta
# oczekiwane: Feature Count: 2
```

### Przepis 7: punkty z pliku CSV

```bash przepis
printf 'nazwa,lon,lat\nOpole,17.9236,50.6668\nNysa,17.3328,50.4741\n' > adresy.csv
ogr2ogr -f GPKG -oo X_POSSIBLE_NAMES=lon -oo Y_POSSIBLE_NAMES=lat -a_srs EPSG:4326 -nln adresy adresy.gpkg adresy.csv
ogrinfo -so -al adresy.gpkg | grep -E 'Geometry: |Feature Count'
# oczekiwane: Geometry: Point
# oczekiwane: Feature Count: 2
```

## 6. Typowe zadania

```bash
# warstwa klienta z PL-2000 strefa 7 bez .prj do PL-1992
ogr2ogr -f GPKG -s_srs EPSG:2178 -t_srs EPSG:2180 -nln dzialki dzialki-2180.gpkg dzialki.shp
# GeoJSON na stronę WWW (zawsze 4326), tylko wybrane pola
ogr2ogr -f GeoJSON -t_srs EPSG:4326 -select nazwa,typ www.geojson dzialki-2180.gpkg dzialki
# Shapefile dla starego oprogramowania
ogr2ogr -f "ESRI Shapefile" -lco ENCODING=CP1250 dla-klienta.shp dzialki-2180.gpkg dzialki
# wgranie do PostGIS (hasło z ~/.pgpass albo PGPASSWORD, nie w poleceniu)
ogr2ogr -f PostgreSQL PG:"host=127.0.0.1 dbname=gis user=gis" -nln dzialki -lco GEOMETRY_NAME=geom dzialki-2180.gpkg
```

## 7. Kontrola wyniku

1. `ogrinfo -so -al wynik`: nazwa warstwy, liczba obiektów, typ geometrii, układ, zasięg (`Extent`), pola.
2. Liczba obiektów zgodna ze źródłem (po filtrze — mniejsza, nigdy większa).
3. Zasięg w oczekiwanym rzędzie wielkości: stopnie dla 4326, metry setek tysięcy dla 2180.
4. Tekst z polskimi znakami odczytany z wyniku, nie tylko ze źródła.

## 8. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zniknęły inne warstwy GeoPackage | zapis bez `-update` tworzy plik od nowa | `-update -nln …` |
| obiekty zdublowane | ponowny `-append` | `-update -overwrite` dla powtórki |
| „?ód?” w Shapefile | domyślne kodowanie ISO-8859-1 | `-lco ENCODING=UTF-8` albo GPKG |
| `Normalized/laundered field name` | limit 10 znaków nazwy pola w SHP | GPKG albo krótkie nazwy |
| warstwa nazywa się `SELECT` | `-sql` bez `-nln` | `-nln` |
| powierzchnia 0 | niepoprawny wielobok | `-makevalid` |
| punkty w oceanie na mapie WWW | GeoJSON w 2180 albo zamienione osie | `-t_srs EPSG:4326`; sprawdź kolumny lon i lat |
| dane przesunięte o setki km | zły `-s_srs` | układ ze źródła i zakresu współrzędnych |

## 9. Pliki paczki

- `scripts/miasta-probne.sh` — zapisuje trzy punkty miast z polskimi znakami; użyj do prób i w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ogr2ogr` · danaco-id-0157 · plik `SKILL.md`
