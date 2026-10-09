#!/usr/bin/env python3
# skill: ping
# danaco-id: danaco-id-1210
# program: ping
# plik: scripts/ocena-ping.py
# Czyta wynik ping (iputils) ze standardowego wejścia i wypisuje stratę, opóźnienia, zmienność oraz ocenę łącza.
# Użycie: ping -c 20 -i 0.2 HOST | ocena-ping.py [--prog-straty 1] [--prog-rtt 50] ; kod 0 dobra, 1 problem, 2 brak danych
import argparse
import re
import sys

WZOR_STRATY = re.compile(r"(\d+) packets transmitted, (\d+) received(?:, \+(\d+) errors)?, ([\d.]+)% packet loss")
WZOR_RTT = re.compile(r"rtt min/avg/max/mdev = ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms")


def ocen(tekst, prog_straty, prog_rtt):
    straty = WZOR_STRATY.search(tekst)
    if not straty:
        print("brak podsumowania ping (czy ping się zakończył i czy nazwa się rozwiązała?)")
        return 2
    wyslane, odebrane = int(straty.group(1)), int(straty.group(2))
    bledy = int(straty.group(3) or 0)
    strata = float(straty.group(4))
    print(f"wysłane: {wyslane}, odebrane: {odebrane}, błędy lokalne: {bledy}, strata: {round(strata, 1):g}%")
    problemy = []
    if odebrane == 0:
        problemy.append("brak odpowiedzi: host nieosiągalny, filtr ICMP albo zły adres")
    elif strata >= prog_straty:
        problemy.append(f"strata {round(strata, 1):g}% przekracza próg {prog_straty:g}%")
    if bledy:
        problemy.append("błędy lokalne (np. pakiet większy niż MTU z -M do albo brak trasy)")
    rtt = WZOR_RTT.search(tekst)
    if rtt:
        rmin, ravg, rmax, mdev = (float(x) for x in rtt.groups())
        print(f"rtt min/śr/max: {rmin:g}/{ravg:g}/{rmax:g} ms, mdev: {mdev:g} ms")
        if ravg > prog_rtt:
            problemy.append(f"średnie opóźnienie {ravg:g} ms przekracza próg {prog_rtt:g} ms")
        if ravg > 0 and mdev / ravg > 0.5 and mdev > 1:
            problemy.append(f"duża zmienność opóźnień (mdev {mdev:g} ms przy średniej {ravg:g} ms)")
        if rmax > 4 * max(ravg, 0.001) and rmax > 10:
            problemy.append(f"pojedyncze skoki opóźnienia do {rmax:g} ms")
    for p in problemy:
        print(f"problem: {p}")
    print("ocena: " + ("problem" if problemy else "dobra"))
    return 1 if problemy else 0


def main():
    parser = argparse.ArgumentParser(description="Ocena wyniku ping")
    parser.add_argument("--prog-straty", type=float, default=1.0, help="próg straty w procentach")
    parser.add_argument("--prog-rtt", type=float, default=50.0, help="próg średniego opóźnienia w ms")
    args = parser.parse_args()
    return ocen(sys.stdin.read(), args.prog_straty, args.prog_rtt)


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ping` · danaco-id-1210 · plik `scripts/ocena-ping.py`
