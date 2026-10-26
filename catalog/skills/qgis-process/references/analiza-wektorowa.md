---
skill: qgis-process
danaco-id: danaco-id-0203
program: qgis_process
plik: references/analiza-wektorowa.md
temat: "Analiza wektorowa w qgis_process: układy współrzędnych i jednostki, reprojekcja, bufor, centroidy, przecięcie, geometrie mieszane"
---

# Analiza wektorowa w qgis_process

## Kiedy czytać ten plik

Czytaj go, gdy planujesz łańcuch operacji na warstwach wektorowych (reprojekcja, bufor, centroidy, przecięcie),
gdy wynik bufora ma złą skalę, gdy GDAL ostrzega o mieszanych typach geometrii, albo gdy musisz dobrać układ
współrzędnych dla obszaru. Środowisko uruchomieniowe opisuje `references/pulapki-srodowiska.md`.

## Układ współrzędnych i jednostki

Odległość w algorytmach takich jak `native:buffer` jest zawsze w jednostkach układu współrzędnych warstwy
wejściowej. Dla GeoJSON w WGS84 (EPSG:4326) są to stopnie, więc `DISTANCE=100` oznaczałoby 100 stopni. Dlatego
w łańcuchu analizy reprojekcja idzie przed buforem:

1. Przelicz warstwę na układ w metrach: dla Polski EPSG:2180; dla innych obszarów strefa UTM.
2. Dopiero na warstwie w metrach policz bufor i inne miary.
3. Wynik, jeśli ma trafić do mapy internetowej, przelicz z powrotem na EPSG:4326.

Strefę UTM dobierz z długości geograficznej: `floor((lon + 180) / 6) + 1`. Przykład: Monako leży w strefie 32N,
więc EPSG:32632. W Polsce zwykle wystarcza EPSG:2180.

## Algorytmy używane najczęściej

| Algorytm | Do czego | Najważniejsze parametry |
|---|---|---|
| `native:reprojectlayer` | przeliczenie układu | `INPUT`, `TARGET_CRS`, `OUTPUT` |
| `native:buffer` | bufor wokół obiektów | `INPUT`, `DISTANCE`, `SEGMENTS`, `DISSOLVE`, `OUTPUT` |
| `native:centroids` | punkt w środku każdego obiektu | `INPUT`, `OUTPUT` |
| `native:intersection` | część wspólna dwóch warstw | `INPUT`, `OVERLAY`, `OUTPUT` |

Pełną listę parametrów algorytmu wypisuje `qgis_process help ALGORYTM_ID`. Zgodność opisu z tym, co przyjmuje
`run`, potwierdzono dla czterech algorytmów z tabeli. Domyślna wartość `DISTANCE` to 10 i nie ma jednostki:
jednostka zależy od warstwy.

Lista dostępnych algorytmów (natywnych jest ponad 240; filtrowanie po nazwie):

```bash
sh "$SKILL_DIR/scripts/qgis.sh" list | grep -iE "buffer|centroid|reproject|intersect"
```

Wynik pomiaru: 12 pozycji, m.in. `native:buffer`, `native:centroids`, `native:reprojectlayer`,
`native:intersection`, `native:multiringconstantbuffer`, `native:singlesidedbuffer`.

## Reprojekcja

```bash
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=punkty.geojson TARGET_CRS=EPSG:2180 OUTPUT=punkty-2180.gpkg
```

Liczba obiektów zostaje zachowana, a zmienia się tylko geometria. Sprawdź to poleceniem
`ogrinfo -al -so wynik.gpkg | grep "Feature Count"`.

## Bufor

Bufor liczony na warstwie w metrach daje promień w metrach. `DISSOLVE=false` zostawia osobny bufor dla każdego
obiektu (liczba obiektów bez zmian), `DISSOLVE=true` scala wszystkie w jeden obiekt. Dla dużych warstw
rozpuszczenie zmniejsza rozmiar wyniku. `SEGMENTS` steruje gładkością łuków: większa liczba daje gładszy
bufor i większy plik.

## Centroidy

`native:centroids` zwraca jeden punkt na obiekt, we współrzędnych warstwy wejściowej. Typowe zastosowanie to
zamiana poligonów budynków na punkty do etykiet na mapie lub geokodowania.

## Przecięcie

`native:intersection` zwraca części obiektów wejściowych leżące w obiektach nakładki, z podziałem geometrii
na granicy. Liczba obiektów wyniku nie jest prostym podzbiorem wejścia. Obie warstwy muszą być w tym samym
układzie współrzędnych. Przykład zastosowania: odcinki dróg w promieniu 15 m od budynków (analiza hałasu lub
bezpieczeństwa). Pomiar: z 5066 odcinków dróg zostało 4440 po przecięciu z buforem 15 m.

## Geometrie mieszane

Eksport z OSM przez `osmium export` domyślnie zapisuje punkty, linie i wieloboki naraz. Narzędzie odbierające,
takie jak `qgis_process` przy zapisie do GeoPackage, ostrzega wtedy komunikatem „A geometry of type LINESTRING/
MULTIPOLYGON is inserted into layer ... of geometry type POINT”. GeoPackage dopuszcza mieszane typy, więc operacja
kończy się poprawnie, ale warto temu zapobiec: przy eksporcie z `osmium` dodaj `--geometry-types=polygon`.

## Gdy wystarcza ogr2ogr

Do jednorazowej konwersji formatu (SHP, GeoJSON, GPKG, KML) albo przeliczenia układu pojedynczego pliku prostszy
jest `ogr2ogr`. `qgis_process` ma sens, gdy potrzebny jest konkretny algorytm analityczny (bufor, przecięcie,
agregacja). Analiza w kodzie z wieloma krokami i pełną kontrolą należy do `python-geo`.

## Weryfikacja wyniku

1. Liczba obiektów: `ogrinfo -al -so wynik.gpkg | grep "Feature Count"`. Spadek po filtrze jest oczekiwany,
   wzrost jest sygnałem błędu w poleceniu.
2. Typ geometrii: `ogrinfo -al -so wynik.gpkg | grep "Geometry"`.
3. Układ współrzędnych: `ogrinfo -al -so wynik.gpkg | grep -i "id\["` lub opis układu w wyniku.
4. Rząd wielkości: porównaj wymiary bufora z oczekiwanymi w metrach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qgis-process` · danaco-id-0203 · plik `references/analiza-wektorowa.md`
