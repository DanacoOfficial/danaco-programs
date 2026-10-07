#!/bin/sh
# skill: pmtiles
# danaco-id: danaco-id-0190
# program: pmtiles
# plik: scripts/zbuduj-archiwa.sh
# Użycie: zbuduj-archiwa.sh
# Buduje w bieżącym katalogu dwa archiwa kafelków z małego pliku OSM z paczki:
# mapa.pmtiles i mapa.mbtiles (planetiler, schemat dwuwarstwowy, minzoom 8).
# pmtiles sam kafelków nie tworzy, dlatego dane próbne powstają planetilerem.
set -e
skrypty="$(dirname "$0")"
paczka="$skrypty/.."
cp "$paczka/assets/maly.osm" "$paczka/assets/schemat-budynki-drogi.yml" .
osmium cat maly.osm -o maly.osm.pbf
for wynik in mapa.pmtiles mapa.mbtiles; do
  planetiler generate-custom --schema=schemat-budynki-drogi.yml --osm-path=maly.osm.pbf \
    --output="$wynik" --download=false --area=maly --threads=2 --minzoom=8 --force > "planetiler-$wynik.log" 2>&1
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pmtiles` · danaco-id-0190 · plik `scripts/zbuduj-archiwa.sh`
