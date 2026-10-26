# skill: pagedjs-cli
# danaco-id: danaco-id-0426
# program: pagedjs-cli
# plik: scripts/sprawdz-pdf.py
"""Kontrola PDF po składzie: liczba stron, rozmiar strony w punktach i milimetrach, zakładki (outline).

Użycie: python3 sprawdz-pdf.py PLIK.pdf
Strony i rozmiar podaje pdfinfo (Poppler); zakładki są czytane ze strumieni PDF (także skompresowanych
obiektów), bo pagedjs-cli zapisuje je w strumieniach obiektów, których zwykły grep nie widzi.
"""

import re
import subprocess
import sys
import zlib

plik = sys.argv[1]
info = subprocess.run(["pdfinfo", plik], capture_output=True, text=True, check=True).stdout
strony = re.search(r"^Pages:\s+(\d+)", info, re.M).group(1)
szer, wys = (float(x) for x in re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", info, re.M).groups())
print(f"strony: {strony}")
print(f"rozmiar: {szer:.0f} x {wys:.0f} pt = {szer / 72 * 25.4:.0f} x {wys / 72 * 25.4:.0f} mm")

dane = open(plik, "rb").read()
fragmenty = [dane]
for blok in re.finditer(rb"stream\r?\n(.*?)endstream", dane, re.S):
    try:
        fragmenty.append(zlib.decompress(blok.group(1)))
    except zlib.error:
        continue


def tekst(surowy):
    if surowy.startswith(b"<"):
        bajty = bytes.fromhex(surowy[1:-1].decode())
        return bajty[2:].decode("utf-16-be") if bajty[:2] == b"\xfe\xff" else bajty.decode("latin-1")
    return surowy[1:-1].decode("latin-1")


zakladki = []
for fragment in fragmenty:
    for obiekt in re.finditer(rb"<<(?:(?!<<).)*?/Parent(?:(?!<<).)*?>>", fragment, re.S):
        tytul = re.search(rb"/Title\s*(\([^)]*\)|<[0-9A-Fa-f]+>)", obiekt.group(0))
        if tytul:
            zakladki.append(tekst(tytul.group(1)))
print(f"zakładki: {len(zakladki)}")
for nazwa in zakladki:
    print(f"  - {nazwa}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pagedjs-cli` · danaco-id-0426 · plik `scripts/sprawdz-pdf.py`
