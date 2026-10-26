#!/usr/bin/env python3
# skill: krita · danaco-id: danaco-id-0575 · program: krita · plik: scripts/napraw-kra.py
"""Usuwa znaki sterujące z maindoc.xml w pliku .kra (np. bajty NUL z nazw warstw PSD zapisanych przez ImageMagick).

Użycie: napraw-kra.py WE.kra WY.kra. Plik mimetype zostaje pierwszy i nieskompresowany, jak wymaga format.
"""
import re
import sys
import zipfile


def main():
    with zipfile.ZipFile(sys.argv[1]) as wejscie, zipfile.ZipFile(sys.argv[2], "w") as wyjscie:
        for info in wejscie.infolist():
            dane = wejscie.read(info.filename)
            if info.filename == "maindoc.xml":
                tekst = dane.decode("utf-8", "replace")
                dane = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", tekst).encode("utf-8")
            kompresja = zipfile.ZIP_STORED if info.filename == "mimetype" else zipfile.ZIP_DEFLATED
            wyjscie.writestr(info.filename, dane, compress_type=kompresja)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
