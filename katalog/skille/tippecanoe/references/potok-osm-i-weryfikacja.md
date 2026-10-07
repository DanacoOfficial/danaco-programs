---
skill: tippecanoe
danaco-id: danaco-id-0225
program: tippecanoe
plik: references/potok-osm-i-weryfikacja.md
temat: "Potok od danych OSM do kafelków, wybór między tippecanoe a planetiler, weryfikacja archiwum i atrybucja ODbL"
---

# Potok OSM do kafelków i weryfikacja

## Kiedy czytać ten plik

Czytaj go, gdy dane źródłowe pochodzą z OpenStreetMap, gdy wybierasz między `tippecanoe` a `planetiler`, gdy
sprawdzasz poprawność gotowego archiwum albo przygotowujesz publikację mapy z obowiązkiem atrybucji. Opcje
programu opisuje `references/opcje-i-zoomy.md`, a przepisy z własnym GeoJSON `SKILL.md`.

## Potok od OSM do kafelków

Wzorzec potwierdzony na wycinku Monako (41 709 węzłów, 6249 dróg, 348 relacji):

```bash
osmium tags-filter -o filtr.osm.pbf wycinek.osm.pbf w/building --overwrite
osmium export -f geojson --geometry-types=polygon -o dane.geojson filtr.osm.pbf --overwrite
tippecanoe -o kafelki.pmtiles -l budynki -n "Budynki" -A "(c) OpenStreetMap contributors" -zg \
  --drop-densest-as-needed --force dane.geojson
```

Kroki i ich sens:

1. `osmium tags-filter` zostawia tylko obiekty z potrzebnym tagiem (`w/building` to drogi z tagiem budynku,
   `w/highway` to drogi). Zmniejsza dane przed kafelkowaniem.
2. `osmium export --geometry-types=polygon` zapisuje tylko wieloboki. Bez tej opcji eksport zawiera też punkty
   (na przykład wejścia do budynków), co daje warstwę o niejednorodnej geometrii.
3. `tippecanoe` buduje kafelki. Przy 3340 budynkach: wybrane `-z13`, plik 320 460 B.

Ta sama para `tags-filter` i `export` z innym tagiem to ogólny wzorzec przygotowania dowolnej warstwy
tematycznej OSM. Dla dróg (5066 obiektów) z `--simplification=10` tippecanoe wybrał `-z16`, a plik miał 648 377 B.

## tippecanoe czy planetiler

| Sytuacja | Wybór |
|---|---|
| dane już są w GeoJSON (własne dane klienta, eksport z `osmium` lub `ogr2ogr`) | `tippecanoe` |
| szybkie kafelkowanie jednej warstwy | `tippecanoe` |
| źródłem jest plik `.osm.pbf` i znany jest układ warstw | `planetiler` |
| pełny schemat wielowarstwowy z atrybutami według schematu YAML | `planetiler` |
| wycinanie i podgląd gotowego archiwum | `pmtiles` |

Gałąź `osmium export` i `tippecanoe` oraz gałąź `planetiler` bezpośrednio z PBF to alternatywy, a nie kolejne
kroki jednego potoku.

## Weryfikacja archiwum

Archiwum sprawdzaj bez GUI:

| Polecenie | Co potwierdza |
|---|---|
| `pmtiles show plik.pmtiles` | typ kafli (`mvt`), zakres przybliżeń, liczbę adresowanych kafli, atrybucję |
| `pmtiles show plik.pmtiles --tilejson` | dokument TileJSON z `vector_layers[].fields` i `attribution` |
| `pmtiles verify plik.pmtiles` | spójność nagłówka z zawartością (kod 0 przy zgodności) |
| `tippecanoe-decode plik.pmtiles` | pełną zawartość jako `FeatureCollection` wraz z metadanymi |
| `jq '.features \| length' dane.geojson` | liczbę obiektów wejściowych |

Pomiar: `pmtiles show` na archiwum z punktami pokazał `tile type: mvt`. `tippecanoe-decode` w tej wersji czyta
oba formaty (MBTiles i PMTiles) bezpośrednio i daje identyczny wynik dla kafli zbudowanych z tego samego
źródła. W metadanych znajdziesz `generator_options` z dosłownym poleceniem budowy oraz `vector_layers` z pełną
listą pól.

Uwaga: `pmtiles show --tilejson` bez opcji `--public-url` wypisuje ostrzeżenie i wstawia adres zastępczy
`https://example.com/{z}/{x}/{y}.mvt`. Jest nieszkodliwy przy inspekcji, ale przy wdrożeniu trzeba nadpisać
pole `tiles`.

## Podgląd lokalny

`pmtiles serve KATALOG --interface=127.0.0.1 --port=N --public-url=http://127.0.0.1:N/` uruchamia lokalny
serwer kafli. Bez `--public-url` żądanie `.json` zwraca 501, a z nim 200 z dokumentem TileJSON. Port wybierz
z puli zadania, a po sprawdzeniu zamknij serwer.

## Atrybucja i licencja danych

Dane OpenStreetMap są na licencji ODbL, która wymaga atrybucji „© OpenStreetMap contributors” przy każdej
publikacji mapy lub kafelków zbudowanych z tych danych. W `tippecanoe` służy do tego opcja `-A`, a w
`planetiler` pole `attribution` w schemacie. Obie trafiają do metadanych archiwum (widać je w
`pmtiles show --tilejson` i w `tippecanoe-decode`). Nie pomijaj tej opcji przy budowie kafelków do
publikacji. Sama licencja programu `tippecanoe` (BSD-2-Clause) nie zwalnia z atrybucji danych.

## Kolejność kontroli po budowie

1. Sprawdź kod wyjścia i wiersz `features,` w dzienniku.
2. Uruchom `pmtiles show` i potwierdź typ kafli oraz zakres przybliżeń.
3. Uruchom `pmtiles verify` (szczególnie dla archiwów z `planetiler`).
4. Przejrzyj `vector_layers` i atrybucję w TileJSON.
5. Opcjonalnie sprawdź zawartość `tippecanoe-decode`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tippecanoe` · danaco-id-0225 · plik `references/potok-osm-i-weryfikacja.md`
