# skill: graphhopper
# danaco-id: danaco-id-0138
# program: graphhopper
# plik: scripts/kontrola-trasy.py
"""Kontrole sensowności wyniku trasowania, liczone lokalnie bez serwera.

Użycie:
  python3 kontrola-trasy.py objazd LAT1 LON1 LAT2 LON2 KM_DROGOWE
  python3 kontrola-trasy.py snap LAT LON LAT_SNAP LON_SNAP

objazd wypisuje długość linii prostej, współczynnik objazdu (dystans drogowy do linii prostej) i ocenę: wartości
powyżej 2,0 wskazują na zły punkt albo brak połączenia w wycinku danych. snap wypisuje odległość między punktem
wejściowym a punktem przyciągniętym do grafu; powyżej 200 m punkt jest podejrzany.
"""
import math
import sys

PROMIEN_ZIEMI_M = 6371000.0
PROG_OBJAZDU = 2.0
PROG_SNAP_M = 200.0


def odleglosc_m(lat1, lon1, lat2, lon2):
    f1, f2 = math.radians(lat1), math.radians(lat2)
    df = f2 - f1
    dl = math.radians(lon2 - lon1)
    a = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * PROMIEN_ZIEMI_M * math.asin(math.sqrt(a))


def objazd(argumenty):
    lat1, lon1, lat2, lon2, km_drogowe = (float(x) for x in argumenty)
    prosta_km = odleglosc_m(lat1, lon1, lat2, lon2) / 1000.0
    wspolczynnik = km_drogowe / prosta_km
    if wspolczynnik < 1.0:
        ocena = "BLAD-DANYCH"
    elif wspolczynnik > PROG_OBJAZDU:
        ocena = "PODEJRZANY"
    else:
        ocena = "OK"
    print(f"linia_prosta_km={prosta_km:.1f} wspolczynnik={wspolczynnik:.2f} ocena={ocena}")


def snap(argumenty):
    lat, lon, lat_snap, lon_snap = (float(x) for x in argumenty)
    metry = odleglosc_m(lat, lon, lat_snap, lon_snap)
    ocena = "PODEJRZANY" if metry > PROG_SNAP_M else "OK"
    print(f"odleglosc_m={round(metry)} ocena={ocena}")


KOMENDY = {"objazd": (objazd, 5), "snap": (snap, 4)}

if len(sys.argv) < 2 or sys.argv[1] not in KOMENDY:
    sys.exit(__doc__)
funkcja, liczba = KOMENDY[sys.argv[1]]
if len(sys.argv) - 2 != liczba:
    sys.exit(__doc__)
funkcja(sys.argv[2:])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `graphhopper` · danaco-id-0138 · plik `scripts/kontrola-trasy.py`
