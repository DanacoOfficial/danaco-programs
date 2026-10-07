#!/usr/bin/env python3
"""Reczny test PUB/SUB surowym protokolem tekstowym NATS, bez zadnego klienta
NATS (na tym serwerze nie ma zainstalowanego CLI `nats`). Jedno polaczenie TCP:
subskrybuje temat, publikuje na ten sam temat, odczytuje wlasna wiadomosc
z powrotem (w rdzeniu NATS wydawca subskrybowany na ten sam temat i tak ja
dostaje - nie ma automatycznego filtrowania wlasnych wiadomosci).
Wymaga dzialajacego `nats-server -js -a 127.0.0.1 -p 4222 ...` w tle.
"""
import socket
import time

s = socket.create_connection(("127.0.0.1", 4222), timeout=5)
s.settimeout(5)
banner = s.recv(4096)
print("INFO banner:", banner[:120])

s.sendall(b'CONNECT {"verbose":false}\r\n')
s.sendall(b"SUB faktury.nexus.test 1\r\n")
msg = b"FV/NEXUS/1/2026 wystawiona"
s.sendall(b"PUB faktury.nexus.test %d\r\n%s\r\n" % (len(msg), msg))
time.sleep(0.5)
data = s.recv(4096)
print("ODEBRANO:", data)
assert msg in data, "TRESC WIADOMOSCI NIE ZGADZA SIE"
print("POTWIERDZONE: wiadomosc dostarczona poprawnie przez surowy protokol NATS")
s.close()
