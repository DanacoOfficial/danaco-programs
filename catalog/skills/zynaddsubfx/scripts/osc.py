#!/usr/bin/env python3
# skill: zynaddsubfx · danaco-id: danaco-id-0536 · program: zynaddsubfx · plik: scripts/osc.py
"""Minimalny nadawca OSC przez UDP dla ZynAddSubFX: Zyn(port)(ścieżka, argumenty...)."""
import socket
import struct
import time


def dopelnij(b):
    return b + b"\0" * (-len(b) % 4)


def typ(a):
    if a is True:
        return "T"
    if a is False:
        return "F"
    if isinstance(a, int):
        return "i"
    if isinstance(a, float):
        return "f"
    return "s"


def wiadomosc(sciezka, *arg):
    dane = b""
    for a in arg:
        t = typ(a)
        if t == "i":
            dane += struct.pack(">i", a)
        elif t == "f":
            dane += struct.pack(">f", a)
        elif t == "s":
            dane += dopelnij(a.encode() + b"\0")
    tagi = "," + "".join(typ(a) for a in arg)
    return dopelnij(sciezka.encode() + b"\0") + dopelnij(tagi.encode() + b"\0") + dane


class Zyn:
    """Bool jest sprawdzany przed int, bo w Pythonie bool dziedziczy po int; T i F nie mają danych."""

    def __init__(self, port, host="127.0.0.1"):
        self.adres = (host, port)
        self.gniazdo = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __call__(self, sciezka, *arg, pauza=0.05):
        self.gniazdo.sendto(wiadomosc(sciezka, *arg), self.adres)
        time.sleep(pauza)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
