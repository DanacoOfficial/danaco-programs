---
skill: osmium
danaco-id: danaco-id-0159
program: osmium
plik: references/pulapki-dane-i-licencja.md
temat: "Pobieranie ekstraktów, pułapki osmium, weryfikacja liczby obiektów, praca w piaskownicy, licencja ODbL"
---

# Dane źródłowe, pułapki i licencja

## Kiedy czytać ten plik

Czytaj go przed pobraniem ekstraktu OpenStreetMap, gdy wynik `osmium` jest inny niż oczekiwany, gdy
odbiorca danych (QGIS, baza, kafelki) zgłasza niejednorodną geometrię, gdy pracujesz w piaskownicy z
ograniczonym wyjściem oraz przed publikacją mapy zbudowanej z tych danych.

## Skąd brać dane

- Wycinek województwa albo kraju z Geofabrik, na przykład `https://download.geofabrik.de/europe/monaco-latest.osm.pbf`.
- Plik `.osm.pbf` całej Polski ma ponad 1,5 GB. Pobierz wycinek województwa albo przytnij `osmium extract -b`.
- Przed pobraniem sprawdź rozmiar nagłówkiem: `curl -I ADRES`. Dopiero potem `curl -L -o plik.osm.pbf ADRES`.
- W piaskownicy agenta sieć idzie przez pośrednika `127.0.0.1:3128`, tylko na porty 80 i 443. Zmienne
  `http_proxy` i `https_proxy` honorują `curl` i `wget`.
- Dane małe do prób można wytworzyć samodzielnie plikiem XML `.osm` (paczka zawiera `assets/maly.osm`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `osmium` odmawia zapisu | plik wynikowy już istnieje | `-O` lub `--overwrite` |
| po `tags-filter` zostają obiekty bez tagu | dołączone obiekty odniesione | to zachowanie poprawne; `-R` pomija je kosztem geometrii |
| eksport zawiera punkty zamiast samych wieloboków | domyślnie wszystkie typy geometrii | `--geometry-types=polygon` |
| obwiednia wyniku większa niż żądana | strategia `complete_ways` | to zachowanie poprawne |
| zbyt wiele relacji po wycięciu | relacje administracyjne całego obszaru | licz się z tym przy planowaniu rozmiaru |
| dwie różne obwiednie w `fileinfo -e` | nagłówek i dane | nie traktuj żadnej jako granicy |
| duża „pamięć” w raporcie | rezerwacja indeksu lokalizacji | `osmium help index-types` |
| planetiler przerywa „Nodes must be sorted ascending by ID” | plik nieposortowany | `osmium sort` |

## Weryfikacja bez interfejsu

- Liczba obiektów na każdym etapie: `osmium fileinfo -e plik | grep "Number of"`.
- Spadek liczby obiektów po filtrze jest oczekiwany; wzrost to sygnał błędu (zły plik wejściowy, zła flaga).
- Po eksporcie GeoJSON: `jq '.features | length' dane.geojson`.
- Po zamianie na GeoPackage: `ogrinfo -al -so plik.gpkg | grep "Feature Count"`.
- Zawartość kafla, jeśli dalej budujesz kafelki: `tippecanoe-decode`.

## Piaskownica agenta

- Katalog roboczy zadania jest jedynym miejscem zapisu i znika po zadaniu. `/danaco-nexus/danaco-programs`, `/usr` i
  `/etc` są tylko do odczytu.
- Domyślny limit czasu uruchomienia to 600 s, najwyżej 40 plików wyniku i 1,5 GB łącznie.
- Ze standardowego wyjścia wraca tylko ostatnie 6000 znaków. Długie dzienniki przekierowuj do pliku i czytaj
  wycinkiem (`grep`, `tail`).

## Licencje

- `osmium-tool`: GPL-3.0 lub nowsza.
- Dane OpenStreetMap: Open Database License (ODbL). Każda publikacja mapy albo kafelków zbudowanych z tych
  danych wymaga atrybucji „© OpenStreetMap contributors”. W kafelkach atrybucję zapisuje się w metadanych
  (pole `attribution` w schemacie `planetiler` albo opcja `-A` w `tippecanoe`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osmium` · danaco-id-0159 · plik `references/pulapki-dane-i-licencja.md`
