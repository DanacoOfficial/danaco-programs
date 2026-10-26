#!/usr/bin/env python3
# skill: doxygen · danaco-id-0696 · program: doxygen · plik: scripts/pokrycie-dokumentacji.py
"""Liczy publiczne funkcje z opisem \\brief w wyniku GENERATE_XML doxygena.

Użycie: pokrycie-dokumentacji.py KATALOG_XML
"""
import glob
import os
import sys
import xml.etree.ElementTree as ET


def policz(katalog):
    razem = opisane = 0
    for plik in glob.glob(os.path.join(katalog, "*.xml")):
        if os.path.basename(plik) == "index.xml":
            continue
        for element in ET.parse(plik).iter("memberdef"):
            if element.get("kind") != "function" or element.get("prot") != "public":
                continue
            razem += 1
            opis = element.find("briefdescription")
            if opis is not None and "".join(opis.itertext()).strip():
                opisane += 1
    return razem, opisane


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit("użycie: pokrycie-dokumentacji.py KATALOG_XML")
    razem, opisane = policz(sys.argv[1])
    procent = 100.0 * opisane / razem if razem else 100.0
    print(f"funkcje publiczne: {razem}, z opisem: {opisane} ({procent:.0f}%)")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
