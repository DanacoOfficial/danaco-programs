# skill: x11vnc
# danaco-id: danaco-id-0368
# program: x11vnc
# plik: scripts/rfb.py
"""Łączy się z serwerem VNC i wypisuje jego powitanie protokołu RFB oraz oferowane metody uwierzytelnienia.

Użycie: python3 rfb.py PORT [HOST]. Metody: 1 brak hasła, 2 hasło VNC. Kod 1, gdy nikt nie słucha.
"""

import socket
import sys

port, host = int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
try:
    with socket.create_connection((host, port), timeout=5) as s:
        powitanie = s.recv(12)
        print("powitanie:", powitanie.decode().strip())
        s.sendall(powitanie)
        liczba = s.recv(1)[0]
        print("metody:", " ".join(str(b) for b in s.recv(liczba)))
except OSError as blad:
    print("brak serwera:", blad)
    sys.exit(1)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `x11vnc` · danaco-id-0368 · plik `scripts/rfb.py`
