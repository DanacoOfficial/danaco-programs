---
name: tippecanoe
description: "tippecanoe 2.53.0: buduje kafelki wektorowe (PMTiles albo MBTiles) z plików GeoJSON, z automatycznym doborem przybliżeń i upraszczaniem geometrii, tak by duże warstwy nie puchły na mapie internetowej. OBOWIĄZKOWO użyj, gdy warstwa GeoJSON ma trafić na mapę w przeglądarce, gdy punktów, linii lub wieloboków jest dużo, albo gdy trzeba zbudować własne kafelki bez zewnętrznego dostawcy map. Dane muszą być w EPSG:4326, a istniejący plik wyjściowy wymaga opcji force. Gdy źródłem jest plik osm.pbf, użyj planetiler; do wycinania i podglądu gotowych archiwów służy pmtiles, a do analizy przestrzennej qgis_process."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program tippecanoe: BSD-2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0225
  program: tippecanoe
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "2.53.0"
---

# tippecanoe

Skill opisuje polecenie `tippecanoe` w wersji 2.53.0, zainstalowane na serwerze danaco-nexus razem z poleceniami
pakietu: `tile-join`, `tippecanoe-decode`, `tippecanoe-enumerate`, `tippecanoe-json-tool` i
`tippecanoe-overzoom`.

## Do czego służy

`tippecanoe` buduje kafelki wektorowe z pliku GeoJSON. Wynik to archiwum PMTiles albo MBTiles, które biblioteka
mapowa po stronie przeglądarki (na przykład MapLibre GL JS) rysuje na mapie. Program sam dobiera poziomy
przybliżenia i upraszcza geometrię, żeby kafelki nie puchły przy dużej liczbie obiektów.

Najważniejsze cechy:

- format wyjścia wynika z rozszerzenia: `.pmtiles` albo `.mbtiles`,
- opcja `-zg` dobiera maksymalne przybliżenie z gęstości danych,
- `--drop-densest-as-needed` upuszcza obiekty w najgęstszych kafelkach, żeby zmieścić limit rozmiaru,
- `--simplification=N` reguluje siłę uproszczenia linii i wieloboków,
- metadane (`-n`, `-A`) trafiają do archiwum, w tym atrybucja wymagana licencją ODbL dla danych OSM,
- w metadanych zostaje dosłowne polecenie budowy i statystyki upuszczonych obiektów,
- praca odbywa się na CPU, bez sieci.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| warstwa GeoJSON na mapę internetową | `tippecanoe` | pierwszy wybór dla gotowego GeoJSON |
| dużo punktów, linii lub wieloboków na mapie | `tippecanoe` | upraszczanie i upuszczanie obiektów |
| kafelki z pliku `.osm.pbf` według własnego schematu | `planetiler` | szybszy niż eksport i `tippecanoe` |
| filtrowanie, wycinanie i eksport danych OSM | `osmium` | przed kafelkowaniem |
| podgląd, weryfikacja, wycinanie i konwersja archiwum | `pmtiles` | po budowie |
| analiza przestrzenna (bufor, przecięcie) | `qgis_process` | przed kafelkowaniem |
| konwersja formatu lub układu współrzędnych | `ogr2ogr` | np. do EPSG:4326 |
| kafelki rastrowe (PNG) ze stylu kartograficznego | poza zakresem | tippecanoe daje tylko wektorowe |
| trasy i geokodowanie | `graphhopper`, `photon` | osobne serwery na danych OSM |

Zasada rozstrzygania: jeśli dane są już w GeoJSON, użyj `tippecanoe`. Jeśli źródłem jest wyłącznie plik OSM
i układ warstw jest znany, rozważ `planetiler`.

### Czego tippecanoe nie robi

- Nie renderuje map; kafelki wektorowe rysuje dopiero biblioteka kliencka.
- Nie przelicza układów współrzędnych; GeoJSON musi być w EPSG:4326.
- Nie nadpisuje istniejącego pliku wyjściowego bez `--force`.
- Nie czyta bezpośrednio plików OSM; wymaga GeoJSON.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `tippecanoe` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/tippecanoe` |
| Wersja | 2.53.0 (pakiet apt `tippecanoe`) |
| Polecenia pakietu | `tile-join`, `tippecanoe-decode`, `tippecanoe-enumerate`, `tippecanoe-json-tool`, `tippecanoe-overzoom` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `tippecanoe --version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w
`$TMPDIR` lub w katalogu wskazanym opcją `-t`.

## Zasady uruchamiania

1. **GeoJSON w EPSG:4326.** Dane w innym układzie (na przykład PL-1992) przelicz wcześniej
   `ogr2ogr -t_srs EPSG:4326`.
2. **`--force` świadomie.** Bez niej ponowne uruchomienie kończy się błędem, z nią kasuje poprzedni wynik.
3. **Dziennik do pliku.** Postęp idzie na stderr i zalewa ekran; przekieruj go do pliku i czytaj wiersze
   `features,` i `Choosing a maxzoom` (skrypt `scripts/buduj-kafelki.sh`).
4. **Pliki tymczasowe poza `/tmp`.** Przy dużych warstwach dodaj `-t katalog_projektu`.
5. **Atrybucja dla OSM.** Dodaj `-A "(c) OpenStreetMap contributors"` przy danych z OpenStreetMap.
6. **Nazwa warstwy.** Ustaw `-l`, żeby warstwa miała znaczącą nazwę w kafelku.
7. **Weryfikacja po budowie.** `pmtiles show` i `pmtiles verify`.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-o plik` | plik wyjściowy (`.pmtiles` lub `.mbtiles`) |
| `-l NAZWA` | nazwa warstwy w kafelku |
| `-n`, `-A` | nazwa archiwum i atrybucja w metadanych |
| `-zg` | automatyczny dobór maksymalnego przybliżenia |
| `-z N`, `-Z N` | jawny maksymalny i minimalny poziom przybliżenia |
| `--drop-densest-as-needed` | upuszcza obiekty w gęstych kafelkach |
| `--simplification=N` | siła uproszczenia geometrii |
| `--force` | nadpisuje istniejący plik wyjściowy |
| `--read-parallel` | równoległe wczytywanie wielu plików wejściowych |
| `-t KATALOG` | katalog na pliki tymczasowe |

Pełny opis opcji i doboru przybliżeń: `references/opcje-i-zoomy.md`.

## Wyniki pomiarów

Dla porównania i szacowania rozmiarów (wycinek Monako z OpenStreetMap):

| Warstwa | Wejście | Opcje | Wynik |
|---|---|---|---|
| budynki (wieloboki) | 3340 obiektów | `-zg --drop-densest-as-needed` | wybrane `-z13`, PMTiles 320 460 B |
| budynki (wieloboki) | 3340 obiektów | `-z14 -Z10`, MBTiles | 401 408 B |
| drogi (linie) | 5066 obiektów | `-zg --simplification=10` | wybrane `-z16`, PMTiles 648 377 B |
| próbka punktów | 2 punkty | `-zg --force -l miasta` | PMTiles z jedną warstwą MVT |

MBTiles wyszedł większy od PMTiles dla tych samych budynków, bo kontener SQLite ma większy narzut na małych
zbiorach. Dla małych i średnich zbiorów PMTiles jest zwykle korzystniejszy.

## Przepisy

Przepisy uruchamiane tworzą dane skryptem `scripts/dane-probne.sh` (dwie warstwy GeoJSON w EPSG:4326:
`punkty.geojson` i `ulica.geojson`) i budują kafelki przez `scripts/buduj-kafelki.sh`. Wynik sprawdzają
poleceniami `pmtiles` i `tippecanoe-decode`.

### Przepis 1: wersja programu

```bash przepis
tippecanoe --version 2>&1 | grep -o '2.53.0' | sort -u
# oczekiwane: 2.53.0
```

### Przepis 2: kafelki PMTiles z punktów

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" miasta.pmtiles miasta dane/punkty.geojson -zg
test -s miasta.pmtiles && echo pmtiles-utworzony
# oczekiwane: pmtiles-utworzony
```

### Przepis 3: odmowa nadpisania bez opcji force

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" miasta.pmtiles miasta dane/punkty.geojson -zg
tippecanoe -o miasta.pmtiles -l miasta -zg dane/punkty.geojson > /dev/null 2>&1 || echo odmowa-nadpisania
# oczekiwane: odmowa-nadpisania
```

### Przepis 4: typ kafli w archiwum

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" miasta.pmtiles miasta dane/punkty.geojson -zg
pmtiles show miasta.pmtiles | grep 'tile type'
# oczekiwane: mvt
```

### Przepis 5: nazwa warstwy w zawartości kafelków

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" miasta.pmtiles miasta dane/punkty.geojson -zg
tippecanoe-decode miasta.pmtiles | grep -o 'miasta' | sort -u
# oczekiwane: miasta
```

### Przepis 6: atrybucja w metadanych

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" miasta.pmtiles miasta dane/punkty.geojson -zg -n "Miasta" -A "(c) OpenStreetMap contributors"
pmtiles show miasta.pmtiles | grep -o 'OpenStreetMap contributors' | sort -u
# oczekiwane: OpenStreetMap contributors
```

### Przepis 7: MBTiles z jawnym zakresem przybliżeń

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
tippecanoe -o miasta.mbtiles -l miasta -z8 -Z2 --force dane/punkty.geojson > miasta.log 2>&1
test -s miasta.mbtiles && echo mbtiles-utworzony
# oczekiwane: mbtiles-utworzony
```

### Przepis 8: konwersja MBTiles na PMTiles

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
tippecanoe -o miasta.mbtiles -l miasta -z8 -Z2 --force dane/punkty.geojson > miasta.log 2>&1
pmtiles convert miasta.mbtiles miasta-konwersja.pmtiles --force > konwersja.log 2>&1
pmtiles show miasta-konwersja.pmtiles | grep 'tile type'
# oczekiwane: mvt
```

### Przepis 9: linia z uproszczeniem

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/dane-probne.sh" dane
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" ulica.pmtiles ulica dane/ulica.geojson -zg --simplification=10
test -s ulica.pmtiles && echo linia-zbudowana
# oczekiwane: linia-zbudowana
```

### Przepis 10: potok od danych OSM do kafelków budynków

```bash przepis-bez-uruchomienia
# powód: wymaga pliku wycinek.osm.pbf z danymi OpenStreetMap, którego nie da się utworzyć w przepisie
osmium tags-filter -o budynki.osm.pbf wycinek.osm.pbf w/building --overwrite
osmium export -f geojson --geometry-types=polygon -o budynki.geojson budynki.osm.pbf --overwrite
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" budynki.pmtiles budynki budynki.geojson -n "Budynki" -A "(c) OpenStreetMap contributors" -zg --drop-densest-as-needed
```

### Przepis 11: warstwa dróg z mocniejszym uproszczeniem

```bash przepis-bez-uruchomienia
# powód: wymaga pliku wycinek.osm.pbf z danymi OpenStreetMap, którego nie da się utworzyć w przepisie
osmium tags-filter -o drogi.osm.pbf wycinek.osm.pbf w/highway --overwrite
osmium export -f geojson -o drogi.geojson drogi.osm.pbf --overwrite
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" drogi.pmtiles drogi drogi.geojson -n "Drogi" -A "(c) OpenStreetMap contributors" -zg --simplification=10
```

### Przepis 12: dane w układzie PL-1992

```bash przepis-bez-uruchomienia
# powód: wymaga pliku warstwa-2180.gpkg klienta w układzie EPSG:2180
ogr2ogr -f GeoJSON -t_srs EPSG:4326 warstwa.geojson warstwa-2180.gpkg
sh "$SKILL_DIR/scripts/buduj-kafelki.sh" warstwa.pmtiles warstwa warstwa.geojson -zg
```

## Scenariusze zleceń

### A. Warstwa klienta na mapę internetową

1. Sprawdź układ pliku (`ogrinfo -al -so`). Jeśli nie EPSG:4326, przelicz `ogr2ogr -t_srs EPSG:4326`.
2. Zbuduj kafelki skryptem `scripts/buduj-kafelki.sh` z opcją `-zg`.
3. Zweryfikuj `pmtiles show` i `pmtiles verify`.
4. Przekaż archiwum i informację o wymaganej atrybucji.

### B. Dane OSM jako kafelki

1. Przefiltruj dane `osmium tags-filter` do potrzebnego tagu.
2. Wyeksportuj `osmium export --geometry-types=polygon` (lub inny jednorodny typ).
3. Zbuduj kafelki z `-A "(c) OpenStreetMap contributors"`.
4. Zweryfikuj atrybucję w `pmtiles show --tilejson`.

### C. Duża warstwa nie mieści się w kafelku

1. Dodaj `--drop-densest-as-needed`.
2. Zwiększ `--simplification` dla linii i wieloboków.
3. Podnieś `-Z`, jeśli warstwa jest nieczytelna na małych przybliżeniach.
4. Porównaj rozmiar i wygląd po każdej zmianie.

### D. Zmiana formatu archiwum

1. Zbuduj MBTiles albo PMTiles zależnie od docelowego serwera.
2. Konwertuj `pmtiles convert plik.mbtiles plik.pmtiles --force`.
3. Sprawdź `pmtiles show` i metadane tippecanoe (`generator_options` zostają zachowane).

### E. Sprawdzenie, co zawiera gotowe archiwum

1. `pmtiles show` pokazuje typ kafli, zakres przybliżeń i atrybucję.
2. `tippecanoe-decode` wypisuje zawartość jako `FeatureCollection` wraz z metadanymi.
3. Z metadanych odczytaj dosłowne polecenie budowy (`generator_options`).

## Najczęstsze pułapki

1. **Istniejący plik wyjściowy.** Bez `--force` kończy się błędem.
2. **GeoJSON poza EPSG:4326.** Kafelki w złym miejscu albo puste.
3. **Zalany ekran.** Kilkanaście tysięcy znaków logu; przekieruj do pliku.
4. **Pliki tymczasowe w `/tmp`.** Przy dużych warstwach wskaż `-t`.
5. **Brak atrybucji dla OSM.** Licencja ODbL jej wymaga; dodaj `-A`.
6. **Mieszane typy geometrii.** Eksport z OSM bez `--geometry-types` zawiera punkty obok wieloboków.
7. **MBTiles zamiast PMTiles dla małych zbiorów.** Większy plik przez narzut kontenera.
8. **Nazwa warstwy z nazwy pliku.** Ustaw `-l`, żeby klient mapy znał nazwę warstwy.
9. **Zbyt mocne uproszczenie.** Kształty się wygładzają; sprawdź wynik wizualnie w kliencie mapy.
10. **Brak weryfikacji.** `pmtiles verify` jest tanią bramką jakości.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy ponownym uruchomieniu | istniejący plik wyjściowy | `--force` |
| kafelki w złym miejscu | układ inny niż EPSG:4326 | `ogr2ogr -t_srs EPSG:4326` |
| brak obiektów w niskich przybliżeniach | wysoki `-Z` lub upuszczanie | obniż `-Z`, sprawdź `--drop-densest-as-needed` |
| plik zbyt duży | zbyt gęsta warstwa | `--drop-densest-as-needed`, `--simplification` |
| na ekranie ściana tekstu | postęp na stderr | przekieruj dziennik do pliku |
| brak wyniku, brak miejsca | pliki tymczasowe w `/tmp` | `-t katalog_projektu` |
| punkty obok wieloboków w warstwie | eksport bez `--geometry-types` | `osmium export --geometry-types=polygon` |
| brak atrybucji w metadanych | pominięto `-A` | dodaj `-A` i zbuduj ponownie |

## Weryfikacja wyniku

1. Sprawdź kod wyjścia i wiersz `features,` w dzienniku (liczba obiektów).
2. `pmtiles show plik.pmtiles`: typ kafli, zakres przybliżeń, liczba kafli, atrybucja.
3. `pmtiles verify plik.pmtiles`: kod 0 oznacza zgodność nagłówka z zawartością.
4. `tippecanoe-decode plik.pmtiles`: zawartość i metadane, w tym `generator_options` i `vector_layers`.
5. Porównaj liczbę obiektów wejściowych (`jq '.features | length' plik.geojson`) z dziennikiem.
6. Zapisz użyte polecenie i rozmiar wyniku w notatce projektu.

## Łączenie z innymi programami

1. `osmium` przygotowuje dane OSM (filtr, wycinek, eksport do GeoJSON).
2. `qgis_process` i `ogr2ogr` wykonują analizę i przeliczenia przed kafelkowaniem.
3. `tippecanoe` buduje kafelki.
4. `pmtiles` sprawdza, wycina, konwertuje i serwuje archiwum lokalnie.
5. `planetiler` jest alternatywą dla danych wyłącznie z OSM.
6. `jq` liczy obiekty w GeoJSON; `sqlite3` zagląda do MBTiles.

Szczegóły potoku OSM, wyboru narzędzia, weryfikacji i atrybucji: `references/potok-osm-i-weryfikacja.md`.

## Listy kontrolne

### Przed budową

- [ ] GeoJSON w EPSG:4326.
- [ ] Wiadomo, czy wejście ma jednorodny typ geometrii.
- [ ] Ustalono nazwę warstwy (`-l`) i format wyjścia.
- [ ] Dla danych OSM przygotowano atrybucję (`-A`).
- [ ] Dziennik przekierowany do pliku.
- [ ] Przy dużych warstwach wskazano `-t`.

### Po budowie

- [ ] Kod wyjścia 0, wiersz `features,` w dzienniku.
- [ ] `pmtiles show` pokazuje `mvt` i oczekiwany zakres.
- [ ] `pmtiles verify` zwraca kod 0.
- [ ] Atrybucja widoczna w metadanych.
- [ ] Rozmiar archiwum mieści się w oczekiwaniach.

## Odczyt dziennika budowy

Dziennik w pliku `WYJSCIE.log` zawiera pasek postępu i podsumowanie. Wiersze, których szukasz:

| Wiersz | Znaczenie |
|---|---|
| `N features, M bytes of geometry and attributes` | liczba obiektów wczytanych i rozmiar danych |
| `Choosing a maxzoom of -zN for features typically X feet (Y meters) apart` | wybór przybliżenia przez `-zg` |
| `Reordering geometry` | etap porządkowania geometrii (tylko postęp) |
| komunikat o istniejącym pliku | brak `--force` |
| komunikat o błędzie parsowania | wadliwy GeoJSON |

Liczbę obiektów z dziennika porównaj z liczbą w pliku wejściowym (`jq '.features | length'`). Różnica oznacza,
że część obiektów odrzucono jako błędne albo spoza zakresu.

## Kontrola jakości danych wejściowych

Przed budową sprawdź plik GeoJSON:

1. **Poprawność składni.** Plik musi być prawidłowym JSON; `jq empty plik.geojson` zgłasza błąd składni.
2. **Typ głównego obiektu.** `FeatureCollection` z polem `features`.
3. **Układ współrzędnych.** Współrzędne w stopniach: długość od -180 do 180, szerokość od -90 do 90. Wartości
   rzędu setek tysięcy wskazują układ w metrach, np. EPSG:2180.
4. **Jednorodność geometrii.** Jedna warstwa, jeden typ geometrii; warstwy mieszane rozdziel na osobne pliki.
5. **Liczba obiektów.** Zapisz ją do porównania z dziennikiem.
6. **Atrybuty.** Usuń zbędne pola, bo zwiększają kafelki.

## Kolejność działań w skrócie

1. Sprawdź układ, typ geometrii i liczbę obiektów pliku wejściowego.
2. Przelicz układ do EPSG:4326, jeśli trzeba.
3. Zbuduj kafelki z `-zg`, `-l`, a dla OSM z `-A`; dziennik do pliku.
4. Sprawdź `pmtiles show` i `pmtiles verify`.
5. Dopasuj `--drop-densest-as-needed`, `--simplification`, `-Z`, jeśli kafelki są za duże lub nieczytelne.
6. Zapisz polecenie i rozmiar wyniku w notatce projektu.

## Rozstrzyganie niejasności w zleceniu

- „Zrób kafelki z tego pliku”: ustal format wejścia. GeoJSON obsługuje `tippecanoe`, plik `.osm.pbf`
  `planetiler`, a pozostałe formaty trzeba najpierw przekonwertować `ogr2ogr`.
- „Mapa ma być szybka”: kafelki wektorowe w PMTiles dają szybkie ładowanie przy hostingu statycznym.
- „Warstwa ma być widoczna od daleka”: ustaw niski `-Z`, ale sprawdź, czy przy dużej liczbie obiektów
  nie potrzeba `--drop-densest-as-needed`.
- „Dodaj dane OSM”: pamiętaj o atrybucji ODbL.
- „Zrób podgląd”: archiwum podglądasz `pmtiles serve` na lokalnym porcie z `--public-url`.

## Raport z budowy kafelków

| Pole | Treść |
|---|---|
| Wejście | plik, układ, liczba obiektów, typ geometrii |
| Polecenie | pełne polecenie z opcjami |
| Wynik | plik, rozmiar, zakres przybliżeń, nazwa warstwy |
| Weryfikacja | wynik `pmtiles show` i `pmtiles verify` |
| Atrybucja | tekst zapisany w metadanych |
| Uwagi | upuszczone obiekty, uproszczenie, ograniczenia |

Raport nie zawiera wyników, których nie potwierdziło polecenie sprawdzające.

## Granice zastosowania

`tippecanoe` upraszcza i upuszcza obiekty, żeby kafelki były małe, więc wynik nie jest wiernym odwzorowaniem
danych. Do zadań, w których każdy obiekt musi być zachowany z pełną dokładnością, ustaw wysoki zakres
przybliżeń i unikaj upuszczania, a potem sprawdź rozmiar. Wygląd mapy ocenia się w kliencie; skill nie renderuje
kafelków do obrazów.

## Najczęstsze pytania

**PMTiles czy MBTiles?**
PMTiles dla małych i średnich zbiorów oraz statycznego hostingu, MBTiles gdy narzędzie docelowe go wymaga.

**Czy tippecanoe czyta Shapefile?**
Nie wprost; źródłem jest GeoJSON. Przekonwertuj `ogr2ogr`.

**Jak zmienić nazwę warstwy?**
Opcją `-l NAZWA`.

**Dlaczego plik jest większy w MBTiles?**
Kontener SQLite ma większy narzut na małych zbiorach.

**Czy muszę podawać `-z`?**
Nie; opcja `-zg` dobiera maksymalne przybliżenie z gęstości danych.

## Słownik pojęć

- **Kafelek wektorowy:** fragment mapy z geometrią i atrybutami (format MVT), rysowany po stronie klienta.
- **PMTiles:** archiwum kafelków w jednym pliku, wygodne do hostingu statycznego.
- **MBTiles:** archiwum kafelków w bazie SQLite.
- **Przybliżenie (zoom):** poziom skali mapy; wyższy numer to większe szczegóły.
- **ODbL:** licencja danych OpenStreetMap wymagająca atrybucji.
- **Warstwa w kafelku:** nazwany zbiór obiektów w kafelku.

## Pliki paczki

- `references/opcje-i-zoomy.md`: sięgnij po nią, gdy dobierasz opcje budowy, przybliżenia, upuszczanie lub
  uproszczenie obiektów, albo wybierasz między PMTiles a MBTiles.
- `references/potok-osm-i-weryfikacja.md`: sięgnij po nią, gdy dane pochodzą z OpenStreetMap, wybierasz między
  `tippecanoe` a `planetiler`, weryfikujesz archiwum albo przygotowujesz atrybucję.
- `scripts/dane-probne.sh`: uruchom go, żeby zapisać dwie małe warstwy GeoJSON do prób i przepisów.
- `scripts/buduj-kafelki.sh`: uruchom go, żeby zbudować kafelki z dziennikiem w pliku i krótkim podsumowaniem
  na ekranie.

## Licencja programu

`tippecanoe` jest wydany na licencji BSD-2-Clause (według `/usr/share/doc/tippecanoe/copyright`, © Protomaps
LLC i Mapbox Inc.). Kilka wbudowanych bibliotek ma własne licencje: `flatbuffers` (Apache-2.0), nagłówki
`mapbox/geometry.hpp` (ISC) i fragmenty Wagyu (BSL-1.0). Są to zależności wlinkowane w binarkę, a nie warunki
dla wyników programu. Dane OpenStreetMap, z których zwykle budowane są kafelki, mają licencję ODbL i wymagają
atrybucji „© OpenStreetMap contributors” przy publikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tippecanoe` · danaco-id-0225 · plik `SKILL.md`
