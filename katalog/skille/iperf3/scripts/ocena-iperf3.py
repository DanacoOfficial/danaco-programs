#!/usr/bin/env python3
# skill: iperf3
# danaco-id: danaco-id-1219
# program: iperf3
# plik: scripts/ocena-iperf3.py
# Czyta wynik iperf3 -J (plik albo standardowe wejście) i wypisuje przepustowość nadawcy i odbiorcy, retransmisje, jitter, utratę i ocenę.
# Użycie: ocena-iperf3.py [PLIK.json] [--oczekiwane MBIT] ; kod 0 wynik zgodny, 1 poniżej oczekiwań lub z utratą, 2 błąd testu
import argparse
import json
import sys


def mbit(wartosc):
    return wartosc / 1e6


def ocen(dane, oczekiwane):
    if "error" in dane:
        print(f"błąd testu: {dane['error']}")
        return 2
    start = dane.get("start", {}).get("test_start", {})
    koniec = dane.get("end", {})
    protokol = start.get("protocol", "?")
    kierunek = "odwrotny (-R, serwer wysyła)" if start.get("reverse") else "zwykły (klient wysyła)"
    if start.get("bidir"):
        kierunek = "dwukierunkowy (--bidir)"
    print(f"protokół: {protokol}, strumienie: {start.get('num_streams')}, czas: {start.get('duration')} s, kierunek: {kierunek}")
    problemy = []
    if protokol == "UDP":
        suma = koniec.get("sum", {})
        odbiorca = mbit(suma.get("bits_per_second", 0))
        print(f"przepustowość: {odbiorca:.1f} Mbit/s, jitter: {suma.get('jitter_ms', 0):.3f} ms, "
              f"utracone: {suma.get('lost_packets', 0)}/{suma.get('packets', 0)} ({suma.get('lost_percent', 0):.2f}%)")
        if suma.get("lost_percent", 0) >= 1:
            problemy.append(f"utrata datagramów {suma.get('lost_percent', 0):.2f}%")
    else:
        nadawca = mbit(koniec.get("sum_sent", {}).get("bits_per_second", 0))
        odbiorca = mbit(koniec.get("sum_received", {}).get("bits_per_second", 0))
        retrans = koniec.get("sum_sent", {}).get("retransmits", 0)
        print(f"nadawca: {nadawca:.1f} Mbit/s, odbiorca: {odbiorca:.1f} Mbit/s, retransmisje: {retrans}")
        if "sum_received_bidir_reverse" in koniec:
            zwrotny = mbit(koniec["sum_received_bidir_reverse"].get("bits_per_second", 0))
            retrans_zwrotne = koniec.get("sum_sent_bidir_reverse", {}).get("retransmits", 0)
            print(f"kierunek zwrotny: odbiorca {zwrotny:.1f} Mbit/s, retransmisje: {retrans_zwrotne}")
    cpu = koniec.get("cpu_utilization_percent", {})
    if cpu:
        print(f"procesor: lokalnie {cpu.get('host_total', 0):.0f}%, zdalnie {cpu.get('remote_total', 0):.0f}%")
        if cpu.get("host_total", 0) > 90 or cpu.get("remote_total", 0) > 90:
            problemy.append("procesor powyżej 90% po jednej stronie: wynik może ograniczać CPU, nie sieć")
    if oczekiwane and odbiorca < 0.8 * oczekiwane:
        problemy.append(f"odbiorca {odbiorca:.1f} Mbit/s poniżej 80% oczekiwanych {oczekiwane:g} Mbit/s")
    for p in problemy:
        print(f"uwaga: {p}")
    print("ocena: " + ("do sprawdzenia" if problemy else "zgodna"))
    return 1 if problemy else 0


def main():
    parser = argparse.ArgumentParser(description="Ocena wyniku iperf3 -J")
    parser.add_argument("plik", nargs="?", help="plik JSON z iperf3 -J (domyślnie standardowe wejście)")
    parser.add_argument("--oczekiwane", type=float, help="oczekiwana przepustowość w Mbit/s")
    args = parser.parse_args()
    try:
        tekst = open(args.plik, encoding="utf-8").read() if args.plik else sys.stdin.read()
        dane = json.loads(tekst)
    except (OSError, json.JSONDecodeError) as blad:
        print(f"błąd odczytu wyniku: {blad}")
        return 2
    return ocen(dane, args.oczekiwane)


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iperf3` · danaco-id-1219 · plik `scripts/ocena-iperf3.py`
