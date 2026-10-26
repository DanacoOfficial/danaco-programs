#!/usr/bin/env python3
# skill: python-automatyzacja | danaco-id: danaco-id-1050 | program: python-automatyzacja | plik: scripts/zrzut-vnc.py
"""Łączy się biblioteką vncdotool z serwerem VNC na 127.0.0.1:PORT, przesuwa kursor, klika,
naciska klawisze i zapisuje zrzut ekranu; wypisuje rozmiar zrzutu.
Użycie: zrzut-vnc.py PORT [PLIK_PNG]

Kursor idzie na 100,100, klik lewym przyciskiem, potem klawisze a, b, c. Połączenie jest bez hasła,
a po zrzucie (domyślnie ekran.png) klient rozłącza się i zatrzymuje wątek vncdotool także przy błędzie.
"""
import sys

from PIL import Image
from vncdotool import api


def main():
    port = sys.argv[1]
    plik = sys.argv[2] if len(sys.argv) > 2 else "ekran.png"
    klient = api.connect(f"127.0.0.1::{port}", password=None)
    try:
        klient.mouseMove(100, 100)
        klient.mousePress(1)
        for znak in "abc":
            klient.keyPress(znak)
        klient.captureScreen(plik)
    finally:
        klient.disconnect()
        api.shutdown()
    print("zrzut:", plik, Image.open(plik).size)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
