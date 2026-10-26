#!/bin/sh
# skill: gdalwarp
# danaco-id: danaco-id-0136
# program: gdalwarp
# plik: scripts/raster-probny.sh
# Użycie: raster-probny.sh [PLIK.asc] [XLL]
# Zapisuje raster klas 4x4 (wartości 1, 5, 9; nodata 0) w formacie Arc/Info ASCII Grid, w stopniach
# WGS84 z lewym dolnym narożnikiem (XLL, 52.20). Format tekstowy nie niesie układu, więc gdalwarp
# potrzebuje do niego -s_srs EPSG:4326.
plik="${1:-klasy.asc}"
xll="${2:-21.00}"
cat > "$plik" <<KONIEC
ncols 4
nrows 4
xllcorner $xll
yllcorner 52.20
cellsize 0.01
NODATA_value 0
1 1 5 5
1 1 5 5
9 9 5 5
9 9 1 1
KONIEC

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gdalwarp` · danaco-id-0136 · plik `scripts/raster-probny.sh`
