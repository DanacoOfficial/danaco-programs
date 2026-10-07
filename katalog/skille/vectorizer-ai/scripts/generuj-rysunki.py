# skill: vectorizer-ai
# danaco-id: danaco-id-0052
# program: vectorizer-ai
# plik: scripts/generuj-rysunki.py
"""Tworzy w katalogu bieżącym dwa pliki PNG 300x200 bez antyaliasingu, używane w przepisach skilla.

szkic.png: trzy czarne linie na białym tle (zastępnik szkicu kreskowego).
logo.png: niebieskie koło i pomarańczowy prostokąt na białym tle (zastępnik prostego logo).

Użycie: python3 -I generuj-rysunki.py
"""
import struct
import zlib

SZEROKOSC = 300
WYSOKOSC = 200
BIALY = (255, 255, 255)
CZARNY = (0, 0, 0)
NIEBIESKI = (0, 87, 184)
POMARANCZOWY = (255, 140, 0)


def pusty_obraz():
    return [[BIALY] * SZEROKOSC for _ in range(WYSOKOSC)]


def rysuj_prostokat(obraz, x0, y0, x1, y1, kolor):
    for y in range(max(y0, 0), min(y1, WYSOKOSC)):
        for x in range(max(x0, 0), min(x1, SZEROKOSC)):
            obraz[y][x] = kolor


def rysuj_kolo(obraz, cx, cy, promien, kolor):
    for y in range(WYSOKOSC):
        for x in range(SZEROKOSC):
            if (x - cx) ** 2 + (y - cy) ** 2 <= promien ** 2:
                obraz[y][x] = kolor


def rysuj_przekatna(obraz, x0, y0, x1, y1, grubosc, kolor):
    kroki = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(kroki + 1):
        x = x0 + (x1 - x0) * i // kroki
        y = y0 + (y1 - y0) * i // kroki
        rysuj_prostokat(obraz, x, y, x + grubosc, y + grubosc, kolor)


def zapisz_png(obraz, sciezka):
    surowe = b"".join(b"\x00" + bytes(c for piksel in wiersz for c in piksel) for wiersz in obraz)

    def porcja(typ, dane):
        return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane))

    naglowek = struct.pack(">IIBBBBB", SZEROKOSC, WYSOKOSC, 8, 2, 0, 0, 0)
    with open(sciezka, "wb") as plik:
        plik.write(b"\x89PNG\r\n\x1a\n" + porcja(b"IHDR", naglowek) + porcja(b"IDAT", zlib.compress(surowe)) + porcja(b"IEND", b""))


szkic = pusty_obraz()
rysuj_prostokat(szkic, 30, 50, 270, 53, CZARNY)
rysuj_prostokat(szkic, 150, 20, 153, 180, CZARNY)
rysuj_przekatna(szkic, 40, 170, 120, 90, 3, CZARNY)
zapisz_png(szkic, "szkic.png")

logo = pusty_obraz()
rysuj_kolo(logo, 100, 100, 60, NIEBIESKI)
rysuj_prostokat(logo, 170, 60, 270, 140, POMARANCZOWY)
zapisz_png(logo, "logo.png")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `vectorizer-ai` · danaco-id-0052 · plik `scripts/generuj-rysunki.py`
