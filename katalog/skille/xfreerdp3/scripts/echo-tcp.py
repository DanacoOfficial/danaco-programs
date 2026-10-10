# skill: xfreerdp3
# danaco-id: danaco-id-0371
# program: xfreerdp3
# plik: scripts/echo-tcp.py
"""Usługa TCP udająca serwer (nie RDP) do prób: odsyła dane wielkimi literami. Port zapisuje do pliku, kończy się po czasie.

Użycie: python3 echo-tcp.py PLIK_PORTU [SEKUNDY]
"""

import socket
import sys
import threading

plik_portu = sys.argv[1]
sekundy = float(sys.argv[2]) if len(sys.argv) > 2 else 60

serwer = socket.socket()
serwer.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serwer.bind(("127.0.0.1", 0))
serwer.listen(8)
serwer.settimeout(sekundy)
with open(plik_portu, "w", encoding="utf-8") as f:
    f.write(str(serwer.getsockname()[1]))


def obsluz(polaczenie):
    with polaczenie:
        while dane := polaczenie.recv(4096):
            polaczenie.sendall(dane.upper())


try:
    while True:
        polaczenie, _ = serwer.accept()
        threading.Thread(target=obsluz, args=(polaczenie,), daemon=True).start()
except TimeoutError:
    pass
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `xfreerdp3` · danaco-id-0371 · plik `scripts/echo-tcp.py`
