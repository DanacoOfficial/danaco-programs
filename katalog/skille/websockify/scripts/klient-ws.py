# skill: websockify
# danaco-id: danaco-id-0363
# program: websockify
# plik: scripts/klient-ws.py
"""Minimalny klient WebSocket do sprawdzania mostu websockify (bez bibliotek spoza Pythona).

Użycie: python3 klient-ws.py ws://127.0.0.1:PORT/ŚCIEŻKA?token=X [TEKST] [--protokol binary]
Wypisuje wiersz statusu uzgodnienia, wynegocjowany podprotokół i pierwszą odebraną ramkę.
Bez TEKST tylko odbiera (np. nagłówek RFB 003.008 od serwera VNC). Kod 1, gdy brak 101.
"""

import base64
import os
import socket
import struct
import sys
from urllib.parse import urlsplit

argumenty = [a for a in sys.argv[1:] if a != "--protokol"]
protokol = sys.argv[sys.argv.index("--protokol") + 1] if "--protokol" in sys.argv else ""
if protokol:
    argumenty.remove(protokol)
adres = urlsplit(argumenty[0])
tekst = argumenty[1] if len(argumenty) > 1 else ""
sciezka = (adres.path or "/") + (f"?{adres.query}" if adres.query else "")

gniazdo = socket.create_connection((adres.hostname, adres.port or 80), timeout=10)
klucz = base64.b64encode(os.urandom(16)).decode()
naglowki = [
    f"GET {sciezka} HTTP/1.1",
    f"Host: {adres.hostname}:{adres.port}",
    "Upgrade: websocket",
    "Connection: Upgrade",
    f"Sec-WebSocket-Key: {klucz}",
    "Sec-WebSocket-Version: 13",
]
if protokol:
    naglowki.append(f"Sec-WebSocket-Protocol: {protokol}")
gniazdo.sendall(("\r\n".join(naglowki) + "\r\n\r\n").encode())

odpowiedz = b""
while b"\r\n\r\n" not in odpowiedz:
    kawalek = gniazdo.recv(4096)
    if not kawalek:
        break
    odpowiedz += kawalek
glowa, _, reszta = odpowiedz.partition(b"\r\n\r\n")
wiersze = glowa.decode(errors="replace").split("\r\n")
print("status:", wiersze[0])
if " 101 " not in wiersze[0]:
    sys.exit(1)
for wiersz in wiersze[1:]:
    if wiersz.lower().startswith("sec-websocket-protocol:"):
        print("podprotokół:", wiersz.split(":", 1)[1].strip())

if tekst:
    dane = tekst.encode()
    maska = os.urandom(4)
    zamaskowane = bytes(b ^ maska[i % 4] for i, b in enumerate(dane))
    gniazdo.sendall(bytes([0x82, 0x80 | len(dane)]) + maska + zamaskowane)


def czytaj(n):
    global reszta
    while len(reszta) < n:
        reszta += gniazdo.recv(4096)
    wynik, reszta = reszta[:n], reszta[n:]
    return wynik


bajt0, bajt1 = czytaj(2)
dlugosc = bajt1 & 0x7F
if dlugosc == 126:
    dlugosc = struct.unpack(">H", czytaj(2))[0]
print("odebrano:", czytaj(dlugosc).decode(errors="replace").strip())
gniazdo.close()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `websockify` · danaco-id-0363 · plik `scripts/klient-ws.py`
