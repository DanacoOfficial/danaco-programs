---
name: geoprzestrzenne-dane-i-kafelki
description: Pięć programów do przetwarzania danych geoprzestrzennych OpenStreetMap i budowy własnych kafelków map — `osmium` (filtrowanie, wycinanie i eksport danych OSM), `tippecanoe` (kafelki wektorowe z GeoJSON), `planetiler` (kafelki wektorowe wprost z pliku .osm.pbf), `pmtiles` (archiwa kafelków PMTiles — metadane, wycinanie, konwersja, lokalny serwer) i `qgis_process` (algorytmy GIS bez okna — bufor, centroid, reprojekcja, przecięcie). Sięgaj po tę paczkę przy zapytaniach typu „wytnij fragment mapy OpenStreetMap”, „zbuduj własne kafelki mapy bez dostawcy zewnętrznego (Google Maps, Mapbox)”, „przefiltruj dane OSM po tagu — same budynki albo same drogi”, „sprawdź albo wytnij region z archiwum PMTiles” oraz „wykonaj operację GIS (bufor, reprojekcja, przecięcie) na pliku wektorowym”.
---

# geoprzestrzenne-dane-i-kafelki — OSM, kafelki wektorowe, GIS bez okna

## 1. Do czego służy paczka i kiedy sięgać

Pięć niezależnych programów, które razem tworzą pełny potok pracy z danymi geoprzestrzennymi na
serwerze Nexusa: od surowego wycinku OpenStreetMap, przez filtrowanie i budowę kafelków
wektorowych, po sprawdzenie wyniku i operacje analityczne GIS. Żaden z nich nie wymaga interfejsu
graficznego do pracy wsadowej.

**`osmium`** (osmium-tool) — szwajcarski scyzoryk do plików `.osm`/`.osm.pbf`: informacje o pliku,
filtrowanie po tagach, wycinanie fragmentu (bbox albo wielokąt), eksport do GeoJSON, konwersja
formatów, łączenie plików. To zwykle **pierwszy krok** potoku — z dużego wycinku (kraj, region)
wybiera tylko to, co potrzebne (np. same budynki albo same drogi) i zmniejsza dane przed dalszym
przetwarzaniem.

**`tippecanoe`** — buduje kafelki wektorowe (MBTiles/PMTiles) z pliku GeoJSON, z automatycznym
doborem poziomów przybliżenia i uproszczeniem geometrii tak, by kafelki nie puchły przy dużej
liczbie obiektów. Naturalny wybór, gdy dane wejściowe już są w GeoJSON (własne dane klienta, albo
eksport z `osmium`/`ogr2ogr`).

**`planetiler`** — buduje kafelki wektorowe **wprost** z pliku `.osm.pbf`, według własnego schematu
YAML (jakie tagi, jakie warstwy, jaki zakres powiększenia) albo wbudowanego profilu OpenMapTiles.
Szybszy i wygodniejszy niż `osmium export` + `tippecanoe`, gdy źródłem jest wyłącznie OSM i znany
jest z góry układ warstw docelowej mapy.

**`pmtiles`** — narzędzie do samego formatu archiwum PMTiles (pojedynczy plik, wygodny do
hostowania statycznie): podgląd metadanych, weryfikacja spójności, wycinanie regionu z większego
archiwum, konwersja z/na MBTiles, lokalny serwer HTTP kafelków Z/X/Y do podglądu.

**`qgis_process`** — wiersz poleceń silnika Processing z QGIS: algorytmy natywne (bufor, centroid,
przecięcie, reprojekcja, ponad 240 pozycji) oraz — pod warunkiem naprawy opisanej w sekcji 2 —
algorytmy opakowujące GDAL. Używany niezależnie od reszty potoku, do jednorazowych operacji
analitycznych na dowolnym pliku wektorowym (nie tylko z OSM).

**Mocne strony potwierdzone testem:**
- Cały potok „mały wycinek OSM → filtr → kafelki → archiwum → podgląd” działa na tym serwerze bez
  jednego bajtu pobranego ponad plik źródłowy — potwierdzone od końca do końca na wycinku Monako
  (patrz przepisy 1–17).
- `planetiler` z własnym, minimalnym schematem YAML liczy kafelki dla całego pliku `.osm.pbf`
  Monako (blisko 42 tys. węzłów) w niecałe 2 sekundy (przepis 11).
- `qgis_process` ma dokładnie te same nazwy algorytmów i parametrów co GUI QGIS — dokumentacja
  wbudowana (`qgis_process help ID`) jest kompletna i zgodna co do joty z tym, co przyjmuje `run`.

**Kiedy NIE używać tej paczki i czym zastąpić (rejestr serwera):**
- Jednorazowa konwersja formatu wektorowego (SHP↔GeoJSON↔GPKG↔KML) albo przeliczenie układu
  współrzędnych pojedynczego pliku bez budowy kafelków → `ogr2ogr` ze skilla **dane-przestrzenne**
  jest prostszy niż wołanie `qgis_process run native:reprojectlayer` dla jednej operacji.
  `qgis_process` ma sens, gdy potrzebny jest konkretny **algorytm analityczny** (bufor, przecięcie,
  agregacja), nie sama konwersja.
- Reprojekcja/przycięcie/mozaikowanie **rastrów** (ortofotomapy, GeoTIFF) → `gdalwarp` ze skilla
  **dane-przestrzenne**; ta paczka pracuje na danych wektorowych i kafelkach wektorowych, nie na
  rastrach (jedyny wyjątek: `qgis_process` ma też algorytmy rastrowe, ale nie były przedmiotem tej
  partii testów).
- Wyznaczanie tras, czas przejazdu, instrukcje nawigacji po polsku, geokodowanie adresu →
  skill **geografia-osm** (`graphhopper`, `photon`) — to osobne serwery zbudowane na danych OSM,
  nie mieszaj ich z generowaniem kafelków do wyświetlania mapy.
- Analiza danych w Pythonie z pełną kontrolą kodu (geopandas, shapely, rasterio) → środowisko
  `python-geo` opisane w skillu **dane-przestrzenne**.
- Renderowanie kafelków **rastrowych** (PNG) stylem kartograficznym do wyświetlenia w przeglądarce
  (a nie tylko wektorowych `.mvt`) — poza zakresem tej paczki; kafelki wektorowe z `tippecanoe`/
  `planetiler` renderuje dopiero biblioteka kliencka (MapLibre GL JS itp.) po stronie przeglądarki.

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie / ścieżka | Wersja potwierdzona | Pakiet |
|---|---|---|---|
| osmium | `/danaco-nexus/danaco-programs/bin/osmium` (w PATH) | 1.19.0, libosmium 2.23.0 | apt `osmium-tool` |
| tippecanoe | `/danaco-nexus/danaco-programs/bin/tippecanoe`, `tippecanoe-decode`, `tile-join` | 2.53.0 | apt `tippecanoe` |
| planetiler | `/danaco-nexus/danaco-programs/bin/planetiler` → jar w `/danaco-nexus/danaco-programs/kod/planetiler/program/planetiler.jar` | 0.10.2 | JAR ze zdalnego repozytorium, JDK 21 lokalny |
| pmtiles | `/danaco-nexus/danaco-programs/bin/pmtiles` → binarka Go w `/danaco-nexus/danaco-programs/kod/pmtiles/program/pmtiles` | 1.31.2 | binarka statyczna |
| qgis_process | `/usr/bin/qgis_process` (część pakietu `qgis`) | QGIS 3.40.15 „Bratislava” (LTR) | apt `qgis`, `qgis-provider-grass`, `python3-qgis` |

`planetiler` to skrypt powłoki, który woła `java -jar planetiler.jar "$@"` z JDK 21 serwera
(`$DANACO_JAVA_HOME`, domyślnie `/danaco-nexus/danaco-programs/kod/java/jdk-21`) i pamięcią sterowaną zmienną
`PLANETILER_JAVA_OPTS` (domyślnie `-Xmx4g` — dla wycinków wielkości pojedynczego miasta/kraju to
nadmiar, dla całych kontynentów może być za mało; ustawiaj jawnie przy większych zadaniach).
`qgis_process` osadza **własny** interpreter Python 3.14.4, odrębny od systemowego `python3`
(3.13.15) — to źródło jednej z ważniejszych pułapek tej paczki, opisanej niżej.

**Warunki piaskownicy agenta** (z instrukcji Nexusa): katalog roboczy zadania jest jedynym miejscem
zapisu i znika po zadaniu; `/danaco-nexus/danaco-programs`, `/usr`, `/etc` są tylko do odczytu; sieć idzie
wyłącznie przez pośrednika na `127.0.0.1:3128`, tylko adresy publiczne na portach 80/443; tylko CPU;
`run_program` ma domyślny limit czasu 600 s (najwyżej 3600 s), najwyżej 40 plików wyniku i 1,5 GB
łącznie, a **ze standardowego wyjścia wraca tylko ostatnie 6000 znaków** — długie dzienniki (a takie
zostawiają `tippecanoe`, `planetiler` i `qgis_process`) zawsze przekierowuj do pliku i czytaj z
niego wycinkiem (`grep`/`tail`), inaczej agent zobaczy tylko urwany fragment paska postępu.
Programu z oknem tu nie ma — ekranu też nie — ale żaden z pięciu programów w tej paczce **nie
wymaga** `xvfb-run`: nawet `qgis_process`, mimo że linkuje Qt, wystarczy uruchomić z
`QT_QPA_PLATFORM=offscreen` (patrz niżej) i działa bez jakiegokolwiek serwera X, potwierdzone
bezpośrednim testem bez `DISPLAY` i bez `xvfb-run`.

**Sieć i pobieranie danych źródłowych.** Testy do tego skilla wykonano z konta administracyjnego,
które ma bezpośredni dostęp do sieci — `curl -I` do Geofabrik zwrócił nagłówki wprost, bez pośrednika
(nagłówek `Via: ... squid ...` widoczny w odpowiedzi to infrastruktura CDN samego Geofabrika, nie coś
pośredniczącego po stronie tego serwera — potwierdzone brakiem jakiejkolwiek zmiennej `*_proxy` w
środowisku konta i identycznym, bezpośrednim połączeniem do innego serwisu). W piaskownicy agenta
jedyna droga do internetu to pośrednik `127.0.0.1:3128` na portach 80/443; **nieprzetestowane w tej
partii**, ale zgodnie z instrukcją Nexusa najpewniejsza forma to zmienne środowiskowe
`http_proxy=http://127.0.0.1:3128 https_proxy=http://127.0.0.1:3128 curl/wget ...` (obie `curl` i
`wget` je honorują; flaga `wget --proxy=on/off` to tylko przełącznik włącz/wyłącz, nie miejsce na
adres — nie myl jej z ustawieniem samego adresu proxy). **Nie przetestowano** pobierania danych
bezpośrednio przez `planetiler --download=true` w piaskownicy z pośrednikiem — klient HTTP Javy nie
czyta automatycznie zmiennych `http_proxy`/`https_proxy`, potrzebuje jawnych właściwości JVM
(`PLANETILER_JAVA_OPTS="-Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=3128 -Dhttp.proxyHost=127.0.0.1 -Dhttp.proxyPort=3128"`,
też nieprzetestowane). **Zalecane, przetestowane obejście:** zawsze pobieraj ekstrakt samodzielnie
przez `curl`/`wget` (sprawdzając rozmiar nagłówkiem `-I` przed pobraniem — patrz przepis w sekcji 4),
a do `planetiler` podawaj gotowy plik przez `--osm-path=plik.osm.pbf --download=false`. To dokładnie
ścieżka przetestowana w tym skillu (choć bez faktycznego pośrednika — sekcja testowana z bezpośrednim
dostępem administracyjnym) i jest niezależna od tego, czy Java honoruje proxy.

**Krytyczna pułapka środowiska — `qgis_process` bez `QT_QPA_PLATFORM=offscreen` w piaskownicy bez
ekranu nie zwraca czytelnego błędu, tylko się wywala.** Potwierdzone bezpośrednim testem
(`env -u DISPLAY qgis_process list`, bez ustawienia zmiennej): proces kończy się sygnałem SIGABRT
(kod wyjścia **134**, komunikat powłoki „Przerwane (zrzut pamięci)”), poprzedzonym na stderr:
```
qt.qpa.plugin: Could not load the Qt platform plugin "xcb" in "" even though it was found.
This application failed to start because no Qt platform plugin could be initialized.
Available platform plugins are: eglfs, linuxfb, minimal, minimalegl, offscreen, vnc, wayland-egl, wayland, wayland-xcomposite-egl, wayland-xcomposite-glx, xcb.
```
**Naprawa potwierdzona testem:** ustaw `QT_QPA_PLATFORM=offscreen` przed **każdym** wywołaniem
`qgis_process` w piaskownicy — wtedy program startuje poprawnie nawet bez `DISPLAY` i bez
`xvfb-run` (kod wyjścia 0, pełna lista algorytmów). Traktuj to jako obowiązkowy prefiks, nie jako
naprawę „na wypadek błędu”.

**Druga pułapka środowiska — `qgis_process` domyślnie NIE ma dostawców GDAL ani GRASS, mimo że
rejestr serwera i opis pakietu to obiecują.** Każde wywołanie domyślnie wypisuje na stdout
ostrzeżenia w stylu HTML o niepowodzeniu ładowania modułu SIP:
```
"<font color=\"red\">Couldn't load SIP module.<br>...ModuleNotFoundError: No module named 'qgis'...
```
Prawdopodobna przyczyna, wynikająca z porównania ścieżek (nie potwierdzona wprost w kodzie QGIS):
embedded interpreter QGIS to Python **3.14.4**, a
pakiet `python3-qgis` instaluje swoje bindowania (w tym skompilowane rozszerzenie
`_3d_p.cpython-314-x86_64-linux-gnu.so`, faktycznie zbudowane pod 3.14!) do
`/usr/lib/python3/dist-packages/qgis/` — katalogu, który domyślnie **nie** jest w `sys.path`
osadzonego interpretera (systemowy `python3` to inna, niższa wersja, 3.13.15, i to jemu
„przypisany” jest ten katalog w konwencji Debiana). Skutek: `qgis_process list` domyślnie pokazuje
**tylko** dostawcę natywnego C++ (248 algorytmów) i `3d:tessellate` — **zero** algorytmów `gdal:`
i `grass:`, mimo zainstalowanych pakietów `qgis-provider-grass`/`python3-qgis`.
**Dwie potwierdzone naprawy, do wyboru zależnie od potrzeby:**
- Potrzebne tylko algorytmy natywne (`native:...`, `3d:...`) i czysty log → dodaj `--no-python` do
  `qgis_process` (globalna flaga). Start jest szybszy i znika cały szum SIP — potwierdzone: log
  zaczyna się od razu od `Available algorithms`.
- Potrzebne też algorytmy `gdal:`/`grass:` → ustaw `PYTHONPATH=/usr/lib/python3/dist-packages`
  (razem z `QT_QPA_PLATFORM=offscreen`). Potwierdzone: `qgis_process list` pokazuje wtedy **57**
  algorytmów `gdal:` (m.in. `gdal:buffervectors`, `gdal:aspect`), z niegroźnymi ostrzeżeniami
  `DeprecationWarning: codecs.open() is deprecated` zamiast błędu ładowania. Konkretne uruchomienie
  algorytmu z tej grupy — przepis 23.

## 3. Przegląd opcji istotnych w praktyce

**osmium — podpolecenia używane w praktyce:**

| Podpolecenie | Do czego | Kluczowe opcje |
|---|---|---|
| `fileinfo` | statystyki pliku (węzły, drogi, relacje, bbox) | `-e`/`--extended` (pełne statystyki), `-j` (JSON) |
| `tags-filter` | zostaw tylko obiekty pasujące do wyrażenia tagów | `w/building` (drogi z tagiem building), `-i` (odwróć), `-R` (bez odniesień) |
| `extract` | wytnij fragment geograficzny | `-b LEFT,BOTTOM,RIGHT,TOP` (bbox), `-p plik.poly` (wielokąt), `-s complete_ways` (domyślna strategia) |
| `export` | eksport do GeoJSON/inny format | `-f geojson`/`geojsonseq`, `--geometry-types=point,linestring,polygon` (domyślnie wszystkie trzy naraz!) |
| `cat` | konkatenacja i konwersja formatu | `-o plik.pbf` (format z rozszerzenia), `-f FORMAT` (wymuszenie) |
| `-o`/`--output`, `-O`/`--overwrite` | wspólne wszystkim podpoleceniom | bez `-O`/`--overwrite` osmium odmawia nadpisania istniejącego pliku |

**tippecanoe — opcje używane w praktyce:**

| Opcja | Działanie |
|---|---|
| `-o plik.pmtiles`/`.mbtiles` | format wyjścia rozpoznawany z rozszerzenia |
| `-l NAZWA` | nazwa warstwy w kafelku (bez tego — nazwa pliku wejściowego) |
| `-n`/`--name`, `-A`/`--attribution` | metadane archiwum — atrybucja **wymagana prawnie** dla danych OSM (ODbL, patrz sekcja 7) |
| `-zg` | automatyczny dobór maksymalnego przybliżenia na podstawie gęstości danych |
| `-z N`, `-Z N` | jawny zakres przybliżeń (maks., min.) zamiast automatu |
| `--drop-densest-as-needed` | upuszczaj obiekty w gęsto zapełnionych kafelkach, żeby zmieścić limit rozmiaru |
| `--simplification=N` | siła uproszczenia linii/wieloboków (większe N = mocniejsze uproszczenie) |
| `--force` | nadpisz istniejący plik wyjściowy |
| `--read-parallel` | równoległe wczytywanie wielu plików wejściowych |

**planetiler — argumenty CLI istotne w praktyce** (pełna lista w `planetiler --help`, setki pozycji;
poniżej te używane w przepisach):

| Argument | Znaczenie |
|---|---|
| `generate-custom --schema=plik.yml` | zbuduj kafelki według własnego schematu YAML (nie wbudowanego profilu OpenMapTiles) |
| `--osm-path=plik.osm.pbf` | lokalny plik źródłowy zamiast pobierania |
| `--download=false` | nie próbuj pobierać (wymagane razem z `--osm-path` w piaskownicy) |
| `--area=nazwa` | etykieta obszaru (używana też jako nazwa pliku przy pobieraniu — przy lokalnym pliku tylko opisowa) |
| `--output=plik.pmtiles` | plik wynikowy (rozszerzenie decyduje o formacie: pmtiles/mbtiles) |
| `--minzoom=N`, `--maxzoom=N` | globalny zakres przybliżeń archiwum (**musi** zgadzać się z najniższym `min_zoom` w schemacie — patrz pułapka w przepisie 11) |
| `--threads=N` | liczba wątków (domyślnie liczba rdzeni serwera — na współdzielonej maszynie ustawiaj jawnie niżej) |
| `--force` | nadpisz istniejący plik wyjściowy |

**Format schematu YAML** (`generate-custom`) — elementy potwierdzone z próbek dołączonych do jara
(`samples/*.yml`) i użyte w przepisach 10–12: `schema_name`, `schema_description`, `attribution`
(HTML, trafia do metadanych PMTiles), `sources.osm.type: osm` + `url` (używane tylko przy
pobieraniu), `layers[].id`, `layers[].features[].geometry: point|line|polygon`,
`min_zoom`/`max_zoom` per cecha, `include_when`/`exclude_when` (klucz z pustą wartością = „tag
obecny, dowolna wartość”; `__any__` = dowolna wartość w kontekście wykluczenia; `__all__` = koniunkcja
warunków), `attributes[].key` (kopiuje tag OSM jako atrybut wyjściowy).

**pmtiles — podpolecenia użyte w przepisach:**

| Podpolecenie | Działanie | Uwaga potwierdzona testem |
|---|---|---|
| `show plik.pmtiles` | metadane archiwum (zoom, bounds, warstwy, atrybucja) | `--tilejson` daje pełny dokument TileJSON 3.0.0; `--metadata` — surowy JSON |
| `verify plik.pmtiles` | sprawdza spójność nagłówka z rzeczywistą zawartością | **jedyne** narzędzie z tej piątki, które wychwytuje niespójność minzoom (patrz przepis 14) |
| `convert wejscie.mbtiles wyjscie.pmtiles` | konwersja MBTiles→PMTiles | wymaga `--force` przy istniejącym pliku wyjściowym |
| `extract wejscie.pmtiles wyjscie.pmtiles --bbox=...` | wycinek regionu/zoomu z większego archiwum | **nie ma** flagi `--force` (inaczej niż `convert`!) — i tak nadpisuje istniejący plik bez pytania |
| `serve KATALOG --port=N [--public-url=...]` | lokalny serwer HTTP Z/X/Y | bez `--public-url` endpoint `.json` (TileJSON) zwraca 501; z nim — 200 |

**qgis_process — struktura wywołania:**

```
qgis_process [--no-python] [--json] [--verbose] run ALGORYTM_ID -- PARAM=WARTOŚĆ [PARAM2=...]
qgis_process [--no-python] help ALGORYTM_ID
qgis_process [--no-python] list
```

Flagi globalne idą **przed** podkomendą (`run`/`list`/`help`), parametry algorytmu — po `--`, w
formie `KLUCZ=WARTOŚĆ`. `qgis_process help ALGORYTM_ID` wypisuje pełną listę parametrów z typami i
wartościami domyślnymi — dokładnie zgodną z tym, co akceptuje `run` (sprawdzone dla wszystkich
czterech algorytmów użytych w przepisach 19–22).

## 4. Przepisy krok po kroku

Wszystkie przepisy wykonano na ns341156 w katalogu roboczym z dwoma źródłami: **`karlsruhe.osm.bz2`**
(16 666 B — fikstura testowa dołączona do pakietu `osmium-tool`,
`/usr/share/doc/osmium-tool/examples/extract-example-config/`, więc dostępna bez pobierania — 1076
węzłów, 45 dróg, 1 relacja, znaczniki czasu wyzerowane do 1970 r., co pokazuje, że to spreparowana
próbka, nie surowy zrzut OSM) oraz **`monaco.osm.pbf`** (691 393 B, prawdziwy wycinek Monako z
Geofabrik, `download.geofabrik.de/europe/monaco-latest.osm.pbf`, rozmiar sprawdzony nagłówkiem
`curl -I` przed pobraniem — 41 709 węzłów, 6249 dróg, 348 relacji). Monako jest też domyślnym
obszarem przykładowym samego `planetiler` (`area=monaco` to wartość domyślna argumentu `area`) —
stąd wybór tego akurat wycinka dla całego potoku.

### Przepis 1 — osmium: informacje o lokalnym pliku testowym

```
osmium fileinfo -e karlsruhe.osm.bz2
```

**Wynik potwierdzony testem:** pełne statystyki bez pobierania czegokolwiek z sieci — format XML,
kompresja bzip2, bbox danych `(8.2773142,48.9404699,8.5417299,49.0912838)`, 1076 węzłów, 45 dróg,
1 relacja, generator `osmium/1.6.1`. `osmium` czyta `.osm.bz2` bezpośrednio, bez ręcznej
dekompresji — format i kompresję rozpoznaje z rozszerzenia pliku.

### Przepis 2 — osmium: konwersja formatu (XML skompresowany → PBF)

```
osmium cat karlsruhe.osm.bz2 -o karlsruhe.osm.pbf --overwrite
```

**Wynik potwierdzony testem:** plik wejściowy 16 666 B (bzip2/XML) → wyjściowy 14 558 B (PBF,
binarny, bez kompresji zewnętrznej — PBF ma własne kodowanie kompresujące). `osmium fileinfo` na
wyniku potwierdza te same liczby obiektów co źródło — konwersja bezstratna. Przydatne wszędzie
tam, gdzie dalsze narzędzie (np. `planetiler`) oczekuje `.osm.pbf`, a dostępny jest tylko `.osm`
albo `.osm.bz2`.

### Przepis 3 — osmium: informacje o realnym wycinku miasta-państwa

```
osmium fileinfo -e monaco.osm.pbf
```

**Wynik potwierdzony testem:** 41 709 węzłów, 6249 dróg, 348 relacji, znaczniki czasu od
2006-12-29 do 2026-09-27 (prawdziwa historia edycji OSM, w przeciwieństwie do fikstury z przepisu
1). **Pułapka interpretacyjna potwierdzona testem:** plik raportuje DWA różne obszary — bbox z
nagłówka pliku `(7.408583,43.483817,7.595671,43.75293)` i bbox faktycznie policzony z danych
`(7.2081882,43.3026367,7.6158911,43.7594835)`, wyraźnie szerszy niż administracyjne granice Monako
(Monako to ok. 7.409–7.439°E, 43.72–43.75°N). To normalne dla ekstraktów Geofabrik — węzły
członkowskie relacji granicznych/administracyjnych bywają dociągane spoza ścisłego obszaru; nie
traktuj żadnego z tych dwóch bboxów jako dokładnej granicy kraju/miasta bez sprawdzenia.

### Przepis 4 — osmium: filtrowanie po tagu (tylko budynki)

```
osmium tags-filter -o monaco_buildings.osm.pbf monaco.osm.pbf w/building --overwrite
```

**Wynik potwierdzony testem:** 0,193 s rzeczywistego czasu. Z 41 709/6249/348 (węzły/drogi/relacje)
wejścia zostało 11 602/1594/0 — `w/building` bierze tylko obiekty typu **way** z tagiem `building`
(dowolna wartość); liczba relacji spadła do zera, bo w tym wycinku żaden budynek nie jest
zapisany jako multipolygon-relacja. Węzły w wyniku to punkty odniesienia dróg-budynków (wierzchołki
wieloboków), nie osobne obiekty — `--omit-referenced`/`-R` pominąłby je, ale wtedy geometrii
budynków nie dałoby się już odtworzyć. Filtr na inny tag ma identyczną składnię, np.
`w/highway` zamiast `w/building` (użyte w przepisie 9 do warstwy dróg — wynik: 15 082/3655/0).

### Przepis 5 — osmium: wycinek geograficzny (bbox)

```
osmium extract -b 7.415,43.729,7.430,43.739 -o monaco_wycinek.osm.pbf monaco.osm.pbf --overwrite
```

**Wynik potwierdzony testem:** strategia domyślna `complete_ways` (dwuprzebiegowa), obwiednia
żądana `(7.415,43.729,7.43,43.739)`, obwiednia faktyczna wyniku szersza —
`(7.4016855,43.7215103,7.439657,43.7518963)` (bo `complete_ways` dociąga **całe** drogi/relacje,
jeśli choć jeden ich punkt wpada w bbox). Wynik: 16 587 węzłów, 2916 dróg, **230 relacji** — mimo
niewielkiego wycinka zachowało się 230 z 348 relacji źródła (66%), bo liczne relacje
administracyjne/graniczne obejmują cały obszar Monako i wystarczy, że jeden ich człon przecina
bbox, by cała relacja trafiła do wyniku w całości. Przy planowaniu rozmiaru wyniku licz się z tym
efektem — sam stosunek powierzchni bbox do całości nie przewiduje dobrze finalnego rozmiaru pliku.

### Przepis 6 — osmium: eksport do GeoJSON i pułapka mieszanych typów geometrii

```
osmium export -f geojson -o monaco_buildings.geojson monaco_buildings.osm.pbf --overwrite
```

**Wynik potwierdzony testem:** 1 273 271 B, 3340 obiektów (`FeatureCollection`). **Pułapka
potwierdzona testem:** pierwszy obiekt w wyniku to `{"entrance": "yes"}` — punkt, nie budynek!
Domyślnie `export` zapisuje **wszystkie** typy geometrii (`--geometry-types` domyślnie
`point,linestring,polygon`) i eksportuje też otagowane węzły odniesienia (np. wejście do budynku
zapisane jako własny punkt), które `tags-filter` z przepisu 4 zostawił, bo są potrzebne do
zbudowania geometrii drogi-budynku. **Naprawa potwierdzona testem:**
```
osmium export -f geojson -o monaco_buildings_polyonly.geojson --geometry-types=polygon monaco_buildings.osm.pbf --overwrite
```
daje dokładnie 1594 obiekty, wszystkie typu `MultiPolygon` — dokładnie tyle, ile dróg-budynków
zostało po filtrze w przepisie 4. Gdy dalszy krok (np. `qgis_process`, przepis 19) potrzebuje
wyłącznie wieloboków, zawsze dodawaj `--geometry-types=polygon`, inaczej narzędzie odbierające plik
dostanie warstwę o niejednorodnej geometrii (patrz ostrzeżenie GDAL w przepisie 19).

### Przepis 7 — tippecanoe: kafelki PMTiles wprost z GeoJSON

```
tippecanoe -o monaco_buildings.pmtiles -l budynki -n "Budynki Monako" \
  -A "(c) OpenStreetMap contributors" -zg --drop-densest-as-needed --force \
  monaco_buildings.geojson
```

**Wynik potwierdzony testem:** 3340 obiektów wejścia, `tippecanoe` sam dobrał maksymalne
przybliżenie `-z13` („features typically 75 feet (23 meters) apart”), plik wynikowy 320 460 B.
Log postępu (paski `%` i `Reordering geometry:`) potrafi zalać kilkanaście tysięcy znaków — w
piaskownicy z limitem 6000 znaków na wyjściu **zawsze** przekieruj do pliku
(`tippecanoe ... > build.log 2>&1`) i sprawdzaj wynik przez `grep -E "features,|Choosing a maxzoom"`
zamiast czytać surowe stdout.

### Przepis 8 — tippecanoe: MBTiles z jawnym zakresem przybliżeń

```
tippecanoe -o monaco_buildings.mbtiles -l budynki -n "Budynki Monako" \
  -z14 -Z10 --force monaco_buildings.geojson
```

**Wynik potwierdzony testem:** te same 3340 obiektów, ale z wymuszonym zakresem z10–z14 (zamiast
automatu `-zg`) dało mniej bajtów geometrii+atrybutów niż w przepisie 7 (173 324 B wobec 275 072 B)
— mimo to plik `.mbtiles` wyszedł większy (401 408 B) niż `.pmtiles` z przepisu 7 (320 460 B), bo
kontener SQLite (MBTiles) ma większy narzut na tak mały zbiór danych niż pojedynczy plik PMTiles.
Dla małych/średnich zbiorów PMTiles jest zwykle korzystniejszy rozmiarowo; MBTiles ma sens, gdy
docelowe narzędzie (starszy serwer kafelków) nie obsługuje jeszcze PMTiles.

### Przepis 9 — tippecanoe: warstwa liniowa z uproszczeniem geometrii

```
osmium tags-filter -o monaco_highways.osm.pbf monaco.osm.pbf w/highway --overwrite
osmium export -f geojson -o monaco_highways.geojson monaco_highways.osm.pbf --overwrite
tippecanoe -o monaco_highways.pmtiles -l drogi -n "Drogi Monako" \
  -A "(c) OpenStreetMap contributors" -zg --simplification=10 --force \
  monaco_highways.geojson
```

**Wynik potwierdzony testem:** filtr dróg dał 15 082/3655/0 (węzły/drogi/relacje); eksport —
5066 obiektów GeoJSON; `tippecanoe` z `--simplification=10` (mocniejsze uproszczenie linii niż
domyślne) dobrał automatycznie `-z16` („typically 36 feet (11 meters) apart”), plik wynikowy
648 377 B. Ta sama para poleceń `osmium tags-filter` + `osmium export` z innym tagiem
(`w/highway` zamiast `w/building`) to ogólny wzorzec przygotowania dowolnej warstwy tematycznej OSM
pod `tippecanoe`.

### Przepis 10 — planetiler: własny schemat jednowarstwowy z lokalnego PBF

Plik `schema_budynki.yml` (wzorowany na strukturze próbek `samples/power.yml` i
`samples/manholes.yml` dołączonych do `planetiler.jar` — sprawdzone przez `unzip -l`/`unzip -p`
przed napisaniem własnego, żeby nie zgadywać składni):
```yaml
schema_name: Budynki Monako
schema_description: Warstwa budynkow z OSM - schemat minimalny
attribution: <a href="https://www.openstreetmap.org/copyright" target="_blank">&copy; OpenStreetMap contributors</a>
sources:
  osm:
    type: osm
    url: geofabrik:monaco
layers:
- id: budynki
  features:
  - source: osm
    geometry: polygon
    min_zoom: 12
    include_when:
      building:
    attributes:
    - key: building
    - key: name
```
Uruchomienie:
```
planetiler generate-custom --schema=schema_budynki.yml --osm-path=monaco.osm.pbf \
  --output=monaco_v1.pmtiles --download=false --area=monaco --threads=4 --force
```
(`--threads=4` to bezpieczna, przenośna wartość dla zadania tej wielkości — dostosuj do liczby
rdzeni faktycznie dostępnych w piaskownicy zadania, jeśli potrzeba więcej wydajności; domyślnie
`planetiler` sam wykrywa liczbę rdzeni i może przy większych zadaniach próbować użyć ich wszystkich,
co na dużym wspólnym serwerze bywa niepożądane, ale w izolowanej piaskownicy pojedynczego zadania
`run_program` nie ma z kim „dzielić się” procesorem, więc jawne ograniczanie wątków jest tu bardziej
kwestią przewidywalności niż koniecznością).

**Wynik potwierdzony testem:** zakończone z kodem 0, log potwierdza podjęcie naszego pliku
(`argument: osm_path=monaco.osm.pbf`, różne od wartości domyślnej `data/sources/monaco.osm.pbf`),
wynik 111 704 B. `include_when: building:` (klucz z pustą wartością) oznacza „tag `building` obecny,
niezależnie od wartości” — dokładnie ten sam wzorzec co w oficjalnej próbce `highway_areas.yml`
(`area:highway:`).

### Przepis 11 — planetiler: schemat dwuwarstwowy z atrybutami i pułapka `--minzoom`

Plik `schema_budynki_drogi.yml` — dwie warstwy z różnym `min_zoom`, z `exclude_when`/`__any__`
(wzorowane na próbce `samples/railways.yml`):
```yaml
schema_name: Monako - budynki i drogi
schema_description: Dwie warstwy z atrybutami i osobnym min_zoom
attribution: <a href="https://www.openstreetmap.org/copyright" target="_blank">&copy; OpenStreetMap contributors</a>
sources:
  osm:
    type: osm
    url: geofabrik:monaco
layers:
- id: budynki
  features:
  - source: osm
    geometry: polygon
    min_zoom: 13
    include_when:
      building:
    attributes: [{key: building}, {key: name}, {key: height}]
- id: drogi
  features:
  - source: osm
    geometry: line
    min_zoom: 8
    include_when:
      highway:
    exclude_when:
      service: __any__
    attributes: [{key: highway}, {key: name}, {key: surface}]
```
```
planetiler generate-custom --schema=schema_budynki_drogi.yml --osm-path=monaco.osm.pbf \
  --output=monaco_v2.pmtiles --download=false --area=monaco --threads=4 --force
```

**Wynik potwierdzony testem:** ok. 1,9 s łącznie (etapy: `osm_pass1` 0,5 s, `osm_pass2` 0,2 s,
`sort` <0,1 s, `archive` 0,2 s+1 s), wynik 276 248 B. `pmtiles show --tilejson` na wyniku potwierdza,
że `attribution` i pola/`minzoom` per warstwa trafiły poprawnie do metadanych (warstwa `budynki`:
pola `building`/`height`/`name`, `minzoom: 13`, `maxzoom: 14` — dokładnie zgodnie ze schematem).

**Pułapka potwierdzona testem — niespójny nagłówek minzoom.** `pmtiles verify` na tym archiwum
kończy się błędem (potwierdzone dwukrotnie, w dwóch osobnych przebiegach testu — nie przypadek):
```
Failed to verify archive, invalid: header MinZoom=0 does not match min tile z 8
```
(kod wyjścia 1). Przyczyna: `planetiler` domyślnie deklaruje w nagłówku globalny `minzoom=0`
(swoją własną wartość domyślną), niezależnie od tego, że żadna warstwa schematu nie ma danych
poniżej `min_zoom: 8` (najniższej wartości w schemacie, warstwa `drogi`) — więc kafelki z0–z7
faktycznie nie istnieją, a nagłówek twierdzi, że powinny. **Naprawa potwierdzona testem** — dodaj
`--minzoom=8` (zgodne z najniższym `min_zoom` w schemacie) do tego samego wywołania:
```
planetiler generate-custom --schema=schema_budynki_drogi.yml --osm-path=monaco.osm.pbf \
  --output=monaco_v2.pmtiles --download=false --area=monaco --threads=4 --minzoom=8 --force
```
— wynikowe archiwum przechodzi `pmtiles verify` w 46 mikrosekund, kod wyjścia 0 (potwierdzone też
w osobnym, późniejszym przebiegu testu, bez zmiany wyniku). Zawsze ustawiaj `--minzoom`/`--maxzoom`
jawnie na wartości zgodne z rzeczywistym zakresem warstw schematu.

### Przepis 12 — planetiler: łańcuch z osmium extract (mniejszy plik wejściowy)

```
planetiler generate-custom --schema=schema_budynki.yml --osm-path=monaco_wycinek.osm.pbf \
  --output=monaco_wycinek.pmtiles --download=false --area=monaco --threads=4 --force
```

**Wynik potwierdzony testem:** ten sam schemat co w przepisie 10, ale na wycinku bbox z przepisu 5
(385 088 B zamiast 691 393 B) — czas spadł do ok. 1,3 s łącznie, plik wynikowy 58 910 B (wobec
111 704 B z pełnego pliku). Potwierdza to ogólny wzorzec potoku zalecany w tej paczce: **najpierw
`osmium extract`/`tags-filter` do minimalnego potrzebnego obszaru i zestawu tagów, dopiero potem
budowa kafelków** — przy dużych źródłach (region, kraj) różnica czasu i miejsca jest znacznie
większa niż na tym mikroskopijnym przykładzie.

### Przepis 13 — pmtiles: metadane archiwum (show, show --tilejson)

```
pmtiles show monaco_v2.pmtiles
pmtiles show monaco_v2.pmtiles --tilejson
```

**Wynik potwierdzony testem:** pierwsze polecenie — tekstowe podsumowanie: `tile type: mvt`,
`min zoom: 0`, `max zoom: 14`, `addressed tiles count: 14`, atrybucja poprawnie odczytana z pliku
schematu, znaczniki `planetiler:githash`/`planetiler:version`/`planetiler:osm:osmosisreplicationtime`
(ślad źródła danych). Drugie polecenie — pełny dokument TileJSON 3.0.0 z sekcją `vector_layers`
zawierającą realne pola i zakres zoomu **per warstwa** (potwierdzenie z przepisu 11). Bez
`--public-url` `show --tilejson` wypisuje ostrzeżenie „no --public-url specified; using placeholder
tiles URL” i wstawia `https://example.com/{z}/{x}/{y}.mvt` jako placeholder — nieszkodliwe przy
samej inspekcji, ale przy realnym wdrożeniu trzeba nadpisać `tiles` w metadanych.

### Przepis 14 — pmtiles: weryfikacja spójności (verify) — błąd i naprawa

```
pmtiles verify monaco_v2.pmtiles       # archiwum z pułapki w przepisie 11
pmtiles verify monaco_v2_fix.pmtiles   # to samo, zbudowane z --minzoom=8
```

**Wynik potwierdzony testem:** pierwsze polecenie kończy się kodem 1 i komunikatem
`header MinZoom=0 does not match min tile z 8` (powtórzone dwukrotnie w testach — nie przypadek);
drugie — kodem 0 w 46 µs. **`pmtiles verify` to jedyne z pięciu narzędzi w tej paczce, które łapie
tę niespójność wprost** — `pmtiles serve` na tym samym wadliwym archiwum nie zgłasza błędu, po
prostu cicho zwraca 404 dla kafla z0 (patrz przepis 17), co bez `verify` łatwo pomylić z „tu po
prostu nie ma danych” zamiast z realnym błędem metadanych. **Traktuj `pmtiles verify` jako
obowiązkową bramkę jakości po każdej budowie archiwum przez `planetiler`, przed wdrożeniem.**

### Przepis 15 — pmtiles: konwersja MBTiles → PMTiles

```
pmtiles convert monaco_buildings.mbtiles monaco_buildings_conv.pmtiles --force
```

**Wynik potwierdzony testem:** wejście z przepisu 8 (`tippecanoe`, MBTiles), 11 kafli zaadresowanych,
konwersja w 2,24 ms. Metadane `tippecanoe` (`generator`, `generator_options` z **dosłownym**
poleceniem użytym do budowy, `tilestats`, `strategies` — statystyki upuszczonych/scalonych obiektów
per poziom zoomu) zostały zachowane w pełni w wyniku PMTiles — konwersja nie traci informacji
diagnostycznych o tym, jak `tippecanoe` uprościł dane. **Pułapka:** `convert`, w przeciwieństwie do
`extract` (przepis 16), **wymaga** `--force` przy istniejącym pliku wyjściowym — bez niej kończy się
błędem odmowy nadpisania.

### Przepis 16 — pmtiles: wycinek regionu z istniejącego archiwum

```
pmtiles extract monaco_v2.pmtiles monaco_v2_wycinek.pmtiles --bbox=7.415,43.729,7.430,43.739
```

**Wynik potwierdzony testem:** „Region tiles 17, result tile entries 9”, 187 332 B, zakończone w
0,43 ms. `pmtiles show` na wyniku potwierdza dokładnie żądany bbox jako nowe `bounds`. **Pułapka
potwierdzona testem:** dodanie `--force` do tego polecenia kończy się błędem
`pmtiles: error: unknown flag --force` — `extract`, w odróżnieniu od `convert`, **nie ma** tej
flagi. Za to samo `extract` uruchomione powtórnie na już istniejący plik wyjściowy **nie protestuje
i po prostu go nadpisuje** — inne zachowanie domyślne niż `convert`, warto o tym pamiętać przy
pisaniu skryptów wsadowych.

### Przepis 17 — pmtiles: lokalny serwer HTTP kafelków

```
ss -ltn | grep -q ":18960 " || PORT=18960   # sprawdź, że port jest wolny, zanim go użyjesz
pmtiles serve . --interface=127.0.0.1 --port=$PORT --public-url="http://127.0.0.1:$PORT/" \
  > serve.log 2>&1 &
SERVEPID=$!
sleep 2
curl -s "http://127.0.0.1:$PORT/monaco_v2.json" -o /dev/null -w "%{http_code}\n"
curl -s "http://127.0.0.1:$PORT/monaco_v2/0/0/0" -o /dev/null -w "%{http_code}\n"
kill $SERVEPID
```

**Wynik potwierdzony testem:** bez `--public-url` żądanie `/monaco_v2.json` zwraca **501** (Not
Implemented) — serwer nie może zbudować absolutnych URL-i kafli bez znanej publicznej bazy adresu;
z `--public-url` ustawionym to samo żądanie zwraca **200**, z ciałem odpowiedzi 841 B — kompletny,
poprawny dokument TileJSON (potwierdzone dwukrotnie, w dwóch osobnych przebiegach testu, z różnymi
portami i z jawnym `--interface=127.0.0.1`, żeby serwer nie nasłuchiwał na wszystkich interfejsach
sieciowych bez potrzeby). Żądanie kafla `/monaco_v2/0/0/0` zwraca **404** „Path not found” — spójne
z pułapką z przepisu 11/14 (nagłówek archiwum zbudowanego bez `--minzoom=8` deklarował minzoom 0,
ale kafla z0 faktycznie nie ma); na **naprawionym** archiwum (z `--minzoom=8`) to samo żądanie też
zwraca 404, i tym razem jest to poprawne zachowanie — po naprawie nagłówek uczciwie deklaruje
`minzoom=8`, więc kafel z0 zgodnie z metadanymi nie powinien istnieć. Po `kill $SERVEPID` proces
znika natychmiast (potwierdzone — `ps -p $SERVEPID` nie znajduje już nic) — bezpieczne w piaskownicy
z limitem czasu zadania, żaden proces nie zostaje osierocony.

### Przepis 18 — qgis_process: inwentaryzacja dostępnych algorytmów

```
QT_QPA_PLATFORM=offscreen qgis_process --no-python list | grep -iE "buffer|centroid|reproject|intersect"
```

**Wynik potwierdzony testem:** 12 pozycji, m.in. `native:buffer`, `native:centroids`,
`native:reprojectlayer`, `native:intersection`, `native:multiringconstantbuffer`,
`native:singlesidedbuffer`. Pełna, nieprzefiltrowana lista (`qgis_process --no-python list` bez
`grep`) ma 259 wierszy — w piaskownicy z limitem 6000 znaków na wyjściu **zawsze** filtruj `grep`em
po nazwie szukanego algorytmu zamiast wypisywać całość; `--no-python` jest tu też przydatne, bo bez
niego pierwsze kilkanaście linii to szum ostrzeżeń Pythona/SIP opisany w sekcji 2, nie treść listy.

### Przepis 19 — qgis_process: reprojekcja warstwy wektorowej

```
QT_QPA_PLATFORM=offscreen qgis_process --no-python run native:reprojectlayer -- \
  INPUT=monaco_buildings.geojson TARGET_CRS=EPSG:32632 OUTPUT=monaco_buildings_utm.gpkg
```

**Wynik potwierdzony testem:** kod wyjścia 0, `Feature Count: 3340` w wyniku (`ogrinfo -al -so` na
pliku GPKG) — liczba obiektów zachowana, tylko geometria przeliczona z WGS84 (stopnie) na UTM
strefa 32N (metry; Monako leży w strefie 32N, nie w polskim układzie 2180 — dobór strefy UTM
zależy od długości geograficznej obszaru: `floor((lon+180)/6)+1`). **Pułapka potwierdzona testem:**
GDAL wypisał dwa ostrzeżenia „A geometry of type LINESTRING/MULTIPOLYGON is inserted into layer ...
of geometry type POINT” — bo wejściowy `monaco_buildings.geojson` ma mieszane typy geometrii
(pułapka z przepisu 6, tu użyto świadomie niepoprawionego pliku, żeby pokazać efekt); operacja mimo
to zakończyła się poprawnie (GeoPackage dopuszcza mieszane typy, tylko o tym ostrzega). Użycie pliku
z przepisu 6 po naprawie (`--geometry-types=polygon`) usuwa to ostrzeżenie. Dokładnie to samo
polecenie, z `INPUT=monaco_highways.geojson TARGET_CRS=EPSG:32632 OUTPUT=monaco_highways_utm.gpkg`,
daje `monaco_highways_utm.gpkg` z zachowanymi 5066 obiektami — ta druga warstwa jest potrzebna w
przepisie 22 (przecięcie).

### Przepis 20 — qgis_process: bufor w metrach po reprojekcji

```
QT_QPA_PLATFORM=offscreen qgis_process --no-python run native:buffer -- \
  INPUT=monaco_buildings_utm.gpkg DISTANCE=15 SEGMENTS=8 DISSOLVE=false OUTPUT=monaco_buffer_utm.gpkg
```

**Wynik potwierdzony testem:** kod wyjścia 0, `Feature Count: 3340` (bez zmiany liczby, bo
`DISSOLVE=false` — każdy budynek dostaje własny bufor zamiast scalenia wszystkich w jeden
wielobok). Bufor policzony na warstwie **już przeliczonej na metry** (przepis 19) — liczenie bufora
wprost na współrzędnych geograficznych (stopnie) dałoby promień w stopniach, nie w metrach (domyślna
wartość `DISTANCE` w dokumentacji algorytmu to `10`, bez jednostki — jednostka jest zawsze taka, w
jakiej są współrzędne warstwy wejściowej). To jest właśnie powód, dla którego reprojekcja idzie
**przed** buforem w tym potoku, nie odwrotnie.

### Przepis 21 — qgis_process: centroidy

```
QT_QPA_PLATFORM=offscreen qgis_process --no-python run native:centroids -- \
  INPUT=monaco_buildings.geojson OUTPUT=monaco_centroids.geojson
```

**Wynik potwierdzony testem:** kod wyjścia 0, 3340 obiektów wynikowych, każdy typu geometrii
`Point` — jeden centroid na budynek, we współrzędnych geograficznych wejścia (WGS84, bo nie
reprojektowano). Typowe zastosowanie: zamiana warstwy poligonów budynków na punkty do
geokodowania/etykietowania na mapie, gdzie środek bryły wystarczy zamiast pełnego kształtu.

### Przepis 22 — qgis_process: przecięcie dwóch warstw

```
QT_QPA_PLATFORM=offscreen qgis_process --no-python run native:intersection -- \
  INPUT=monaco_highways_utm.gpkg OVERLAY=monaco_buffer_utm.gpkg \
  OUTPUT=monaco_drogi_blisko_budynkow.gpkg
```

**Wynik potwierdzony testem:** kod wyjścia 0, `Feature Count: 4440` w wyniku wobec 5066 segmentów
dróg wejściowych (obie warstwy w UTM 32N, `monaco_highways_utm.gpkg` z tej samej reprojekcji co
przepis 19) — czyli odcinki dróg leżące w promieniu 15 m od któregokolwiek budynku (bufor z przepisu
20), z podziałem geometrii na granicy bufora (stąd liczba nie jest prostym podzbiorem oryginalnych
5066 obiektów, tylko wynikiem przycięcia). Realny scenariusz: sprawdzenie, które odcinki dróg
wymagają uwzględnienia w analizie hałasu/bezpieczeństwa wokół zabudowy.

### Przepis 23 — qgis_process: odblokowanie dostawcy GDAL i uruchomienie algorytmu

```
PYTHONPATH=/usr/lib/python3/dist-packages QT_QPA_PLATFORM=offscreen \
  qgis_process run gdal:buffervectors -- \
  INPUT=monaco_buildings.geojson DISTANCE=10 OUTPUT=bufor_gdal.gpkg
```

**Wynik potwierdzony testem:** bez `PYTHONPATH` to samo polecenie kończy się kodem wyjścia **1** i
komunikatem `Algorithm gdal:buffervectors not found!` (po zwykłym szumie SIP z sekcji 2) — algorytm
faktycznie nie istnieje w tej sesji, to nie jest błąd w parametrach. Z `PYTHONPATH` ustawionym —
kod wyjścia **0**, plik `bufor_gdal.gpkg` (14 020 608 B — spory jak na 3340 obiektów, bo bufor bez
rozpuszczenia generuje bogatą geometrię dla każdego budynku osobno). Log ujawnia mechanizm: algorytm
`gdal:buffervectors` w tej wersji QGIS **nie** woła zewnętrznego programu `gdal_*`, tylko buduje i
uruchamia polecenie `ogr2ogr` z dialektem SQLite:
```
ogr2ogr bufor_gdal.gpkg monaco_buildings.geojson -dialect sqlite -sql "SELECT ST_Buffer(geometry, 10.0) AS geometry,* FROM ""monaco_buildings""" -f "GPKG"
```
— użyteczne do zrozumienia, czego faktycznie szukać, gdy taki algorytm zawiedzie z mniej oczywistym
błędem niż „nie znaleziono”.

## 5. Jakość, wydajność, limity, typowe błędy

**Wydajność potwierdzona na małym wycinku (Monako, ~42 tys. węzłów źródłowych):**
- `osmium tags-filter`/`extract` na tym rozmiarze: rzędu 0,1–0,2 s rzeczywistego czasu; pamięć
  szczytowa raportowana przez `osmium` (2,6–4,2 GB) jest w większości rezerwacją indeksu
  lokalizacji węzłów typu `flex_mem` (adresową, nie w całości fizycznie użytą) — nie ekstrapoluj
  liniowo tej liczby na duże pliki bez sprawdzenia typu indeksu (`osmium help index-types`).
- `tippecanoe` na 3340–5066 obiektach: sekundy, zdominowane przez druk paska postępu, nie przez
  same obliczenia.
- `planetiler` na całym pliku Monako: ok. 1,3–1,9 s od `osm_pass1` do zapisanego archiwum —
  większość czasu to sortowanie i zapis, nie samo parsowanie PBF.
- `pmtiles show`/`verify`/`extract`/`convert`: mikro- do milisekund na archiwach tej wielkości —
  praktycznie darmowa bramka jakości, brak powodu, by jej nie uruchamiać za każdym razem.
Żadna z tych liczb nie ekstrapoluje wprost na wycinek całego kraju/kontynentu — dla realnej pracy
produkcyjnej zawsze najpierw zmniejszaj dane (`osmium extract`/`tags-filter`) do minimum
potrzebnego obszaru, zgodnie z przepisem 12.

**Limity potwierdzone/udokumentowane:**
- `qgis_process` wymaga `QT_QPA_PLATFORM=offscreen` w środowisku bez ekranu — bez tego **wywala się
  sygnałem** (SIGABRT, kod 134), nie zwraca czytelnego kodu błędu (sekcja 2).
- `qgis_process` bez naprawy `PYTHONPATH` nie ma dostawców `gdal:`/`grass:`, mimo że opis programu
  w rejestrze serwera je wymienia (sekcja 2) — jeśli potrzebny konkretny algorytm `gdal:`/`grass:`,
  zawsze najpierw sprawdź `qgis_process list` z naprawą, zanim założysz, że trzeba wołać osobno
  system `gdal`.
- `osmium export` domyślnie miesza typy geometrii w jednym pliku GeoJSON (przepis 6) — jeśli
  odbiorca (QGIS, baza danych z jednym typem kolumny geometrii) wymaga jednorodności, zawsze dodaj
  `--geometry-types=`.
- `planetiler generate-custom` nie waliduje spójności `--minzoom` globalnego ze schematem — archiwum
  zbuduje się bez ostrzeżenia, niespójność wykryje dopiero `pmtiles verify` (przepis 11/14).
- `pmtiles convert` i `pmtiles extract` mają **różny** zestaw flag nadpisywania (`--force` istnieje
  tylko w pierwszym) — sprawdzaj `--help` per podkomenda, nie zakładaj spójności między nimi.
- Bufory bez `DISSOLVE=true` na warstwach z tysiącami obiektów potrafią dać nieoczekiwanie duże
  pliki wynikowe (14 MB z 3340 wejściowych obiektów w przepisie 23) — w piaskownicy z limitem 1,5 GB
  łącznie na wyniki zadania warto to mieć na uwadze przy większych warstwach.
- Standardowe wyjście `tippecanoe`/`planetiler`/`qgis_process list` potrafi przekroczyć limit 6000
  znaków zwracanych z `run_program` — zawsze przekierowuj do pliku i odczytuj wycinkiem.

**Typowe błędy i naprawa — skrót:**

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `qgis_process` kończy się kodem 134, „Przerwane (zrzut pamięci)” | brak `QT_QPA_PLATFORM=offscreen` bez ekranu | ustaw zmienną przed wywołaniem (sekcja 2) |
| `Algorithm gdal:X not found!` | dostawca GDAL niezaładowany (Python) | `PYTHONPATH=/usr/lib/python3/dist-packages` (przepis 23) |
| `pmtiles verify` → `header MinZoom=0 does not match min tile z N` | schemat `planetiler` ma `min_zoom` wyższy niż globalny domyślny 0 | `--minzoom=N` zgodny ze schematem (przepis 11) |
| `pmtiles: error: unknown flag --force` przy `extract` | `extract` nie ma tej flagi (w przeciwieństwie do `convert`) | pomiń `--force` — `extract` i tak nadpisuje (przepis 16) |
| eksport OSM zawiera punkty tam, gdzie oczekiwano tylko wieloboków | `osmium export` domyślnie eksportuje wszystkie typy geometrii | `--geometry-types=polygon` (przepis 6) |
| `osmium`/`pmtiles convert` odmawia zapisu do istniejącego pliku | brak flagi nadpisania | `--overwrite`/`-O` (osmium), `--force` (pmtiles convert) |

## 6. Łączenie z innymi programami serwera

**Pełny potok przetestowany w tej paczce:**
```
curl -I https://download.geofabrik.de/europe/OBSZAR-latest.osm.pbf   # sprawdź rozmiar przed pobraniem
curl -L -o wycinek.osm.pbf https://download.geofabrik.de/europe/OBSZAR-latest.osm.pbf
osmium tags-filter -o filtr.osm.pbf wycinek.osm.pbf w/TAG --overwrite     # zmniejsz dane
osmium extract -b LEFT,BOTTOM,RIGHT,TOP -o mniejszy.osm.pbf filtr.osm.pbf --overwrite  # opcjonalnie
      ├── osmium export -f geojson --geometry-types=polygon -o dane.geojson mniejszy.osm.pbf
      │     └── tippecanoe -o kafelki.pmtiles -zg --drop-densest-as-needed -A "..." dane.geojson
      └── planetiler generate-custom --schema=schemat.yml --osm-path=mniejszy.osm.pbf \
            --output=kafelki.pmtiles --download=false --minzoom=N --force
pmtiles verify kafelki.pmtiles && pmtiles show kafelki.pmtiles --tilejson   # bramka jakości
pmtiles serve . --port=N --public-url=... (podgląd lokalny przez curl, potem kill)
```
Gałąź `osmium export`→`tippecanoe` i gałąź `planetiler` bezpośrednio z PBF to **alternatywy**, nie
kolejne kroki — wybór zależy od tego, czy potrzebny jest pełny schemat wielowarstwowy z atrybutami
(`planetiler`) czy szybkie kafelkowanie pojedynczej warstwy z już istniejącego GeoJSON
(`tippecanoe`).

**Niezależna gałąź — analiza GIS:** dowolny plik wektorowy (z powyższego potoku albo z zupełnie
innego źródła — Shapefile klienta, eksport z GPS) → `qgis_process run native:reprojectlayer` →
`native:buffer`/`native:centroids`/`native:intersection` → wynik do dalszej analizy albo z powrotem
do `tippecanoe`/`planetiler` jako kolejna warstwa kafelków.

**Inne programy rejestru, które pasują do tego potoku:**
- `ogr2ogr`/`gdalwarp` (skill **dane-przestrzenne**) — jednorazowe konwersje formatu/układu
  współrzędnych i operacje na rastrach, gdy nie trzeba budować kafelków ani wołać konkretnego
  algorytmu Processing.
- `graphhopper`/`photon` (skill **geografia-osm**) — trasowanie i geokodowanie na tych samych
  danych `.osm.pbf`, jeśli zadanie to „wyznacz trasę”/„zamień adres na współrzędne”, nie „zbuduj
  mapę do wyświetlenia”.
- `jq` — szybkie sprawdzenie/przekształcenie GeoJSON przed `tippecanoe` (np. policzenie liczby
  obiektów: `jq '.features | length' dane.geojson`, bez wczytywania całości w Pythonie).
- `sqlite3` — bezpośrednia inspekcja pliku `.mbtiles` (to zwykła baza SQLite) albo `.gpkg`
  (GeoPackage — też SQLite), gdy `ogrinfo`/`pmtiles show` nie wystarczą.
- `magick`/`rsvg-convert` — jeśli finalnym krokiem ma być statyczny podgląd rastrowy stylu mapy
  (poza zakresem tej paczki, ale przydatne do szybkiej miniatury do raportu).

**Jak agent weryfikuje wynik (bez GUI):**
- Liczba obiektów na każdym etapie: `osmium fileinfo -e plik.osm.pbf | grep "Number of"`,
  `jq '.features | length' plik.geojson`, `ogrinfo -al -so plik.gpkg | grep "Feature Count"`.
  Spadek liczby obiektów między etapami filtrującymi jest oczekiwany; **wzrost** — sygnał błędu w
  poleceniu (zły plik wejściowy, zła flaga).
- Spójność archiwum kafelków: `pmtiles verify plik.pmtiles` — jedyne narzędzie z tej piątki, które
  jawnie zgłasza niespójność metadanych (przepis 14); traktuj brak błędu jako warunek konieczny,
  nie wystarczający.
- Zawartość (nie tylko metadane) kafelka: `tippecanoe-decode plik.mbtiles` (albo `plik.pmtiles` —
  potwierdzone testem, że `tippecanoe-decode` w tej wersji czyta **oba** formaty bezpośrednio, bez
  konwersji pośredniej) bez podania współrzędnych z/x/y wypisuje pełną zawartość jako
  `FeatureCollection` wraz z metadanymi (`generator_options` — dosłowne polecenie użyte do budowy,
  `vector_layers` — pełna lista pól); potwierdzone identycznym wynikiem na obu formatach zbudowanych
  z tego samego źródła (przepis 8).
- Metadane TileJSON: `pmtiles show plik.pmtiles --tilejson` — sprawdź `vector_layers[].fields`
  (czy oczekiwane atrybuty faktycznie tam są) i `attribution` (czy ODbL jest zachowana — sekcja 7).

## 7. Licencja

- **osmium-tool** — GPL-3.0 lub nowsza (`GPL-3+`, potwierdzone w
  `/usr/share/doc/osmium-tool/copyright`, własny kod Jochena Topfa 2013–2026). Kod testowy pakietu
  (`catch.hpp`) jest pod BSL-1.0, ale to nie dotyczy działania samego narzędzia.
- **tippecanoe** — BSD-2-Clause (potwierdzone w `/usr/share/doc/tippecanoe/copyright`, © Protomaps
  LLC / Mapbox Inc.). Kilka wbudowanych bibliotek trzecich ma inne licencje własne: `flatbuffers`
  (Apache-2.0), nagłówki `mapbox/geometry.hpp` (ISC), fragmenty biblioteki Wagyu (BSL-1.0) — to
  zależności statycznie wlinkowane w binarkę, nie warunki dla samych wyników działania programu.
- **planetiler** — Apache License 2.0 (potwierdzone dwukrotnie: plik `LICENSE` wewnątrz
  `planetiler.jar`, 11 357 B standardowego tekstu Apache-2.0, oraz README instalacji na serwerze).
  Bez ograniczeń użycia komercyjnego.
- **pmtiles (go-pmtiles CLI)** — BSD-3-Clause (potwierdzone pełną treścią pliku `LICENSE` w
  katalogu programu — © 2021 Protomaps LLC, klauzula non-endorsement w punkcie 3).
- **qgis_process (QGIS)** — GPL-2.0 lub nowsza (potwierdzone wpisem `License: GPL-2+` w
  `/usr/share/doc/qgis/copyright` dla głównego kodu; sam plik copyright dokumentuje też dziesiątki
  licencji dla dołączonych zasobów kartograficznych/przykładowych — domena publiczna, różne warianty
  CC-BY-SA, licencje rządowe typu OGL — te dotyczą konkretnych plików danych przykładowych
  dołączonych do dystrybucji QGIS, nie samego silnika Processing używanego w tej paczce).
- **Dane OpenStreetMap** (źródło wszystkich przykładów w tej paczce) — Open Database License
  (ODbL) — **wymaga atrybucji** „© OpenStreetMap contributors” przy każdej publikacji mapy/kafelków
  zbudowanych z tych danych. Potwierdzone praktycznie: pole `attribution` w schemacie `planetiler`
  (przepis 11) i flaga `-A` w `tippecanoe` (przepisy 7, 9) obie poprawnie trafiają do metadanych
  wynikowego archiwum PMTiles/MBTiles (widoczne w `pmtiles show --tilejson`, przepis 13, i w
  `tippecanoe-decode`, sekcja 6) — nie pomijaj tych flag przy budowie kafelków do publikacji.
