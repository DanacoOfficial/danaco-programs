---
name: qgis-process
description: "qgis_process (QGIS 3.40.15 LTR): algorytmy QGIS, GDAL i GRASS uruchamiane z wiersza poleceń, bez okna: bufory, centroidy, przecięcia, reprojekcja, operacje na rastrach. OBOWIĄZKOWO użyj, gdy trzeba wykonać analizę przestrzenną warstwy, policzyć bufor wokół obiektów, przeciąć dwie warstwy, przeliczyć układ współrzędnych albo przetworzyć shapefile lub GeoJSON konkretnym algorytmem Processing. Na serwerze wymaga zmiennej QT_QPA_PLATFORM=offscreen, a dla algorytmów gdal i grass także ścieżki PYTHONPATH. Do prostych konwersji formatów wystarczy ogr2ogr, a do wieloetapowej analizy w kodzie python-geo."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program qgis_process (QGIS): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0203
  program: qgis_process
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.40.15"
---

# qgis_process

Skill opisuje polecenie `qgis_process`, czyli wiersz poleceń silnika Processing z QGIS 3.40.15 „Bratislava”
(LTR), zainstalowanego na serwerze danaco-nexus. Program wykonuje algorytmy analizy przestrzennej bez okna
graficznego.

## Do czego służy

`qgis_process` uruchamia algorytmy QGIS (natywne, GDAL i GRASS) na warstwach wektorowych i rastrowych bez
interfejsu graficznego. Nazwy algorytmów i parametrów są takie same jak w oknie Processing w QGIS, a
dokumentacja wbudowana (`qgis_process help ID`) zgadza się z tym, co przyjmuje `run`.

Najczęstsze zastosowania:

- bufor wokół obiektów (`native:buffer`),
- centroidy obiektów (`native:centroids`),
- przecięcie dwóch warstw (`native:intersection`),
- reprojekcja warstwy do innego układu współrzędnych (`native:reprojectlayer`),
- operacje na rastrach (algorytmy `gdal:` po dodaniu ścieżki Pythona),
- dowolny z ponad 240 algorytmów natywnych, których listę wypisuje `qgis_process list`.

Program działa na CPU, bez sieci, a dane czyta i zapisuje w plikach (GeoJSON, GeoPackage, Shapefile i inne
formaty obsługiwane przez GDAL).

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| analiza przestrzenna warstwy konkretnym algorytmem | `qgis_process` | bufor, przecięcie, agregacja |
| bufor wokół obiektów | `qgis_process` | po reprojekcji do metrów |
| przetworzenie shapefile lub GeoJSON algorytmem GIS | `qgis_process` | |
| prosta konwersja formatu (SHP, GeoJSON, GPKG, KML) | `ogr2ogr` | prostszy niż `native:reprojectlayer` |
| przeliczenie układu pojedynczego pliku | `ogr2ogr` | |
| reprojekcja, przycięcie lub mozaikowanie rastrów | `gdalwarp` | |
| analiza w kodzie z wieloma krokami | `python-geo` | pełna kontrola (geopandas, shapely, rasterio) |
| filtrowanie i wycinanie danych OSM | `osmium` | przed analizą |
| kafelki wektorowe z GeoJSON | `tippecanoe` | po analizie |
| kafelki wprost z pliku OSM | `planetiler` | |
| wyznaczanie tras i geokodowanie | `graphhopper`, `photon` | osobne serwery na danych OSM |

Zasada rozstrzygania: jeśli zadanie sprowadza się do konwersji formatu lub układu, użyj `ogr2ogr`. Jeśli
potrzebny jest konkretny algorytm analityczny, użyj `qgis_process`.

### Czego qgis_process nie robi

- Nie renderuje map ani kafelków rastrowych.
- Nie wyznacza tras ani nie geokoduje adresów.
- Nie zastępuje analizy w kodzie, gdy potrzebna jest logika między krokami.
- Domyślnie nie ma algorytmów `gdal:` i `grass:` na tym serwerze (patrz niżej).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `qgis_process` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/qgis_process` (nakładka na `/usr/bin/qgis_process`) |
| Wersja | QGIS 3.40.15 „Bratislava” (LTR) |
| Pakiety | `qgis`, `qgis-provider-grass`, `python3-qgis` |
| Interpreter Pythona w QGIS | wbudowany Python 3.14.4, odrębny od systemowego `python3` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `qgis_process --version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`.

## Dwie obowiązkowe poprawki środowiska

### 1. Platforma Qt bez ekranu

Bez zmiennej `QT_QPA_PLATFORM=offscreen` program na serwerze bez ekranu kończy się sygnałem SIGABRT (kod 134).
Ustawiaj ją przed każdym wywołaniem. Skrypt `scripts/qgis.sh` robi to za Ciebie.

### 2. Dostawcy GDAL i GRASS

Domyślnie widoczni są tylko dostawcy natywni (248 algorytmów) i `3d:tessellate`. Dla algorytmów `gdal:` i
`grass:` ustaw `PYTHONPATH=/usr/lib/python3/dist-packages` (skrypt: opcja `--gdal`). Gdy potrzebujesz tylko
algorytmów natywnych, dodaj globalną opcję `--no-python`, która przyspiesza start i usuwa szum ostrzeżeń SIP
(skrypt robi to domyślnie).

Opis przyczyn i diagnostyki: `references/pulapki-srodowiska.md`.

## Zasady uruchamiania

1. **Zawsze `QT_QPA_PLATFORM=offscreen`.** Najprościej przez `scripts/qgis.sh`.
2. **Flagi globalne przed podkomendą.** `qgis_process --no-python run ALGORYTM -- PARAM=WARTOŚĆ`.
3. **Parametry po `--`.** Każdy w postaci `KLUCZ=WARTOŚĆ`.
4. **Najpierw `help`.** `qgis_process help ALGORYTM_ID` wypisuje parametry z typami i wartościami domyślnymi.
5. **Reprojekcja przed buforem.** Odległość jest w jednostkach układu warstwy; dla stopni DISTANCE=100 to 100 stopni.
6. **Wyjście do pliku.** W piaskownicy wraca ostatnie 6000 znaków wyjścia; długie logi przekieruj do pliku.
7. **Filtruj listę.** Pełna lista ma 259 wierszy; używaj `grep` po nazwie.
8. **Wyniki w katalogu projektu.** Nie zapisuj do katalogu programów ani katalogu domowego.

## Struktura wywołania

```
qgis_process [--no-python] [--json] [--verbose] run ALGORYTM_ID -- PARAM=WARTOŚĆ [PARAM2=...]
qgis_process [--no-python] help ALGORYTM_ID
qgis_process [--no-python] list
```

| Element | Znaczenie |
|---|---|
| `--no-python` | tylko algorytmy natywne, szybszy start, bez szumu SIP |
| `--json` | wynik w formacie JSON |
| `--verbose` | więcej informacji w logu |
| `run` | uruchamia algorytm |
| `help` | wypisuje parametry algorytmu |
| `list` | wypisuje dostępne algorytmy |

## Algorytmy używane najczęściej

| Algorytm | Do czego | Parametry |
|---|---|---|
| `native:reprojectlayer` | przeliczenie układu | `INPUT`, `TARGET_CRS`, `OUTPUT` |
| `native:buffer` | bufor | `INPUT`, `DISTANCE`, `SEGMENTS`, `DISSOLVE`, `OUTPUT` |
| `native:centroids` | centroidy | `INPUT`, `OUTPUT` |
| `native:intersection` | przecięcie | `INPUT`, `OVERLAY`, `OUTPUT` |
| `gdal:buffervectors` | bufor przez GDAL | `INPUT`, `DISTANCE`, `OUTPUT` (wymaga `PYTHONPATH`) |

Opis algorytmów, układów współrzędnych i geometrii mieszanych: `references/analiza-wektorowa.md`.

## Przepisy

Przepisy uruchamiane tworzą dane skryptem `scripts/dane-probne.sh` (trzy warstwy GeoJSON w EPSG:4326:
`punkty.geojson`, `budynki.geojson`, `drogi.geojson`) i wywołują `qgis_process` przez `scripts/qgis.sh`.
Wynik sprawdzają poleceniem `ogrinfo -al -so`.

### Przepis 1: wersja programu

```bash przepis
QT_QPA_PLATFORM=offscreen qgis_process --version 2>&1 | grep -o '3.40.15' | sort -u
# oczekiwane: 3.40.15
```

### Przepis 2: lista algorytmów i filtr po nazwie

```bash przepis
sh "$SKILL_DIR/scripts/qgis.sh" list | grep -o 'native:buffer' | sort -u
# oczekiwane: native:buffer
```

### Przepis 3: pomoc algorytmu

```bash przepis
sh "$SKILL_DIR/scripts/qgis.sh" help native:buffer | grep -o 'DISTANCE' | sort -u
# oczekiwane: DISTANCE
```

### Przepis 4: reprojekcja do układu w metrach

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=dane/punkty.geojson TARGET_CRS=EPSG:2180 OUTPUT=punkty-2180.gpkg > reprojekcja.log 2>&1
ogrinfo -al -so punkty-2180.gpkg | grep 'Feature Count'
# oczekiwane: Feature Count: 3
```

### Przepis 5: bufor w metrach po reprojekcji

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=dane/punkty.geojson TARGET_CRS=EPSG:2180 OUTPUT=punkty-2180.gpkg > reprojekcja.log 2>&1
sh "$SKILL_DIR/scripts/qgis.sh" run native:buffer -- INPUT=punkty-2180.gpkg DISTANCE=500 SEGMENTS=8 DISSOLVE=false OUTPUT=bufory.gpkg > bufor.log 2>&1
ogrinfo -al -so bufory.gpkg | grep 'Feature Count'
# oczekiwane: Feature Count: 3
```

### Przepis 6: bufor z rozpuszczeniem

Z opcją `DISSOLVE=true` wszystkie bufory scalają się w jeden obiekt.

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=dane/punkty.geojson TARGET_CRS=EPSG:2180 OUTPUT=punkty-2180.gpkg > reprojekcja.log 2>&1
sh "$SKILL_DIR/scripts/qgis.sh" run native:buffer -- INPUT=punkty-2180.gpkg DISTANCE=500 SEGMENTS=8 DISSOLVE=true OUTPUT=bufor-jeden.gpkg > bufor.log 2>&1
ogrinfo -al -so bufor-jeden.gpkg | grep 'Feature Count'
# oczekiwane: Feature Count: 1
```

### Przepis 7: centroidy budynków

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/qgis.sh" run native:centroids -- INPUT=dane/budynki.geojson OUTPUT=centroidy.geojson > centroidy.log 2>&1
ogrinfo -al -so centroidy.geojson | grep -E 'Feature Count|Geometry'
# oczekiwane: Feature Count: 2
```

### Przepis 8: przecięcie dróg z buforem budynków

Droga z `dane/drogi.geojson` przecina pierwszy budynek, a drugi leży daleko. Przecięcie zwraca jeden odcinek.

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=dane/budynki.geojson TARGET_CRS=EPSG:2180 OUTPUT=budynki-2180.gpkg > r1.log 2>&1
sh "$SKILL_DIR/scripts/qgis.sh" run native:reprojectlayer -- INPUT=dane/drogi.geojson TARGET_CRS=EPSG:2180 OUTPUT=drogi-2180.gpkg > r2.log 2>&1
sh "$SKILL_DIR/scripts/qgis.sh" run native:buffer -- INPUT=budynki-2180.gpkg DISTANCE=15 SEGMENTS=8 DISSOLVE=false OUTPUT=bufor-budynkow.gpkg > bufor.log 2>&1
sh "$SKILL_DIR/scripts/qgis.sh" run native:intersection -- INPUT=drogi-2180.gpkg OVERLAY=bufor-budynkow.gpkg OUTPUT=drogi-blisko.gpkg > przeciecie.log 2>&1
ogrinfo -al -so drogi-blisko.gpkg | grep 'Feature Count'
# oczekiwane: Feature Count: 1
```

### Przepis 9: algorytmy GDAL po dodaniu ścieżki Pythona

```bash przepis
sh "$SKILL_DIR/scripts/qgis.sh" --gdal list | grep -o 'gdal:buffervectors' | sort -u
# oczekiwane: gdal:buffervectors
```

### Przepis 10: uruchomienie algorytmu gdal: na warstwie

```bash przepis-bez-uruchomienia
# powód: wynik GeoPackage jest duży (bufor bez rozpuszczenia), a przepis wymaga warstwy wejściowej klienta
sh "$SKILL_DIR/scripts/qgis.sh" --gdal run gdal:buffervectors -- INPUT=budynki.geojson DISTANCE=10 OUTPUT=bufor-gdal.gpkg
```

### Przepis 11: seria warstw w pętli

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu warstw klienta w zmiennej KATALOG i zapisuje wyniki obok nich
for plik in "$KATALOG"/*.geojson; do
  sh "$SKILL_DIR/scripts/qgis.sh" run native:centroids -- INPUT="$plik" OUTPUT="${plik%.geojson}-centroidy.geojson" > /dev/null 2>&1
done
```

### Przepis 12: pokaz awarii bez platformy offscreen

```bash przepis-bez-uruchomienia
# powód: celowo wywołuje awarię programu (kod 134) i zrzut pamięci, co nie nadaje się do automatycznego sprawdzania
env -u DISPLAY -u QT_QPA_PLATFORM qgis_process list
```

## Scenariusze zleceń

### A. Bufor w metrach wokół obiektów

1. Sprawdź układ warstwy (`ogrinfo -al -so`). GeoJSON jest zwykle w stopniach.
2. Przelicz warstwę na układ w metrach (`native:reprojectlayer`, w Polsce EPSG:2180).
3. Uruchom `native:buffer` z `DISTANCE` w metrach i `DISSOLVE` według potrzeby.
4. Sprawdź liczbę obiektów i rozmiar pliku.

### B. Co leży blisko czego

1. Przelicz obie warstwy do tego samego układu w metrach.
2. Policz bufor wokół warstwy odniesienia.
3. Uruchom `native:intersection` z drugą warstwą jako `INPUT` i buforem jako `OVERLAY`.
4. Odczytaj liczbę obiektów i porównaj z oczekiwaniem; liczba nie musi być podzbiorem wejścia.

### C. Poligony na punkty

1. Uruchom `native:centroids` na warstwie poligonowej.
2. Sprawdź, że wynik ma geometrię punktową i tyle obiektów, ile wejście.
3. Użyj wyniku do etykiet na mapie lub geokodowania.

### D. Algorytm z grupy GDAL

1. Dodaj `--gdal` (lub `PYTHONPATH`) i sprawdź, że algorytm jest na liście.
2. Uruchom `help`, żeby poznać parametry.
3. Uruchom `run` i sprawdź wynik.

### E. Dane do kafelków

1. Wykonaj analizę w `qgis_process`.
2. Przelicz wynik do EPSG:4326 (`native:reprojectlayer` lub `ogr2ogr`).
3. Zbuduj kafelki programem `tippecanoe`.

## Najczęstsze pułapki

1. **Brak `QT_QPA_PLATFORM=offscreen`.** Program kończy się sygnałem (kod 134) zamiast błędem.
2. **Algorytm `gdal:` nie istnieje.** Brak `PYTHONPATH`; komunikat `Algorithm gdal:X not found!`.
3. **Odległość w stopniach.** `DISTANCE=100` na warstwie w WGS84 to 100 stopni.
4. **Mieszane typy geometrii.** Ostrzeżenie GDAL przy zapisie; przy eksporcie z OSM dodaj
   `--geometry-types=polygon`.
5. **Duże pliki buforów.** Bufor bez rozpuszczenia na tysiącach obiektów daje megabajty; użyj `DISSOLVE=true`.
6. **Zalane wyjście.** Lista ma 259 wierszy; filtruj `grep` albo przekieruj do pliku.
7. **Szum SIP bez `--no-python`.** Ostrzeżenia HTML zasłaniają treść; dodaj `--no-python` dla algorytmów
   natywnych.
8. **Flagi po podkomendzie.** Flagi globalne muszą stać przed `run`, `list` i `help`.
9. **Różne układy w przecięciu.** Obie warstwy muszą mieć ten sam układ współrzędnych.
10. **Zapis w złym miejscu.** Wyniki w katalogu projektu lub `$TMPDIR`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 134, „Przerwane (zrzut pamięci)” | brak platformy Qt | `QT_QPA_PLATFORM=offscreen` |
| `Algorithm gdal:X not found!` | dostawca GDAL niezaładowany | `PYTHONPATH=/usr/lib/python3/dist-packages` (opcja `--gdal`) |
| ostrzeżenia `Couldn't load SIP module` | wbudowany Python bez wiązań QGIS | `--no-python` dla algorytmów natywnych |
| bufor ma absurdalny promień | odległość w stopniach | najpierw reprojekcja do metrów |
| ostrzeżenie GDAL o typie geometrii | warstwa z mieszanymi typami | jednorodny eksport (`--geometry-types=polygon`) |
| wynik bez obiektów | brak części wspólnej lub różne układy | sprawdź układy i odległości |
| plik wyniku olbrzymi | bufor bez rozpuszczenia | `DISSOLVE=true`, mniej `SEGMENTS` |
| lista algorytmów nieczytelna | brak filtra | `grep` po nazwie |

## Weryfikacja wyniku

1. Sprawdź kod wyjścia polecenia i koniec logu.
2. Odczytaj liczbę obiektów: `ogrinfo -al -so wynik | grep "Feature Count"`.
3. Odczytaj typ geometrii: `ogrinfo -al -so wynik | grep "Geometry"`.
4. Porównaj liczbę obiektów z wejściem; po reprojekcji i centroidach powinna być taka sama.
5. Sprawdź rząd wielkości wymiarów po buforze (metry, nie stopnie).
6. Zapisz użyte polecenia i parametry w notatce projektu.

## Łączenie z innymi programami

1. `osmium` filtruje i wycina dane OSM, `osmium export --geometry-types=polygon` daje GeoJSON do analizy.
2. `qgis_process` wykonuje analizę (reprojekcja, bufor, przecięcie).
3. `ogr2ogr` konwertuje formaty i układy, `ogrinfo` sprawdza wynik.
4. `tippecanoe` albo `planetiler` budują kafelki, `pmtiles` weryfikuje archiwum.
5. `jq` liczy obiekty w GeoJSON: `jq '.features | length' plik.geojson`.
6. `sqlite3` pozwala zajrzeć do GeoPackage i MBTiles, bo to bazy SQLite.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Ustawiono `QT_QPA_PLATFORM=offscreen` lub użyto `scripts/qgis.sh`.
- [ ] Sprawdzono układ współrzędnych warstwy.
- [ ] Wiadomo, czy potrzebne są algorytmy `gdal:` lub `grass:`.
- [ ] Sprawdzono parametry algorytmu (`help`).
- [ ] Wyjście przekierowano do pliku.

### Po wykonaniu

- [ ] Liczba obiektów zgodna z oczekiwaniem.
- [ ] Typ geometrii zgodny z oczekiwaniem.
- [ ] Wymiary w odpowiednich jednostkach.
- [ ] Wynik zapisany w katalogu projektu.
- [ ] Polecenia zapisane w notatce.

## Rozstrzyganie niejasności w zleceniu

- „Zrób bufor 100 metrów”: ustal układ warstwy. Dla GeoJSON w stopniach najpierw reprojekcja do metrów,
  inaczej 100 oznacza 100 stopni.
- „Przetnij warstwy”: ustal, która warstwa jest wejściem, a która nakładką, i czy obie mają ten sam układ.
- „Policz powierzchnię lub długość”: potrzebny układ w metrach; w stopniach wynik nie ma sensu fizycznego.
- „Przetwórz raster”: sprawdź, czy wystarczy `gdalwarp`; jeśli potrzebny jest algorytm z QGIS, użyj grupy
  `gdal:` z poprawką ścieżki Pythona.
- „Zrób mapę”: `qgis_process` nie renderuje map; kafelki wektorowe buduje `tippecanoe` lub `planetiler`.
- „Przeanalizuj dane z OSM”: dane filtruje i wycina `osmium`, a `qgis_process` wykonuje analizę na wyniku.

## Granice zastosowania

`qgis_process` wykonuje algorytmy na plikach, ale nie podejmuje decyzji o doborze układu współrzędnych ani o
poprawności danych źródłowych. Błędny układ lub uszkodzona geometria dają wynik formalnie poprawny, a
merytorycznie bezwartościowy. Dlatego przed analizą sprawdź układ i liczbę obiektów, a po analizie porównaj
rząd wielkości wyniku z oczekiwaniem. Jeśli zlecenie wymaga dokładności geodezyjnej, zgłoś zamawiającemu, że
wynik zależy od jakości danych i od wybranego układu.

## Kontrola jakości danych wejściowych

Przed analizą sprawdź warstwę poleceniem `ogrinfo -al -so plik`:

1. **Układ współrzędnych.** Brak układu lub układ w stopniach zmienia sens odległości i powierzchni.
2. **Typ geometrii.** Warstwa o mieszanych typach powoduje ostrzeżenia przy zapisie i błędy w algorytmach,
   które oczekują jednego typu.
3. **Liczba obiektów.** Zapisz ją, żeby po każdym kroku móc porównać wynik z oczekiwaniem.
4. **Zakres przestrzenny (Extent).** Wartości spoza oczekiwanego obszaru wskazują błąd układu lub danych.
5. **Pola atrybutów.** Sprawdź, czy potrzebne pola istnieją, zanim użyjesz algorytmów, które z nich korzystają.

Po każdym kroku porównaj liczbę obiektów i typ geometrii. Spadek liczby obiektów jest oczekiwany przy
filtrowaniu, a nieoczekiwany wzrost sygnalizuje błąd w poleceniu, na przykład zły plik wejściowy.

## Kolejność działań w skrócie

1. Sprawdź układ i liczbę obiektów warstw wejściowych.
2. Ustaw środowisko (`scripts/qgis.sh`), wybierz tryb `--no-python` albo `--gdal`.
3. Sprawdź parametry algorytmu poleceniem `help`.
4. Przelicz warstwy do układu w metrach, jeśli miary mają znaczenie fizyczne.
5. Uruchom algorytmy po kolei, każdy wynik zapisując do osobnego pliku.
6. Po każdym kroku sprawdź liczbę obiektów i typ geometrii.
7. Zapisz wynik w katalogu projektu i opisz kroki w notatce.

## Raport z analizy

Raport z wykonanej analizy jest krótki i liczbowy:

| Pole | Treść |
|---|---|
| Dane wejściowe | pliki, układ współrzędnych, liczba obiektów |
| Kroki | algorytmy w kolejności z parametrami (np. `native:buffer`, `DISTANCE=15`) |
| Układ roboczy | układ użyty do miar (np. EPSG:2180) |
| Wynik | plik wynikowy, liczba obiektów, typ geometrii |
| Weryfikacja | polecenia sprawdzające i ich wynik |
| Ograniczenia | jakość danych źródłowych, uproszczenia, algorytmy z ostrzeżeniami |

Raport nie zawiera wyników, których nie potwierdziło polecenie sprawdzające.

## Najczęstsze pytania

**Czy potrzebuję xvfb-run?**
Nie. Wystarczy `QT_QPA_PLATFORM=offscreen`.

**Dlaczego nie widzę algorytmów gdal?**
Brakuje `PYTHONPATH`. Użyj `scripts/qgis.sh --gdal`.

**Czy mogę użyć EPSG:4326 do bufora?**
Technicznie tak, ale odległość będzie w stopniach. Przelicz warstwę do metrów.

**Czy qgis_process czyta Shapefile?**
Tak, czyta formaty obsługiwane przez GDAL.

**Jak sprawdzić wynik bez QGIS?**
`ogrinfo -al -so wynik`, `jq` dla GeoJSON, `sqlite3` dla GeoPackage.

## Słownik pojęć

- **Processing:** silnik algorytmów analizy przestrzennej w QGIS.
- **CRS:** układ współrzędnych odniesienia, np. EPSG:4326 (stopnie) lub EPSG:2180 (metry).
- **GeoPackage (GPKG):** otwarty format pliku z warstwami, oparty na SQLite.
- **Bufor:** obszar w zadanej odległości od obiektu.
- **Centroid:** punkt w środku obiektu.
- **Dostawca algorytmów:** grupa algorytmów (`native`, `gdal`, `grass`, `3d`).
- **Platforma Qt offscreen:** tryb Qt bez ekranu.

## Pliki paczki

- `references/pulapki-srodowiska.md`: sięgnij po nią, gdy program kończy się kodem 134, brakuje algorytmów
  `gdal:` lub `grass:`, wyjście zalewa szum SIP albo wynik jest urwany limitem wyjścia.
- `references/analiza-wektorowa.md`: sięgnij po nią, gdy planujesz łańcuch reprojekcja, bufor, centroidy,
  przecięcie, dobierasz układ współrzędnych albo GDAL ostrzega o mieszanych geometriach.
- `scripts/qgis.sh`: uruchom nim `qgis_process`, żeby mieć ustawioną platformę offscreen, `--no-python` albo
  (z opcją `--gdal`) ścieżkę Pythona dla algorytmów GDAL.
- `scripts/dane-probne.sh`: uruchom go, żeby zapisać trzy małe warstwy GeoJSON do prób i przepisów.

## Licencja programu

`qgis_process` należy do QGIS wydawanego na licencji GPL-2.0 lub nowszej (według pliku
`/usr/share/doc/qgis/copyright` dla głównego kodu). Plik copyright dokumentuje także licencje dołączonych
zasobów kartograficznych i przykładowych; dotyczą one konkretnych plików danych w dystrybucji, a nie silnika
Processing używanego w tym skillu. Wyniki analizy nie dziedziczą licencji programu; licencję danych wejściowych
(na przykład ODbL dla OpenStreetMap, z obowiązkiem atrybucji) trzeba zachować w publikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qgis-process` · danaco-id-0203 · plik `SKILL.md`
