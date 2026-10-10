#!/usr/bin/env python3
# skill: krita · danaco-id: danaco-id-0575 · program: krita · plik: scripts/warstwy-kra.py
"""Drzewo warstw i metadane pliku Krity bez uruchamiania Krity (maindoc.xml w archiwum ZIP).

Użycie: warstwy-kra.py PLIK.kra. Wypisuje rozmiar obrazu, przestrzeń barw, profil oraz każdą warstwę
z typem, widocznością, kryciem i trybem mieszania.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET


def wczytaj(sciezka):
    with zipfile.ZipFile(sciezka) as z:
        tekst = z.read("maindoc.xml").decode("utf-8", "replace")
    return ET.fromstring(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", tekst))


def main():
    root = wczytaj(sys.argv[1])
    obraz = next(e for e in root.iter() if e.tag.endswith("IMAGE"))
    print(f"obraz: {obraz.get('width')}x{obraz.get('height')} {obraz.get('colorspacename')} profil={obraz.get('profile')}")
    for warstwa in obraz.iter():
        if warstwa.tag.endswith("layer"):
            print(f"- {warstwa.get('name')!r} typ={warstwa.get('nodetype')} widoczna={warstwa.get('visible')} "
                  f"krycie={warstwa.get('opacity')} tryb={warstwa.get('compositeop')}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
