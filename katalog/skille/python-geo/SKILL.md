---
name: python-geo
description: "Python 3.13.15 środowiska geo (polecenie python-geo): geopandas 1.1.4, shapely 2.1.2, pyogrio 0.13, rasterio 1.5.1, pyproj 3.8.0, folium 0.20, osmnx 2.1.1, contextily 1.7.1 — analiza warstw GIS w kodzie: reprojekcja do EPSG:2180 i stref układu 2000, odległości i powierzchnie w metrach, złączenia przestrzenne, naprawa geometrii, rastry GeoTIFF (maska, nodata, próbkowanie), mapy HTML. Używaj zawsze, gdy analiza przestrzenna ma kilka kroków, łączy warstwy albo raster z poligonami, gdy trzeba policzyć odległość lub powierzchnię działki albo zrobić mapę interaktywną. Pojedynczą konwersję robi ogr2ogr, raster gdalwarp, algorytm GIS qgis_process."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0199
  program: python-geo
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, geopandas 1.1.4"
---

# python-geo

Interpreter z bibliotekami GIS. Najważniejsza decyzja przed każdą operacją to układ współrzędnych:
odległości i powierzchnie licz wyłącznie w układzie metrycznym.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-geo` → `/danaco-nexus/danaco-programs/kod/python-geo/srodowisko/bin/python` |
| biblioteki | geopandas 1.1.4, shapely 2.1.2, pyogrio 0.13.0, rasterio 1.5.1, pyproj 3.8.0, folium 0.20.0, osmnx 2.1.1, contextily 1.7.1 |
| sieć | tylko `osmnx` (Overpass, odpowiedź bywa dziesiątki sekund) i `contextily` (kafelki podkładu) |
| pamięć podręczna osmnx | `./cache` w katalogu bieżącym — uruchamiaj z katalogu projektu albo ustaw `ox.settings.cache_folder` |

Kiedy co innego: jedna konwersja formatu lub układu — `ogr2ogr`; reprojekcja i mozaika rastrów — `gdalwarp`;
algorytm GIS bez kodu (bufor, przecięcie) — `qgis_process`; dane OSM — `osmium`; kafelki — `tippecanoe`,
`planetiler`; tabele bez geometrii — `python-dane`, `duckdb`.

## Układy współrzędnych

| EPSG | Co to | Kiedy |
|---|---|---|
| 4326 | WGS84, stopnie | wymiana danych (GPS, GeoJSON, API, folium); nigdy do odległości i powierzchni |
| 2180 | PL-1992, metry | analizy dla całej Polski |
| 2176–2179 | PL-2000 strefy 5–8, metry | geodezja, działki; dane od geodetów zwykle w strefie 2000 |
| 3857 | Web Mercator | tylko wyświetlanie kafelków; odległości zawyżone o około 60% w Polsce |

Rozpoznanie układu bez metadanych: współrzędna wschodnia z cyfrą strefy na początku (5 500 000–8 500 000)
to strefa 2000, wartości 400 000–800 000 to 1992. Nie zgaduj — złe źródłowe EPSG przesuwa dane o setki kilometrów bez błędu.

## Przepisy

### Odległość: geodezyjna, EPSG:2180 i błąd Web Mercator

```bash przepis
python-geo - <<'PY' 2>/dev/null
import geopandas as gpd
from pyproj import Geod
from shapely.geometry import Point
p = gpd.GeoSeries([Point(21.0122, 52.2297), Point(19.9450, 50.0647)], crs=4326)
print("geod", round(Geod(ellps="GRS80").inv(21.0122, 52.2297, 19.9450, 50.0647)[2] / 1000, 2))
for epsg in (2180, 3857):
    q = p.to_crs(epsg)
    print(epsg, round(q.iloc[0].distance(q.iloc[1]) / 1000, 2))
PY
# oczekiwane: geod 252.16
# oczekiwane: 2180 252.02
# oczekiwane: 3857 402.22
```

### Kolejność osi w pyproj

```bash przepis
python-geo -c '
from pyproj import Transformer
t = Transformer.from_crs("EPSG:4326", "EPSG:2180")
print("bez always_xy", [round(v) for v in t.transform(21.0122, 52.2297)])
t = Transformer.from_crs("EPSG:4326", "EPSG:2180", always_xy=True)
print("always_xy", [round(v, 1) for v in t.transform(21.0122, 52.2297)])'
# oczekiwane: bez always_xy [-2570153, 4102686]
# oczekiwane: always_xy [637382.2, 486757.2]
```

Bez `always_xy=True` pyproj stosuje kolejność osi z definicji układu (4326: szerokość, długość) i daje
współrzędne poza Polską. W danych geodezyjnych kolumna „X” to zwykle północ.

### Złączenie przestrzenne: zero wierszy przy różnych układach

```bash przepis
python-geo "$SKILL_DIR/scripts/warstwy-probne.py" .
python-geo - <<'PY' 2>/dev/null
import geopandas as gpd
p, s = gpd.read_file("punkty.geojson"), gpd.read_file("strefy.gpkg")
print("rozne uklady:", len(gpd.sjoin(p, s, predicate="within")))
j = gpd.sjoin(p.to_crs(s.crs), s, predicate="within", how="left")
print("po to_crs:", j["kod"].fillna("brak").tolist(), "powierzchnia km2:", s.area.iloc[0] / 1e6)
PY
# oczekiwane: rozne uklady: 0
# oczekiwane: po to_crs: ['WA', 'KR', 'brak'] powierzchnia km2: 400.0
```

Przy różnych układach geopandas tylko ostrzega i zwraca 0 wierszy. Przed `sjoin`, `overlay`, `clip` zawsze
`assert a.crs == b.crs`; `how="left"` pokazuje obiekty poza poligonami — podaj ich liczbę w raporcie.

### Raster: nodata, średnia i wartości w punktach

```bash przepis
python-geo "$SKILL_DIR/scripts/nmt-probny.py" nmt.tif
python-geo - <<'PY'
import rasterio
with rasterio.open("nmt.tif") as r:
    print("srednia", float(r.read(1, masked=True).mean()), "z nodata", float(r.read(1).mean()))
    print("punkty", [float(v[0]) for v in r.sample([(500005, 300035), (500035, 300005)])])
PY
# oczekiwane: srednia 20.0 z nodata -2484.75
# oczekiwane: punkty [10.0, 30.0]
```

`read(1, masked=True)` i `rasterio.mask.mask(..., filled=False)` pomijają nodata; bez tego średnia jest
bezużyteczna. Poligony do maskowania przelicz do `src.crs`.

### Geometria niepoprawna i mapa HTML

```bash przepis
python-geo - <<'PY'
import folium
from shapely.geometry import Polygon
from shapely.validation import make_valid
k = Polygon([(0, 0), (10, 10), (10, 0), (0, 10)])
print(k.is_valid, k.area, make_valid(k).geom_type, make_valid(k).area)
m = folium.Map(location=[52.2297, 21.0122], zoom_start=6)
folium.Marker([52.2297, 21.0122], tooltip="Warszawa").add_to(m)
m.save("mapa.html")
PY
grep -c 'Warszawa' mapa.html
# oczekiwane: False 0.0 MultiPolygon 50.0
# oczekiwane: 1
```

Geometria „kokardka” ma po cichu powierzchnię 0. Kontrola przed analizą: `gdf.is_valid.all()`. folium
przyjmuje dane w 4326; kafelki mapy pobiera przeglądarka odbiorcy, podkład OSM wymaga atrybucji.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odległość w stopniach albo zawyżona o 60% | liczona w 4326 albo 3857 | `to_crs(2180)` lub `Geod.inv` |
| współrzędne około −2 570 000 | zamieniona kolejność osi | `always_xy=True` |
| `sjoin` zwraca 0 wierszy | różne układy warstw | `to_crs` przed złączeniem |
| powierzchnia 0 | geometria niepoprawna | `make_valid` |
| średnia rastra ujemna | nodata liczone jako liczba | `masked=True` |
| GeoJSON bez CRS w metrach | geopandas przyjmuje 4326 | `set_crs(2180, allow_override=True)` |
| obcięte nazwy pól, krzaki | zapis do Shapefile | GeoPackage (`driver="GPKG"`) |
| osmnx długo nie odpowiada | Overpass przeciążony | mniejszy obszar albo wycinek Geofabrik i `osmium` |

## Pliki paczki

- `scripts/warstwy-probne.py` — zapisuje punkty w EPSG:4326 i strefy w EPSG:2180; do prób złączeń i reprojekcji.
- `scripts/nmt-probny.py` — zapisuje mały NMT GeoTIFF z nodata; do prób maskowania, średnich i próbkowania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-geo` · danaco-id-0199 · plik `SKILL.md`
