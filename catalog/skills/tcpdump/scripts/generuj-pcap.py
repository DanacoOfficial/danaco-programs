#!/usr/bin/env python3
# skill: tcpdump
# danaco-id: danaco-id-1203
# program: tcpdump
# plik: scripts/generuj-pcap.py
# Tworzy bez roota deterministyczną próbkę pcap (Ethernet, IPv4, IPv6) do ćwiczenia filtrów i odczytu tcpdump -r.
# Użycie: generuj-pcap.py PLIK.pcap ; zawartość: 16 pakietów, opis w references/odczyt-i-interpretacja.md
import struct
import sys

START = 1791540000
MAC_KLIENT = bytes.fromhex("9c6b00d784a9")
MAC_SERWER = bytes.fromhex("9c6b00cc4e93")
KLIENT = "10.10.0.2"
SERWER = "10.10.0.1"
DNS = "10.10.0.53"


def suma_kontrolna(dane):
    if len(dane) % 2:
        dane += b"\x00"
    suma = sum(struct.unpack(f"!{len(dane) // 2}H", dane))
    while suma >> 16:
        suma = (suma & 0xFFFF) + (suma >> 16)
    return (~suma) & 0xFFFF


def adres4(tekst):
    return bytes(int(x) for x in tekst.split("."))


def ethernet(typ, ladunek, od_klienta=True):
    zrodlo, cel = (MAC_KLIENT, MAC_SERWER) if od_klienta else (MAC_SERWER, MAC_KLIENT)
    return cel + zrodlo + struct.pack("!H", typ) + ladunek


def ipv4(zrodlo, cel, protokol, ladunek, ident):
    naglowek = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(ladunek), ident, 0x4000, 64, protokol, 0,
                           adres4(zrodlo), adres4(cel))
    naglowek = naglowek[:10] + struct.pack("!H", suma_kontrolna(naglowek)) + naglowek[12:]
    return naglowek + ladunek


def tcp(zrodlo, cel, sport, dport, seq, ack, flagi, dane=b""):
    segment = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 5 << 4, flagi, 64240, 0, 0) + dane
    pseudo = adres4(zrodlo) + adres4(cel) + struct.pack("!BBH", 0, 6, len(segment))
    suma = suma_kontrolna(pseudo + segment)
    return segment[:16] + struct.pack("!H", suma) + segment[18:]


def udp(zrodlo, cel, sport, dport, dane):
    datagram = struct.pack("!HHHH", sport, dport, 8 + len(dane), 0) + dane
    pseudo = adres4(zrodlo) + adres4(cel) + struct.pack("!BBH", 0, 17, len(datagram))
    suma = suma_kontrolna(pseudo + datagram) or 0xFFFF
    return datagram[:6] + struct.pack("!H", suma) + datagram[8:]


def icmp_echo(typ, ident, numer):
    dane = bytes(range(32))
    komunikat = struct.pack("!BBHHH", typ, 0, 0, ident, numer) + dane
    return komunikat[:2] + struct.pack("!H", suma_kontrolna(komunikat)) + komunikat[4:]


def dns(odpowiedz):
    pytanie = b"\x07example\x03com\x00" + struct.pack("!HH", 1, 1)
    if not odpowiedz:
        return struct.pack("!HHHHHH", 0x1A2B, 0x0100, 1, 0, 0, 0) + pytanie
    rekord = b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, 300, 4) + adres4("192.0.2.10")
    return struct.pack("!HHHHHH", 0x1A2B, 0x8180, 1, 1, 0, 0) + pytanie + rekord


def icmpv6_echo():
    zrodlo = bytes.fromhex("20010db8000000000000000000000002")
    cel = bytes.fromhex("20010db8000000000000000000000001")
    komunikat = struct.pack("!BBHHH", 128, 0, 0, 7, 1) + bytes(16)
    pseudo = zrodlo + cel + struct.pack("!I", len(komunikat)) + b"\x00\x00\x00\x3a"
    komunikat = komunikat[:2] + struct.pack("!H", suma_kontrolna(pseudo + komunikat)) + komunikat[4:]
    naglowek = struct.pack("!IHBB", 0x60000000, len(komunikat), 58, 64) + zrodlo + cel
    return naglowek + komunikat


def pakiety():
    SYN, ACK, PSH, FIN, RST = 0x02, 0x10, 0x08, 0x01, 0x04
    zapytanie = b"GET / HTTP/1.1\r\nHost: serwer\r\n\r\n"
    k, s = KLIENT, SERWER
    lista = [
        (True, ipv4(k, s, 6, tcp(k, s, 50000, 443, 1000, 0, SYN), 1)),
        (False, ipv4(s, k, 6, tcp(s, k, 443, 50000, 5000, 1001, SYN | ACK), 2)),
        (True, ipv4(k, s, 6, tcp(k, s, 50000, 443, 1001, 5001, ACK), 3)),
        (True, ipv4(k, s, 6, tcp(k, s, 50000, 443, 1001, 5001, PSH | ACK, zapytanie), 4)),
        (False, ipv4(s, k, 6, tcp(s, k, 443, 50000, 5001, 1001 + len(zapytanie), ACK), 5)),
        (True, ipv4(k, s, 6, tcp(k, s, 50001, 5432, 7000, 0, SYN), 6)),
        (False, ipv4(s, k, 6, tcp(s, k, 5432, 50001, 0, 7001, RST | ACK), 7)),
        (True, ipv4(k, DNS, 17, udp(k, DNS, 40000, 53, dns(False)), 8)),
        (False, ipv4(DNS, k, 17, udp(DNS, k, 53, 40000, dns(True)), 9)),
        (True, ipv4(k, s, 1, icmp_echo(8, 77, 1), 10)),
        (False, ipv4(s, k, 1, icmp_echo(0, 77, 1), 11)),
        (True, ipv4(k, s, 6, tcp(k, s, 50000, 443, 1001 + len(zapytanie), 5001, FIN | ACK), 12)),
        (False, ipv4(s, k, 6, tcp(s, k, 443, 50000, 5001, 1002 + len(zapytanie), FIN | ACK), 13)),
        (True, ipv4(k, s, 6, tcp(k, s, 50000, 443, 1002 + len(zapytanie), 5002, ACK), 14)),
        (True, ipv4(k, s, 6, tcp(k, s, 50002, 22, 9000, 0, SYN), 15)),
    ]
    ramki = [ethernet(0x0800, ladunek, od_klienta) for od_klienta, ladunek in lista]
    ramki.append(ethernet(0x86DD, icmpv6_echo()))
    return ramki


def zapisz(sciezka):
    with open(sciezka, "wb") as plik:
        plik.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 262144, 1))
        for numer, ramka in enumerate(pakiety()):
            czas_us = numer * 25000
            plik.write(struct.pack("<IIII", START + czas_us // 1000000, czas_us % 1000000, len(ramka), len(ramka)))
            plik.write(ramka)
    return len(pakiety())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("użycie: generuj-pcap.py PLIK.pcap", file=sys.stderr)
        sys.exit(2)
    print(f"zapisano: {sys.argv[1]} ({zapisz(sys.argv[1])} pakietów)")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tcpdump` · danaco-id-1203 · plik `scripts/generuj-pcap.py`
