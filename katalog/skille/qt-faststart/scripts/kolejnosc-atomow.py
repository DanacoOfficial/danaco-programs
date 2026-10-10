# skill: qt-faststart
# danaco-id: danaco-id-1165
# program: qt-faststart
# plik: scripts/kolejnosc-atomow.py
# Wypisuje kolejność atomów najwyższego poziomu pliku MP4 lub MOV (ftyp, moov, free, mdat) i ocenia fast start:
# film startuje przed pobraniem całości, gdy moov stoi przed mdat. Kod wyjścia 0 = fast start, 1 = brak, 2 = błąd pliku.
# Użycie: python3 kolejnosc-atomow.py PLIK
import struct
import sys


def atomy(sciezka):
    nazwy = []
    with open(sciezka, "rb") as plik:
        while True:
            naglowek = plik.read(8)
            if len(naglowek) < 8:
                break
            rozmiar, typ = struct.unpack(">I4s", naglowek)
            if rozmiar == 1:
                rozmiar = struct.unpack(">Q", plik.read(8))[0]
                plik.seek(rozmiar - 16, 1)
            elif rozmiar == 0:
                nazwy.append(typ.decode("latin-1"))
                break
            else:
                plik.seek(rozmiar - 8, 1)
            nazwy.append(typ.decode("latin-1"))
    return nazwy


def main():
    try:
        nazwy = atomy(sys.argv[1])
    except OSError as blad:
        print(f"nie można odczytać pliku: {blad}", file=sys.stderr)
        return 2
    if "moov" not in nazwy or "mdat" not in nazwy:
        print("kolejność:", " ".join(nazwy))
        print("to nie jest poprawny MP4 lub MOV (brak moov albo mdat)", file=sys.stderr)
        return 2
    print("kolejność:", " ".join(nazwy))
    fast = nazwy.index("moov") < nazwy.index("mdat")
    print("fast start: tak" if fast else "fast start: nie (moov po mdat)")
    return 0 if fast else 1


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qt-faststart` · danaco-id-1165 · plik `scripts/kolejnosc-atomow.py`
