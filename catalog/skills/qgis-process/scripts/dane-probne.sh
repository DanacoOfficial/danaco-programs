#!/bin/sh
# skill: qgis-process
# danaco-id: danaco-id-0203
# program: qgis_process
# plik: scripts/dane-probne.sh
#
# Zapisuje w katalogu docelowym trzy małe warstwy GeoJSON w EPSG:4326: punkty.geojson (3 punkty),
# budynki.geojson (2 wieloboki) i drogi.geojson (1 linia przecinająca pierwszy budynek).
# Użycie: dane-probne.sh KATALOG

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

cat > "$1/budynki.geojson" <<'KONIEC'
{"type":"FeatureCollection","features":[
{"type":"Feature","properties":{"nazwa":"A"},"geometry":{"type":"Polygon","coordinates":[[[21.0000,52.2000],[21.0002,52.2000],[21.0002,52.2002],[21.0000,52.2002],[21.0000,52.2000]]]}},
{"type":"Feature","properties":{"nazwa":"B"},"geometry":{"type":"Polygon","coordinates":[[[21.1000,52.3000],[21.1002,52.3000],[21.1002,52.3002],[21.1000,52.3002],[21.1000,52.3000]]]}}
]}
KONIEC

cat > "$1/drogi.geojson" <<'KONIEC'
{"type":"FeatureCollection","features":[
{"type":"Feature","properties":{"nazwa":"ulica"},"geometry":{"type":"LineString","coordinates":[[20.99,52.20005],[21.01,52.20005]]}}
]}
KONIEC

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qgis-process` · danaco-id-0203 · plik `scripts/dane-probne.sh`
