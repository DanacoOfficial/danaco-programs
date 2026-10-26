# skill: websockify
# danaco-id: danaco-id-0363
# program: websockify
# plik: scripts/wolny-port.py
"""Wypisuje wolny port TCP na 127.0.0.1 (przydziela go jądro, więc nie zderza się z innymi agentami)."""

import socket

with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    print(s.getsockname()[1])
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `websockify` · danaco-id-0363 · plik `scripts/wolny-port.py`
