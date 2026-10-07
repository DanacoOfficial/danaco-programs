#!/bin/sh
# skill: tippecanoe
# danaco-id: danaco-id-0225
# program: tippecanoe
# plik: scripts/dane-probne.sh
#
# Zapisuje w katalogu docelowym dwie małe warstwy GeoJSON w EPSG:4326: punkty.geojson (3 punkty)
# i ulica.geojson (1 linia). Użycie: dane-probne.sh KATALOG

if [ "$#" -ne 1 ]; then
  echo "Użycie: dane-probne.sh KATALOG" >&2
  exit 64
fi

mkdir -p "$1"

cat > "$1/punkty.geojson" <<'KONIEC'
{"type":"FeatureCollection","features":[
{"type":"Feature","properties":{"nazwa":"Warszawa"},"geometry":{"type":"Point","coordinates":[21.0122,52.2297]}},
{"type":"Feature","properties":{"nazwa":"Krakow"},"geometry":{"type":"Point","coordinates":[19.9450,50.0647]}},
{"type":"Feature","properties":{"nazwa":"Wroclaw"},"geometry":{"type":"Point","coordinates":[17.0385,51.1079]}}
]}
KONIEC

cat > "$1/ulica.geojson" <<'KONIEC'
{"type":"FeatureCollection","features":[
{"type":"Feature","properties":{"nazwa":"ulica"},"geometry":{"type":"LineString","coordinates":[[20.99,52.20005],[21.01,52.20005],[21.02,52.2105]]}}
]}
KONIEC

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tippecanoe` · danaco-id-0225 · plik `scripts/dane-probne.sh`
