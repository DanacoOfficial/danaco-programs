#!/bin/sh
# skill: ogr2ogr
# danaco-id: danaco-id-0157
# program: ogr2ogr
# plik: scripts/miasta-probne.sh
# Użycie: miasta-probne.sh [PLIK.geojson]
# Zapisuje trzy punkty miast w EPSG:4326 z polskimi znakami i długą nazwą pola, żeby dało się
# pokazać skracanie nazw pól i kodowanie w Shapefile.
cat > "${1:-miasta.geojson}" <<'KONIEC'
{"type":"FeatureCollection","features":[
{"type":"Feature","properties":{"nazwa_miejscowosci":"Łódź","ludnosc":655000},"geometry":{"type":"Point","coordinates":[19.4560,51.7592]}},
{"type":"Feature","properties":{"nazwa_miejscowosci":"Kraków","ludnosc":800000},"geometry":{"type":"Point","coordinates":[19.9450,50.0647]}},
{"type":"Feature","properties":{"nazwa_miejscowosci":"Opole","ludnosc":127000},"geometry":{"type":"Point","coordinates":[17.9236,50.6668]}}
]}
KONIEC

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ogr2ogr` · danaco-id-0157 · plik `scripts/miasta-probne.sh`
