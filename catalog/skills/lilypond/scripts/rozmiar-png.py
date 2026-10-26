# skill: lilypond
# danaco-id: danaco-id-0507
# program: lilypond
# plik: scripts/rozmiar-png.py
import struct
import sys

SYGNATURA_PNG = b"\x89PNG\r\n\x1a\n"
DLUGOSC_NAGLOWKA = 24
TYP_BLOKU_NAGLOWKA = b"IHDR"


def odczytaj_rozmiar(sciezka):
    with open(sciezka, "rb") as plik:
        naglowek = plik.read(DLUGOSC_NAGLOWKA)
    if len(naglowek) < DLUGOSC_NAGLOWKA or naglowek[:8] != SYGNATURA_PNG:
        sys.exit(f"to nie jest plik PNG: {sciezka}")
    if naglowek[12:16] != TYP_BLOKU_NAGLOWKA:
        sys.exit(f"brak bloku IHDR na początku pliku: {sciezka}")
    szerokosc, wysokosc = struct.unpack(">II", naglowek[16:24])
    if szerokosc == 0 or wysokosc == 0:
        sys.exit(f"zerowy rozmiar obrazu: {sciezka}")
    return szerokosc, wysokosc


if len(sys.argv) < 2:
    sys.exit("użycie: rozmiar-png.py PLIK.png [PLIK.png ...] (wypisuje szerokość i wysokość w pikselach)")

for sciezka in sys.argv[1:]:
    szerokosc, wysokosc = odczytaj_rozmiar(sciezka)
    etykieta = f"{sciezka}: " if len(sys.argv) > 2 else ""
    print(f"{etykieta}{szerokosc}x{wysokosc}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lilypond` · danaco-id-0507 · plik `scripts/rozmiar-png.py`
