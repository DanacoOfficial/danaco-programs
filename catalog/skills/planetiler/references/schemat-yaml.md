---
skill: planetiler
danaco-id: danaco-id-0189
program: planetiler
plik: references/schemat-yaml.md
temat: "Format własnego schematu YAML dla generate-custom: źródła, warstwy, warunki, atrybuty, zakresy zoomu"
---

# Schemat YAML dla `planetiler generate-custom`

## Kiedy czytać ten plik

Czytaj go, gdy budujesz kafelki własnym układem warstw zamiast profilu OpenMapTiles, gdy trzeba dobrać tagi
OSM do warstw, zakresy powiększenia i atrybuty oraz gdy `pmtiles show` pokazuje w metadanych coś innego, niż
zamierzałeś.

## Elementy schematu

Elementy potwierdzone z próbek dołączonych do jara (`samples/*.yml`) i użyte w przepisach:

| Element | Znaczenie |
|---|---|
| `schema_name` | nazwa schematu |
| `schema_description` | opis schematu |
| `attribution` | HTML z atrybucją; trafia do metadanych PMTiles |
| `sources.osm.type: osm` | źródło danych OSM |
| `sources.osm.url` | adres pobierania (na przykład `geofabrik:monaco`); używany tylko przy pobieraniu |
| `layers[].id` | nazwa warstwy w kafelku |
| `layers[].features[].source` | nazwa źródła, tu `osm` |
| `layers[].features[].geometry` | `point`, `line` albo `polygon` |
| `min_zoom`, `max_zoom` | zakres powiększenia danej cechy |
| `include_when` | warunek włączenia: tag OSM |
| `exclude_when` | warunek wykluczenia |
| `attributes[].key` | kopiuje tag OSM jako atrybut wyjściowy |

## Składnia warunków

| Zapis | Znaczenie |
|---|---|
| `building:` (klucz z pustą wartością) | tag `building` obecny, dowolna wartość |
| `service: __any__` w `exclude_when` | dowolna wartość tagu `service` |
| `__all__` | koniunkcja warunków |

Wzorzec `include_when` z pustą wartością jest taki sam jak w oficjalnej próbce `highway_areas.yml`
(`area:highway:`).

## Schemat jednowarstwowy

Plik `assets/schemat-budynki.yml` zawiera jedną warstwę `budynki`: wieloboki z tagiem `building`, od
powiększenia 12, z atrybutami `building` i `name`:

```yaml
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

## Schemat dwuwarstwowy

Plik `assets/schemat-budynki-drogi.yml` zawiera dwie warstwy o różnym `min_zoom`:

| Warstwa | Geometria | `min_zoom` | Warunek | Atrybuty |
|---|---|---|---|---|
| `budynki` | `polygon` | 13 | `building:` | `building`, `name`, `height` |
| `drogi` | `line` | 8 | `highway:`, bez `service` | `highway`, `name`, `surface` |

Najniższy `min_zoom` schematu (tu 8) wyznacza wartość, którą trzeba podać w `--minzoom`, żeby archiwum
przeszło `pmtiles verify` (rozdział o pułapce w `references/uruchamianie-i-pulapki.md`).

## Sprawdzenie wyniku

`pmtiles show wynik.pmtiles --tilejson` potwierdza, że `attribution` oraz pola i zakresy powiększenia na
warstwę trafiły do metadanych. Dla schematu dwuwarstwowego warstwa `budynki` ma pola `building`, `height`,
`name`, `minzoom` 13 i `maxzoom` 14.

## Jak pisać własny schemat

1. Zacznij od próbki z jara: `unzip -l planetiler.jar | grep samples` i `unzip -p planetiler.jar samples/NAZWA.yml`.
2. Dobierz tagi OSM do warstw osobnym zapytaniem `osmium tags-filter`, żeby wiedzieć, ile obiektów trafi do
   warstwy.
3. Ustaw `min_zoom` według gęstości obiektów: gęste warstwy (budynki) wyżej, rzadkie (drogi) niżej.
4. Atrybuty ogranicz do potrzebnych; każdy dodatkowy zwiększa rozmiar kafelków.
5. Zawsze wpisz `attribution`: tekst atrybucji trafia do metadanych archiwum.
6. Zbuduj na małym wycinku i sprawdź `pmtiles show --tilejson` oraz `pmtiles verify`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `planetiler` · danaco-id-0189 · plik `references/schemat-yaml.md`
