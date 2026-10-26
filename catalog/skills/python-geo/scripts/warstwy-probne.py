#!/usr/bin/env python3
# skill: python-geo
# danaco-id: danaco-id-0199
# program: python-geo
# plik: scripts/warstwy-probne.py
"""Zapisuje dwie warstwy próbne w różnych układach — do prób złączeń przestrzennych i reprojekcji.

Użycie: python-geo warstwy-probne.py [KATALOG]
punkty.geojson (EPSG:4326): trzy punkty — Warszawa, Kraków i punkt na Bałtyku.
strefy.gpkg (EPSG:2180, warstwa strefy): kwadraty 20 km × 20 km wokół Warszawy i Krakowa,
z polami nazwa i kod. Punkt na Bałtyku nie leży w żadnej strefie (sprawdzian złączenia left).
"""
import os
import sys

import geopandas as gpd
from shapely.geometry import Point, box


def main():
    katalog = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(katalog, exist_ok=True)
    punkty = gpd.GeoDataFrame(
        {"nazwa": ["Warszawa", "Kraków", "Bałtyk"]},
        geometry=[Point(21.0122, 52.2297), Point(19.9450, 50.0647), Point(18.5, 55.0)],
        crs="EPSG:4326",
    )
    srodki = punkty.to_crs("EPSG:2180").geometry.iloc[:2]
    strefy = gpd.GeoDataFrame(
        {"nazwa": ["strefa Warszawa", "strefa Kraków"], "kod": ["WA", "KR"]},
        geometry=[box(p.x - 10000, p.y - 10000, p.x + 10000, p.y + 10000) for p in srodki],
        crs="EPSG:2180",
    )
    punkty.to_file(os.path.join(katalog, "punkty.geojson"), driver="GeoJSON")
    strefy.to_file(os.path.join(katalog, "strefy.gpkg"), layer="strefy", driver="GPKG")
    print("zapisano punkty.geojson (EPSG:4326) i strefy.gpkg (EPSG:2180)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-geo` · danaco-id-0199 · plik `scripts/warstwy-probne.py`
