#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/strony-probne.py
"""Zakłada w KATALOG dwie strony do prób Lighthouse i duży obraz:
  zla.html   skrypt blokujący w <head> (pętla 600 ms), obraz 600x560 PNG (ok. 1 MB) bez alt i wymiarów,
             brak lang, charset i opisu meta, słaby kontrast
  dobra.html ta sama treść poprawnie: lang, charset, opis, alt, wymiary, mały obraz, <main>
  zdjecie.png (ok. 1 MB, nieściśliwy szum), male.png, wolny.js
Obie strony mają favikonę w data: URI, żeby 404 na /favicon.ico nie psuło wyniku.
Użycie: strony-probne.py KATALOG"""
import os
import random
import struct
import sys
import zlib


def png(sciezka, szer, wys, ziarno):
    los = random.Random(ziarno)
    wiersze = b"".join(b"\x00" + bytes(los.getrandbits(8) for _ in range(szer * 3)) for _ in range(wys))

    def blok(typ, dane):
        return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane) & 0xFFFFFFFF)

    with open(sciezka, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", szer, wys, 8, 2, 0, 0, 0))
                + blok(b"IDAT", zlib.compress(wiersze, 1)) + blok(b"IEND", b""))


def main():
    k = sys.argv[1]
    os.makedirs(k, exist_ok=True)
    png(os.path.join(k, "zdjecie.png"), 600, 560, 1)
    png(os.path.join(k, "male.png"), 80, 50, 2)
    with open(os.path.join(k, "wolny.js"), "w") as f:
        f.write("var k = Date.now() + 600; while (Date.now() < k) {}\n")
    ikona = '<link rel="icon" href="data:,">'
    with open(os.path.join(k, "zla.html"), "w", encoding="utf-8") as f:
        f.write(f"<!doctype html><html><head>{ikona}<title>Oferta</title><script src=\"wolny.js\"></script></head>"
                "<body><h1>Oferta</h1><img src=\"zdjecie.png\">"
                "<p style=\"color:#bbb;background:#fff\">Najlepsze ceny w mieście.</p></body></html>\n")
    with open(os.path.join(k, "dobra.html"), "w", encoding="utf-8") as f:
        f.write(f"<!doctype html><html lang=\"pl\"><head><meta charset=\"utf-8\">"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
                f"<meta name=\"description\" content=\"Oferta sklepu z cenami i dostawą.\">{ikona}<title>Oferta</title></head>"
                "<body><main><h1>Oferta</h1><img src=\"male.png\" alt=\"Logo sklepu\" width=\"80\" height=\"50\">"
                "<p style=\"color:#333;background:#fff\">Najlepsze ceny w mieście.</p></main></body></html>\n")
    print(k)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/strony-probne.py`
