#!/usr/bin/env python3
# skill: python-geo
# danaco-id: danaco-id-0199
# program: python-geo
# plik: scripts/nmt-probny.py
"""Zapisuje próbny numeryczny model terenu GeoTIFF do prób rasterio (maska, nodata, próbkowanie).

Użycie: python-geo nmt-probny.py [PLIK.tif]
Raster 4 × 4 w EPSG:2180, piksel 10 m, lewy górny narożnik (500000, 300040), nodata -9999 w lewej
dolnej ćwiartce. Wartości: 10 w lewej górnej ćwiartce, 20 w prawej górnej, 30 w prawej dolnej —
średnia poprawna (bez nodata) wynosi 20, a liczona z nodata jako liczbą jest ujemna.
"""
import sys

import numpy as np
import rasterio
from rasterio.transform import from_origin


def main():
    plik = sys.argv[1] if len(sys.argv) > 1 else "nmt.tif"
    dane = np.array([[10, 10, 20, 20], [10, 10, 20, 20],
                     [-9999, -9999, 30, 30], [-9999, -9999, 30, 30]], dtype="float32")
    with rasterio.open(plik, "w", driver="GTiff", height=4, width=4, count=1, dtype="float32",
                       crs="EPSG:2180", transform=from_origin(500000, 300040, 10, 10),
                       nodata=-9999) as wynik:
        wynik.write(dane, 1)
    print(f"zapisano {plik}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-geo` · danaco-id-0199 · plik `scripts/nmt-probny.py`
