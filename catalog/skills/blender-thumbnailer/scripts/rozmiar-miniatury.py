# skill: blender-thumbnailer
# danaco-id: danaco-id-0010
# program: blender-thumbnailer
# plik: scripts/rozmiar-miniatury.py
import struct
import sys

NAGLOWEK_5X = b"BLENDER17"
ROZMIAR_NAGLOWKA_PLIKU = 17
PRZESUNIECIE_WYMIAROW = 32


def odczytaj_wymiary(sciezka):
    with open(sciezka, "rb") as plik:
        dane = plik.read()
    if not dane.startswith(NAGLOWEK_5X):
        raise ValueError("układ nagłówka inny niż 5.x albo plik skompresowany")
    pozycja = dane.find(b"TEST", ROZMIAR_NAGLOWKA_PLIKU)
    if pozycja < 0:
        return None
    return struct.unpack_from("<ii", dane, pozycja + PRZESUNIECIE_WYMIAROW)


def opisz(sciezka):
    wymiary = odczytaj_wymiary(sciezka)
    if wymiary is None:
        return "brak bloku miniatury"
    return "%d %d" % wymiary


def main(sciezki):
    if not sciezki:
        sys.exit("użycie: rozmiar-miniatury.py plik.blend [plik.blend ...]")
    kod = 0
    for sciezka in sciezki:
        try:
            opis = opisz(sciezka)
        except (OSError, ValueError) as blad:
            print("%s: %s" % (sciezka, blad), file=sys.stderr)
            kod = 1
            continue
        print(opis if len(sciezki) == 1 else "%s: %s" % (sciezka, opis))
    return kod


sys.exit(main(sys.argv[1:]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-thumbnailer` · danaco-id-0010 · plik `scripts/rozmiar-miniatury.py`
