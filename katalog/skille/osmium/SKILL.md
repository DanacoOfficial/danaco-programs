---
name: osmium
description: "osmium (osmium-tool 1.19.0) obrabia dane OpenStreetMap w plikach .osm, .osm.pbf i .osm.bz2: informacje o pliku, filtrowanie po tagach (budynki, drogi, kawiarnie), wycinanie regionu obwiednią lub wielokątem, konwersja formatów, sortowanie, łączenie plików i eksport do GeoJSON. Sięgaj po ten skill przy zleceniach: wytnij region z pliku OSM, wybierz same budynki albo same drogi, zamień OSM na GeoJSON, przygotuj dane pod kafelki map, napraw plik, który planetiler odrzuca jako nieposortowany. Trasowanie po wycinku to graphhopper, konwersje GeoJSON i GPKG oraz reprojekcja to ogr2ogr, kafelki to tippecanoe i planetiler."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program osmium (osmium-tool): GPL-3.0-or-later; dane OpenStreetMap: ODbL"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0159
  program: osmium
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.19.0"
---

# osmium

Skill programu `osmium`: obróbka danych OpenStreetMap. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `osmium`

`osmium` (osmium-tool 1.19.0 na libosmium 2.23.0) to narzędzie wiersza poleceń do plików OpenStreetMap
`.osm`, `.osm.pbf` i `.osm.bz2`. Format i kompresję rozpoznaje z rozszerzenia pliku, więc `.osm.bz2` czyta
bez ręcznej dekompresji.

Co robi `osmium`:

- pokazuje statystyki pliku (`fileinfo`): liczbę węzłów, dróg i relacji oraz obwiednię,
- filtruje obiekty po tagach (`tags-filter`): same budynki, same drogi, same kawiarnie,
- wycina fragment geograficzny (`extract`): obwiednią albo wielokątem,
- eksportuje do GeoJSON (`export`),
- konwertuje i łączy pliki (`cat`),
- sortuje obiekty (`sort`).

To zwykle pierwszy krok potoku map: z dużego wycinka (kraj, region) wybierasz tylko potrzebne dane i
zmniejszasz je przed budową kafelków albo analizą.

Czego `osmium` nie robi:

- nie wyznacza tras (to `graphhopper`),
- nie przetwarza już wyeksportowanych GeoJSON ani GPKG ani nie zmienia układu współrzędnych (to `ogr2ogr`),
- nie buduje kafelków (to `tippecanoe` z GeoJSON albo `planetiler` z `.osm.pbf`).

## 2. Kiedy użyć `osmium`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| wytnij region z pliku OSM | `osmium extract` |
| wybierz budynki lub drogi z OSM | `osmium tags-filter` |
| OSM do GeoJSON | `osmium export` |
| napraw plik nieposortowany | `osmium sort` |
| konwersja `.osm.bz2` do `.osm.pbf` | `osmium cat` |
| trasowanie po wycinku | `graphhopper` |
| konwersja GeoJSON, GPKG, SHP, reprojekcja | `ogr2ogr` |
| kafelki z GeoJSON | `tippecanoe` |
| kafelki wprost z `.osm.pbf` | `planetiler` |
| analiza GIS (bufor, przecięcie) | `qgis_process` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `osmium` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/osmium` |
| wersja | 1.19.0 (libosmium 2.23.0) |
| pakiet | apt `osmium-tool` |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `osmium --version` |
| powiązane programy | `graphhopper`, `ogr2ogr`, `tippecanoe`, `qgis_process` |

Gdzie działa:

- na `danaco-nexus` polecenie `osmium` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
osmium PODPOLECENIE [opcje] PLIK_WEJSCIOWY
osmium tags-filter -o b.osm.pbf in.osm.pbf w/building
```

Opcje wspólne podpoleceń:

| Opcja | Znaczenie |
|---|---|
| `-o plik` | plik wynikowy; format z rozszerzenia |
| `-O`, `--overwrite` | nadpisz istniejący plik wynikowy |
| `-f FORMAT` | wymuś format |
| `-e` | w `fileinfo` pełne statystyki |

Bez `-O` `osmium` odmawia zapisu do istniejącego pliku.

### Podpolecenia

| Podpolecenie | Do czego |
|---|---|
| `fileinfo -e plik` | statystyki pliku |
| `tags-filter -o wynik plik wyrażenie` | wybór obiektów po tagach |
| `extract -b LEWY,DOLNY,PRAWY,GÓRNY -o wynik plik` | wycinek obwiednią |
| `extract -p plik.poly -o wynik plik` | wycinek wielokątem |
| `export -f geojson -o wynik.geojson plik` | eksport do GeoJSON |
| `cat plik -o wynik.osm.pbf` | konwersja i łączenie |
| `sort plik -o wynik.osm.pbf` | sortowanie |

Pełne opcje, wyrażenia filtrów i pomiary: `references/podpolecenia-osmium.md`.

## 5. Zasady działania

1. `tags-filter` domyślnie dołącza obiekty, do których odwołują się wybrane (węzły dróg, członkowie relacji).
   Sam wybór daje opcja `-R`, ale wtedy nie odtworzysz geometrii.
2. `extract` domyślnie używa strategii `complete_ways`: dociąga całe drogi i relacje, jeśli choć jeden punkt
   wpada w obwiednię. Obwiednia wyniku jest szersza niż żądana.
3. `export` zapisuje domyślnie wszystkie typy geometrii, także otagowane węzły odniesienia. Dla jednorodnej
   warstwy dodaj `--geometry-types=polygon`.
4. Filtruj wcześnie: `tags-filter` i `extract` przed budową kafelków lub analizą.
5. Plik dla `planetiler` musi być posortowany po identyfikatorach węzłów; `osmium sort` to naprawia.
6. Wynik zawsze zapisuj do nowego pliku; nie nadpisuj wejścia.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/maly.osm` zawiera 8 węzłów i 2 drogi: budynek `Dom` (droga 100), ulicę (droga 101) i węzeł
kawiarni `Kawiarnia`.

### Przepis 1: wersja programu

```bash przepis
osmium --version
# oczekiwane: 1.19.0
```

### Przepis 2: statystyki pliku

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium fileinfo -e maly.osm
# oczekiwane: Number of nodes: 8
# oczekiwane: Number of ways: 2
```

### Przepis 3: konwersja XML do PBF bez straty

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium cat maly.osm -o maly.osm.pbf
osmium fileinfo -e maly.osm.pbf
# oczekiwane: Number of nodes: 8
```

### Przepis 4: tylko budynki

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium tags-filter -o budynki.osm.pbf maly.osm w/building
osmium fileinfo -e budynki.osm.pbf
# oczekiwane: Number of ways: 1
# oczekiwane: Number of nodes: 4
```

Filtr `w/building` zostawia drogę z tagiem `building` i jej cztery węzły (obiekty odniesione).

### Przepis 5: wycinek obwiednią

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium extract -b 7.41,43.72,7.425,43.74 -o wycinek.osm.pbf maly.osm
osmium fileinfo -e wycinek.osm.pbf
# oczekiwane: Number of ways: 1
# oczekiwane: Number of nodes: 5
```

Obwiednia obejmuje budynek i kawiarnię, a ulica leży poza nią.

### Przepis 6: eksport kawiarni do GeoJSON

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium tags-filter -o kawiarnie.osm.pbf maly.osm n/amenity=cafe
osmium export -f geojson -o kawiarnie.geojson kawiarnie.osm.pbf
cat kawiarnie.geojson
# oczekiwane: Kawiarnia
```

### Przepis 7: eksport samych wieloboków

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium tags-filter -o budynki.osm.pbf maly.osm w/building
osmium export -f geojson --geometry-types=polygon -o budynki.geojson budynki.osm.pbf
python3 -c 'import json; print("poligonow=%d" % len(json.load(open("budynki.geojson"))["features"]))'
# oczekiwane: poligonow=1
```

### Przepis 8: odmowa nadpisania bez flagi

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium cat maly.osm -o kopia.osm.pbf
osmium cat maly.osm -o kopia.osm.pbf 2>/dev/null || echo odmowa-nadpisania
osmium cat maly.osm -o kopia.osm.pbf --overwrite && echo nadpisano-z-flaga
# oczekiwane: odmowa-nadpisania
# oczekiwane: nadpisano-z-flaga
```

### Przepis 9: sortowanie

```bash przepis
cp $SKILL_DIR/assets/maly.osm .
osmium sort maly.osm -o posortowany.osm.pbf
test -s posortowany.osm.pbf && echo plik-posortowany
# oczekiwane: plik-posortowany
```

### Przepis 10: pobranie wycinka z sieci

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i pobrania ponad 600 kB danych z Geofabrik
curl -I https://download.geofabrik.de/europe/monaco-latest.osm.pbf
curl -L -o monaco.osm.pbf https://download.geofabrik.de/europe/monaco-latest.osm.pbf
osmium fileinfo -e monaco.osm.pbf
```

## 7. Potok: od wycinka do kafelków

```text
curl -I ADRES                       sprawdź rozmiar przed pobraniem
curl -L -o wycinek.osm.pbf ADRES    pobierz wycinek
osmium tags-filter ... w/TAG        zmniejsz dane
osmium extract -b ...               opcjonalnie zmniejsz obszar
  osmium export -f geojson --geometry-types=polygon   potem tippecanoe
  planetiler generate-custom ...                      wprost z PBF
pmtiles verify kafelki.pmtiles      bramka jakości
```

Gałąź `osmium export` i `tippecanoe` oraz gałąź `planetiler` wprost z PBF to alternatywy, nie kolejne kroki:
`planetiler` wybierasz przy schemacie wielowarstwowym z atrybutami, `tippecanoe` przy szybkim kafelkowaniu
pojedynczej warstwy z GeoJSON.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `osmium` odmawia zapisu | plik wynikowy istnieje | `-O` |
| eksport zawiera punkty | domyślnie wszystkie typy geometrii | `--geometry-types=polygon` |
| w wyniku filtra są węzły bez tagów | obiekty odniesione | zachowanie poprawne; `-R` pomija je |
| obwiednia wyniku większa niż żądana | `complete_ways` | zachowanie poprawne |
| dużo relacji po wycięciu | relacje administracyjne | planuj rozmiar z zapasem |
| `planetiler`: „Nodes must be sorted ascending by ID” | plik nieposortowany | `osmium sort` |
| plik Polski ponad 1,5 GB | cały kraj | wycinek województwa albo `extract -b` |
| dwie obwiednie w `fileinfo -e` | nagłówek i dane | żadna nie jest granicą |
| długi dziennik ucina się | w piaskownicy wraca 6000 znaków | przekieruj do pliku |

## 9. Weryfikacja wyniku

1. `osmium --version` wypisuje wersję 1.19.0.
2. Liczba obiektów na każdym etapie: `osmium fileinfo -e plik | grep "Number of"`. Spadek po filtrze jest
   oczekiwany, wzrost oznacza błąd.
3. Po eksporcie: `jq '.features | length' dane.geojson`.
4. Typ geometrii w eksporcie zgodny z oczekiwaniem (`--geometry-types`).
5. Atrybucja „© OpenStreetMap contributors” w każdej publikacji mapy z tych danych.

## 10. Scenariusze zleceń

### Scenariusz A: same budynki regionu jako GeoJSON

1. `osmium tags-filter -o budynki.osm.pbf region.osm.pbf w/building`.
2. `osmium export -f geojson --geometry-types=polygon -o budynki.geojson budynki.osm.pbf`.
3. Liczba obiektów: `jq '.features | length' budynki.geojson`.

### Scenariusz B: wycinek miasta z większego pliku

1. Ustal obwiednię `LEWY,DOLNY,PRAWY,GÓRNY` w stopniach.
2. `osmium extract -b ... -o miasto.osm.pbf region.osm.pbf`.
3. Sprawdź `fileinfo -e`: obwiednia wyniku będzie szersza niż żądana.

### Scenariusz C: dane pod kafelki

1. Filtr tagów (`w/highway` albo `w/building`), potem eksport GeoJSON z `--geometry-types`.
2. Kafelki: `tippecanoe` z GeoJSON albo `planetiler` z PBF.
3. Bramka: `pmtiles verify`.

### Scenariusz D: plik odrzucany przez planetiler

1. `osmium sort wejscie.osm.pbf -o posortowany.osm.pbf`.
2. Podaj plik posortowany do `planetiler`.

### Scenariusz E: kawiarnie jako punkty

1. `osmium tags-filter -o kawiarnie.osm.pbf plik n/amenity=cafe`.
2. `osmium export -f geojson -o kawiarnie.geojson kawiarnie.osm.pbf`.

## 11. Lista kontrolna

Przed uruchomieniem:

- [ ] znany rozmiar pliku wejściowego (`curl -I` przed pobraniem),
- [ ] wyrażenie filtru z właściwym typem obiektu (`n/`, `w/`, `r/`),
- [ ] plik wynikowy nowy albo podane `-O`,
- [ ] typ geometrii eksportu dobrany do odbiorcy,
- [ ] długi dziennik przekierowany do pliku.

Po uruchomieniu:

- [ ] liczby obiektów zgodne z oczekiwaniem,
- [ ] atrybucja OSM zachowana,
- [ ] plik dla `planetiler` posortowany.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| węzeł (node) | punkt ze współrzędnymi |
| droga (way) | ciąg węzłów: linia lub wielobok |
| relacja (relation) | grupa obiektów, na przykład granica |
| tag | para klucz i wartość opisująca obiekt |
| obwiednia (bbox) | prostokąt: lewy, dolny, prawy, górny |
| PBF | binarny format plików OSM |
| `complete_ways` | strategia dociągająca całe drogi |
| Geofabrik | serwis z ekstraktami regionów OSM |
| ODbL | licencja danych OSM, wymaga atrybucji |

## 13. Łączenie z innymi programami

- `tippecanoe`: kafelki z GeoJSON z `osmium export`.
- `planetiler`: kafelki wprost z `.osm.pbf`.
- `pmtiles`: sprawdzenie i wycinanie archiwów kafelków.
- `graphhopper`: trasowanie na tych samych danych `.osm.pbf`.
- `ogr2ogr`: konwersje i reprojekcja wyeksportowanych warstw.
- `jq`: liczenie i przekształcanie GeoJSON.
- `qgis_process`: algorytmy GIS na wyeksportowanych warstwach.

## 14. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| sprawdzić wersję | `osmium --version` |
| zobaczyć statystyki pliku | `osmium fileinfo -e plik` |
| statystyki jako JSON | `osmium fileinfo -e -j plik` |
| wybrać budynki | `osmium tags-filter -o b.osm.pbf in.osm.pbf w/building` |
| wybrać drogi | `osmium tags-filter -o d.osm.pbf in.osm.pbf w/highway` |
| wybrać punkty o tagu | `osmium tags-filter -o k.osm.pbf in.osm.pbf n/amenity=cafe` |
| odwrócić wybór | `-i` |
| pominąć obiekty odniesione | `-R` |
| wyciąć obwiednię | `osmium extract -b L,D,P,G -o w.osm.pbf in.osm.pbf` |
| wyciąć wielokątem | `osmium extract -p plik.poly -o w.osm.pbf in.osm.pbf` |
| wyeksportować do GeoJSON | `osmium export -f geojson -o d.geojson in.osm.pbf` |
| tylko wieloboki w eksporcie | `--geometry-types=polygon` |
| tylko linie w eksporcie | `--geometry-types=linestring` |
| zamienić `.osm.bz2` na PBF | `osmium cat in.osm.bz2 -o out.osm.pbf` |
| posortować | `osmium sort in.osm.pbf -o out.osm.pbf` |
| nadpisać wynik | `-O` |

## 15. Wzorce wywołań

Statystyki wycinka, tylko liczby obiektów:

```bash
osmium fileinfo -e wycinek.osm.pbf | grep "Number of"
```

Budynki z regionu, jedna warstwa wieloboków:

```bash
osmium tags-filter -O -o budynki.osm.pbf region.osm.pbf w/building
osmium export -f geojson --geometry-types=polygon -o budynki.geojson budynki.osm.pbf
```

Drogi z regionu:

```bash
osmium tags-filter -O -o drogi.osm.pbf region.osm.pbf w/highway
osmium export -f geojson -o drogi.geojson drogi.osm.pbf
```

Wycinek miasta, potem filtr:

```bash
osmium extract -O -b 7.415,43.729,7.430,43.739 -o miasto.osm.pbf region.osm.pbf
osmium tags-filter -O -o miasto-budynki.osm.pbf miasto.osm.pbf w/building
```

Kawiarnie jako punkty z nazwą:

```bash
osmium tags-filter -O -o kawiarnie.osm.pbf region.osm.pbf n/amenity=cafe
osmium export -f geojson -o kawiarnie.geojson kawiarnie.osm.pbf
```

Plik nieposortowany do `planetiler`:

```bash
osmium sort -O region.osm.pbf -o posortowany.osm.pbf
```

W wywołaniach z `-O` plik wynikowy jest nadpisywany bez pytania. Wejście i wynik zawsze trzymaj w osobnych
plikach.

## 16. Pomiary na wycinku Monako

Sprawdzone 02.10.2026 na wycinku Monako z Geofabrik (691 393 B):

| Operacja | Wynik |
|---|---|
| `fileinfo -e` | 41 709 węzłów, 6249 dróg, 348 relacji |
| `tags-filter w/building` | 11 602 węzły, 1594 drogi, 0 relacji; 0,193 s |
| `tags-filter w/highway` | 15 082 węzły, 3655 dróg, 0 relacji |
| `extract -b 7.415,43.729,7.430,43.739` | 16 587 węzłów, 2916 dróg, 230 relacji |
| eksport budynków do GeoJSON | 3340 obiektów, 1 273 271 B |
| eksport z `--geometry-types=polygon` | 1594 obiekty `MultiPolygon` |
| `cat` fikstury `.osm.bz2` na PBF | 16 666 B na 14 558 B, bez straty |

Wnioski:

1. Filtr i wycinanie na małym pliku trwają ułamek sekundy.
2. W eksporcie budynków bez `--geometry-types` pierwszy obiekt może być punktem wejścia.
3. Po wycięciu zostaje wiele relacji, bo relacje administracyjne obejmują cały obszar.
4. Pamięć szczytowa raportowana przez `osmium` to w dużej części rezerwacja indeksu; nie ekstrapoluj jej na
   duże pliki.

## 17. Szablon notatki z przygotowania danych

Dla każdego przygotowanego zbioru zapisz w tej samej kolejności:

1. Plik źródłowy, jego rozmiar i data ekstraktu.
2. Filtr tagów (dokładne wyrażenie) i obwiednia.
3. Liczby obiektów przed i po każdym etapie.
4. Typ geometrii eksportu.
5. Plik wynikowy i jego przeznaczenie (kafelki, analiza).
6. Atrybucja do użycia przy publikacji.

Zasady notatki:

- liczby podawaj z poleceń kontrolnych, nie z pamięci,
- pliki wynikowe nazywaj treścią zbioru (budynki, drogi, kawiarnie),
- notatkę trzymaj w katalogu projektu razem z zapisem poleceń.

## 18. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| odbiorca wymaga jednej geometrii | `--geometry-types=` |
| liczy się tylko wybór obiektów, bez geometrii | `-R` |
| potrzebna geometria budynków | domyślne zachowanie `tags-filter` |
| duży plik wejściowy | najpierw `extract`, potem `tags-filter` |
| format wejścia `.osm.bz2` | czytaj wprost albo `cat` do PBF |
| plik odrzucany przez inny program | sprawdź sortowanie i użyj `sort` |
| publikacja mapy | zachowaj atrybucję OSM |

## 19. Czego nie robić

- Nie nadpisuj pliku wejściowego plikiem wynikowym.
- Nie traktuj obwiedni z nagłówka pliku jako granicy administracyjnej.
- Nie ekstrapoluj pamięci raportowanej przez `osmium` na duże pliki.
- Nie pomijaj atrybucji OSM w publikacji.
- Nie wypisuj długich dzienników na ekran w piaskownicy, tylko do pliku.

## 20. Licencja programu

`osmium-tool`: GPL-3.0 lub nowsza. Dane OpenStreetMap: Open Database License (ODbL), wymagana atrybucja
„© OpenStreetMap contributors” przy każdej publikacji mapy zbudowanej z tych danych.

## 21. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/podpolecenia-osmium.md` | gdy dobierasz podpolecenie, zapisujesz wyrażenie filtru albo oceniasz rozmiar wyniku |
| `references/pulapki-dane-i-licencja.md` | gdy pobierasz ekstrakt, wynik jest inny niż oczekiwany albo przygotowujesz publikację |
| `assets/maly.osm` | gdy potrzebujesz małego pliku OSM do próby (przepisy 2 do 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osmium` · danaco-id-0159 · plik `SKILL.md`
