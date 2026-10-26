#!/usr/bin/env python3
# skill: zynaddsubfx · danaco-id: danaco-id-0536 · program: zynaddsubfx · plik: scripts/przeglad-banku.py
"""Próbka każdego brzmienia banku: akord C-dur z basem na jednym uruchomieniu syntezatora.

Użycie: przeglad-banku.py KATALOG_BANKU KATALOG_WYJŚCIA [limit] [port]. Jedno brzmienie to ok. 3,6 s renderu.
"""
import glob
import os
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osc import Zyn

NUTY = (48, 60, 64, 67)


def main():
    bank, wyj = sys.argv[1], os.path.abspath(sys.argv[2])
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 999
    port = int(sys.argv[4]) if len(sys.argv) > 4 else 47360
    os.makedirs(wyj, exist_ok=True)
    proces = subprocess.Popen(["zynaddsubfx", "-U", "-O", "null", "-I", "null", "-P", str(port)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(2)
        z = Zyn(port)
        for xiz in sorted(glob.glob(os.path.join(bank, "*.xiz")))[:limit]:
            nazwa = os.path.splitext(os.path.basename(xiz))[0].replace(" ", "_")
            z("/load_xiz", 0, xiz)
            time.sleep(0.8)
            z("/HDDRecorder/preparefile", os.path.join(wyj, nazwa + ".wav"))
            z("/HDDRecorder/start")
            for n in NUTY:
                z("/noteOn", 0, n, 100, pauza=0)
            time.sleep(1.2)
            for n in NUTY:
                z("/noteOff", 0, n, pauza=0)
            time.sleep(0.8)
            z("/HDDRecorder/stop")
            time.sleep(0.6)
            print(nazwa, flush=True)
    finally:
        proces.send_signal(signal.SIGTERM)
        proces.wait(timeout=20)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
