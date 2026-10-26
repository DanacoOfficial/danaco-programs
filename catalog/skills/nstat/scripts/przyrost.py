#!/usr/bin/env python3
# skill: nstat
# danaco-id: danaco-id-1226
# program: nstat
# plik: scripts/przyrost.py
"""Przyrost liczników nstat w oknie czasu: odsetek retransmisji, kolejka listen, bufory UDP.

Używa własnego pliku historii w katalogu tymczasowym, więc nie zakłóca innych sesji konta.
Użycie: przyrost.py [--sekundy N]
"""
import argparse
import json
import os
import subprocess
import tempfile
import time

LICZNIKI = ["TcpOutSegs", "TcpRetransSegs", "TcpExtListenOverflows", "TcpExtListenDrops",
            "TcpEstabResets", "UdpRcvbufErrors", "UdpInErrors"]


def odczyt():
    wynik = subprocess.run(["nstat", "-j", "-az"] + LICZNIKI, capture_output=True, text=True, check=True)
    return json.loads(wynik.stdout).get("kernel", {})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sekundy", type=float, default=30.0)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as katalog:
        os.environ["NSTAT_HISTORY"] = os.path.join(katalog, "nstat.hist")
        przed = odczyt()
        time.sleep(args.sekundy)
        po = odczyt()
    roznica = {k: po.get(k, 0) - przed.get(k, 0) for k in LICZNIKI}
    wyslane = roznica["TcpOutSegs"]
    odsetek = 100.0 * roznica["TcpRetransSegs"] / wyslane if wyslane else 0.0
    print(f"okno {args.sekundy:g} s")
    print(f"retransmisje: {roznica['TcpRetransSegs']} na {wyslane} segmentów ({odsetek:.3f}%)")
    print(f"kolejka listen: przepełnienia {roznica['TcpExtListenOverflows']}, odrzucenia {roznica['TcpExtListenDrops']}")
    print(f"zerwane połączenia: {roznica['TcpEstabResets']}")
    print(f"UDP: pełny bufor {roznica['UdpRcvbufErrors']}, błędy {roznica['UdpInErrors']}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nstat` · danaco-id-1226 · plik `scripts/przyrost.py`
