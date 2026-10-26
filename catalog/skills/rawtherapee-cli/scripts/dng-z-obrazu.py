# skill: rawtherapee-cli
# danaco-id: danaco-id-0989
# program: rawtherapee-cli
# plik: scripts/dng-z-obrazu.py
"""Tworzy próbny plik DNG z mozaiką Bayera RGGB (16 bit, bez kompresji) z obrazu PPM P6.

Użycie: dng-z-obrazu.py WEJSCIE.ppm WYJSCIE.dng [--ev EV]
Obraz sRGB jest linearyzowany, mnożony przez 2**EV i próbkowany w mozaice RGGB; czułości kanałów
R i B są obniżone jak w prawdziwej matrycy, a znacznik AsShotNeutral pozwala programowi wywołującemu
przywrócić balans bieli. Macierz ColorMatrix1 odpowiada liniowemu sRGB (D65).
"""
import argparse
import struct
import sys

CZULOSC = (0.55, 1.0, 0.7)
XYZ_DO_SRGB = (3.2406, -1.5372, -0.4986, -0.9689, 1.8758, 0.0415, 0.0557, -0.2040, 1.0570)


def czytaj_ppm(sciezka):
    with open(sciezka, "rb") as f:
        dane = f.read()
    pola, poz = [], 0
    while len(pola) < 4:
        while dane[poz:poz + 1].isspace():
            poz += 1
        if dane[poz:poz + 1] == b"#":
            poz = dane.index(b"\n", poz) + 1
            continue
        start = poz
        while not dane[poz:poz + 1].isspace():
            poz += 1
        pola.append(dane[start:poz])
    if pola[0] != b"P6" or int(pola[3]) != 255:
        sys.exit("oczekiwany PPM P6 8-bit (magick obraz.jpg -depth 8 obraz.ppm)")
    szer, wys = int(pola[1]), int(pola[2])
    return szer, wys, dane[poz + 1:poz + 1 + szer * wys * 3]


def mozaika(szer, wys, rgb, ev):
    mnoznik = 2.0 ** ev
    lut = []
    for v in range(256):
        c = v / 255.0
        lin = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        lut.append(lin * mnoznik)
    wynik = bytearray(szer * wys * 2)
    for y in range(wys):
        wiersz = y * szer * 3
        for x in range(szer):
            kanal = (0 if x % 2 == 0 else 1) if y % 2 == 0 else (1 if x % 2 == 0 else 2)
            wartosc = lut[rgb[wiersz + x * 3 + kanal]] * CZULOSC[kanal]
            struct.pack_into("<H", wynik, (y * szer + x) * 2, min(65535, int(wartosc * 65535)))
    return bytes(wynik)


def wymierna(liczba):
    return int(round(liczba * 10000)), 10000


def zapisz_dng(sciezka, szer, wys, piksele):
    ascii_ = lambda s: s.encode("ascii") + b"\0"
    model = ascii_("Danaco DNG test")
    wpisy = [
        (254, 4, [0]), (256, 4, [szer]), (257, 4, [wys]), (258, 3, [16]), (259, 3, [1]),
        (262, 3, [32803]), (271, 2, ascii_("Danaco")), (272, 2, model), (273, 4, [0]),
        (274, 3, [1]), (277, 3, [1]), (278, 4, [wys]), (279, 4, [len(piksele)]), (284, 3, [1]),
        (33421, 3, [2, 2]), (33422, 1, [0, 1, 1, 2]), (50706, 1, [1, 4, 0, 0]),
        (50707, 1, [1, 1, 0, 0]), (50708, 2, model), (50714, 4, [0]), (50717, 4, [65535]),
        (50721, 10, [wymierna(v) for v in XYZ_DO_SRGB]),
        (50728, 5, [wymierna(v) for v in CZULOSC]), (50778, 3, [21]),
    ]
    wpisy.sort(key=lambda w: w[0])
    rozmiary = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 10: 8}
    formaty = {1: "B", 3: "H", 4: "I"}
    poczatek_ifd = 8
    dodatkowe_pozycja = poczatek_ifd + 2 + 12 * len(wpisy) + 4
    dodatkowe = bytearray()
    ifd = bytearray(struct.pack("<H", len(wpisy)))
    for znacznik, typ, wartosci in wpisy:
        if typ == 2:
            surowe, liczba = wartosci, len(wartosci)
        elif typ in (5, 10):
            znak = "i" if typ == 10 else "I"
            surowe = b"".join(struct.pack(f"<{znak}{znak}", *w) for w in wartosci)
            liczba = len(wartosci)
        else:
            surowe = struct.pack(f"<{len(wartosci)}{formaty[typ]}", *wartosci)
            liczba = len(wartosci)
        if znacznik == 273:
            ifd += struct.pack("<HHI", znacznik, typ, liczba) + b"STRP"
            continue
        if len(surowe) <= 4:
            ifd += struct.pack("<HHI", znacznik, typ, liczba) + surowe.ljust(4, b"\0")
        else:
            ifd += struct.pack("<HHII", znacznik, typ, liczba, dodatkowe_pozycja + len(dodatkowe))
            dodatkowe += surowe
            if len(dodatkowe) % 2:
                dodatkowe += b"\0"
    ifd += struct.pack("<I", 0)
    pozycja_pikseli = dodatkowe_pozycja + len(dodatkowe)
    ifd = ifd.replace(b"STRP", struct.pack("<I", pozycja_pikseli))
    with open(sciezka, "wb") as f:
        f.write(b"II*\0" + struct.pack("<I", poczatek_ifd) + ifd + dodatkowe + piksele)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("wejscie")
    parser.add_argument("wyjscie")
    parser.add_argument("--ev", type=float, default=0.0)
    args = parser.parse_args()
    szer, wys, rgb = czytaj_ppm(args.wejscie)
    if szer % 2 or wys % 2:
        rgb = b"".join(rgb[y * szer * 3:(y * szer + szer - szer % 2) * 3] for y in range(wys - wys % 2))
        szer, wys = szer - szer % 2, wys - wys % 2
    zapisz_dng(args.wyjscie, szer, wys, mozaika(szer, wys, rgb, args.ev))
    print(f"{args.wyjscie}: DNG {szer}x{wys} RGGB 16 bit, EV {args.ev:+.1f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rawtherapee-cli` · danaco-id-0989 · plik `scripts/dng-z-obrazu.py`
